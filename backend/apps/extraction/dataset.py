"""Dataset CSV: segunda vía de la captura única. Mismas exigencias que el scraping (RN-2, RNF-09)."""
import csv
import io
from pathlib import Path

from .base import ExtractionResult, Extractor, UnrecognizedStructure
from .listing import InvalidValue, NormalizedListing, parse_availability, parse_checked_at, parse_price

REQUIRED = ["store", "url", "title", "price", "currency", "checked_at"]


class CsvDatasetExtractor(Extractor):
    origin = "dataset"

    def __init__(self, source):
        self.source = source

    def extract(self) -> ExtractionResult:
        return self.parse(Path(self.source).read_text(encoding="utf-8-sig"))

    def parse(self, text) -> ExtractionResult:
        lector = csv.DictReader(io.StringIO(text))
        faltan = [c for c in REQUIRED if c not in (lector.fieldnames or [])]
        if faltan:
            raise UnrecognizedStructure(f"{self.source}: faltan columnas {', '.join(faltan)}")
        res = ExtractionResult()
        for n, fila in enumerate(lector, start=2):
            tienda = (fila.get("store") or "").strip()
            try:
                if not tienda or not (fila.get("url") or "").strip() or not (fila.get("title") or "").strip():
                    raise InvalidValue("sin tienda, URL o título")
                moneda = (fila.get("currency") or "").strip().upper()
                if len(moneda) != 3:
                    raise InvalidValue("sin moneda")
                listado = NormalizedListing(
                    store=tienda, url=fila["url"].strip(), title=fila["title"].strip(),
                    price=parse_price(fila.get("price")), currency=moneda,
                    checked_at=parse_checked_at(fila.get("checked_at")),
                    availability=parse_availability(fila.get("availability")),
                    shipping=(parse_price(fila["shipping"], allow_zero=True)
                              if (fila.get("shipping") or "").strip() else None),
                    image=(fila.get("image") or "").strip(), origin="dataset")
            except InvalidValue as exc:
                res.warnings.append(f"{tienda or '?'}: fila {n} descartada ({exc})")
                continue
            res.listings.append(listado)
        return res


# ---------------------------------------------------------------------------
# Datasets oficiales de ACODECO (Panamá) — datosabiertos.gob.pa
#   CABAMED (medicamentos, CC0) y Canasta Básica (supermercados, CC-BY).
# Son precios tomados en locales físicos: no hay enlace a la tienda, así que el
# enlace de la oferta apunta a la ficha del dataset (desviación registrada en
# docs/tdd/09, D-16). Disponibilidad y envío no se informan: unknown / None.
# ---------------------------------------------------------------------------
import datetime as _dt
import re as _re
import unicodedata as _ud
from urllib.parse import urlencode as _urlencode
from zoneinfo import ZoneInfo as _ZoneInfo

_PANAMA = _ZoneInfo("America/Panama")
_MESES = {"ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6, "jul": 7, "ago": 8,
          "sep": 9, "set": 9, "oct": 10, "nov": 11, "dic": 12}


def decode_mixed(raw: bytes) -> str:
    """Los CSV de ACODECO mezclan latin-1 (encabezados) y cp850 (nombres de producto).
    Se decodifica cada celda con la codificación que da texto español legible."""
    def puntaje(t):
        return sum(c in "áéíóúñÁÉÍÓÚÑüÜ" for c in t) - 3 * sum(
            (0x80 <= ord(c) < 0xC0) or c in "¢£¤¥¡\x82" for c in t)
    out = []
    for linea in raw.split(b"\n"):
        celdas = []
        for celda in linea.split(b","):
            a, b = celda.decode("latin-1"), celda.decode("cp850", errors="replace")
            celdas.append(b if puntaje(b) > puntaje(a) else a)
        out.append(",".join(celdas))
    return "\n".join(out).replace("\r", "")


def _clave(texto) -> str:
    t = _ud.normalize("NFKD", str(texto or ""))
    t = "".join(c for c in t if not _ud.combining(c))
    return _re.sub(r"[^a-z0-9]+", " ", t.lower().replace("*", " ")).strip()


def _url_dataset(base, **params):
    return f"{base}?{_urlencode(params)}"


class AcodecoCabamedExtractor(Extractor):
    """CABAMED: una fila por farmacia y principio activo, con el precio del innovador (marca)."""
    origin = "dataset"

    def __init__(self, *, path, dataset_url, items, stores=None):
        self.path, self.dataset_url, self.items, self.stores = Path(path), dataset_url, items, stores

    @staticmethod
    def store_name(fila) -> str:
        nombre = _re.sub(r"^\d+\s+", "", (fila.get("Nombre_Farmacia") or "").strip())
        provincia = (fila.get("Provincia") or "").strip()
        return f"{_re.sub(r'\s+', ' ', nombre)} ({provincia})" if provincia else nombre

    @staticmethod
    def parse_fecha(texto):
        m = _re.fullmatch(r"(\d{1,2})-([a-z]{3})-(\d{2})", (texto or "").strip().lower())
        if not m or m.group(2) not in _MESES:
            raise InvalidValue("sin fecha de consulta")
        return _dt.datetime(2000 + int(m.group(3)), _MESES[m.group(2)], int(m.group(1)), 12, 0, tzinfo=_PANAMA)

    def extract(self) -> ExtractionResult:
        texto = decode_mixed(self.path.read_bytes())
        lector = csv.DictReader(io.StringIO(texto))
        faltan = [c for c in ["Fecha", "Nombre_Farmacia", "Principio_Activo1", "PRECIO", "Marca_Innovador1"]
                  if c not in (lector.fieldnames or [])]
        if faltan:
            raise UnrecognizedStructure(f"CABAMED: faltan columnas {', '.join(faltan)}")
        buscados = {(_clave(i["principio"]), _clave(i["marca"])): i["product"] for i in self.items}
        permitidas = set(self.stores) if self.stores else None
        res = ExtractionResult()
        for fila in lector:
            ref = buscados.get((_clave(fila.get("Principio_Activo1")), _clave(fila.get("Marca_Innovador1"))))
            if not ref:
                continue
            tienda = self.store_name(fila)
            if permitidas is not None and tienda not in permitidas:
                continue
            try:
                precio = parse_price(fila.get("PRECIO"))
                fecha = self.parse_fecha(fila.get("Fecha"))
            except InvalidValue as exc:
                res.warnings.append(f"CABAMED {tienda}: {ref} descartado ({exc})")
                continue
            res.listings.append(NormalizedListing(
                store=tienda, title=f"{fila['Marca_Innovador1'].strip()} — {fila['Principio_Activo1'].strip()}",
                url=_url_dataset(self.dataset_url, farmacia=fila.get("Cod_Farmacia") or tienda, producto=ref),
                price=precio, currency="USD", checked_at=fecha, origin="dataset", product_ref=ref))
        return res


class AcodecoCbaExtractor(Extractor):
    """Canasta Básica: tabla ancha (una columna por supermercado), un archivo por mes.
    Cada mes es una observación real con su fecha: el historial no se inventa."""
    origin = "dataset"

    def __init__(self, *, files, dataset_url, items, stores):
        self.files, self.dataset_url, self.items, self.stores = files, dataset_url, items, stores

    @staticmethod
    def store_name(columna: str) -> str:
        return " ".join(p if p in {"99"} else p.capitalize() for p in _re.sub(r"\s+", " ", columna.strip()).split(" "))

    def extract(self) -> ExtractionResult:
        res = ExtractionResult()
        buscados = {_clave(i["producto"]): i["product"] for i in self.items}
        vistos = set()
        for f in self.files:
            año, mes = (int(x) for x in f["month"].split("-"))
            fecha = _dt.datetime(año, mes, 15, 12, 0, tzinfo=_PANAMA)  # el dataset es mensual
            filas = list(csv.reader(io.StringIO(decode_mixed(Path(f["path"]).read_bytes()))))
            try:
                i_hdr = next(k for k, r in enumerate(filas) if r and r[0].strip() == "Producto")
            except StopIteration as exc:
                raise UnrecognizedStructure(f"CBA {f['month']}: sin encabezado 'Producto'") from exc
            hdr = [_clave(c) for c in filas[i_hdr]]
            columnas = {}
            for st in self.stores:
                if _clave(st) in hdr:
                    columnas[st] = hdr.index(_clave(st))
                else:
                    res.warnings.append(f"CBA {f['month']}: el supermercado {st} no aparece")
            medida_col = hdr.index("medida") if "medida" in hdr else None
            for fila in filas[i_hdr + 1:]:
                if not fila or not fila[0].strip():
                    continue
                ref = buscados.get(_clave(fila[0]))
                if not ref:
                    continue
                vistos.add(ref)
                medida = fila[medida_col].strip() if medida_col is not None and medida_col < len(fila) else ""
                for st, col in columnas.items():
                    celda = fila[col].strip() if col < len(fila) else ""
                    if not celda:
                        continue  # sin precio ese mes: no se inventa
                    try:
                        precio = parse_price(celda)
                    except InvalidValue as exc:
                        res.warnings.append(f"CBA {f['month']} {st}: {ref} descartado ({exc})")
                        continue
                    nombre = self.store_name(st)
                    res.listings.append(NormalizedListing(
                        store=nombre, title=f"{fila[0].replace('*', '').strip()} ({medida})" if medida
                        else fila[0].replace("*", "").strip(),
                        url=_url_dataset(self.dataset_url, supermercado=_clave(st).replace(" ", "-"), producto=ref),
                        price=precio, currency="USD", checked_at=fecha, origin="dataset", product_ref=ref))
        for i in self.items:
            if i["product"] not in vistos:
                res.warnings.append(f"CBA: el producto {i['producto']!r} no aparece en ningún mes")
        return res
