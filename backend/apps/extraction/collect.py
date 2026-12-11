"""Construye, a partir del plan de captura (JSON), la función de recolección de cada tienda.
Tipos de fuente: dataset (CSV genérico), acodeco_cabamed, acodeco_cba, web (JSON-LD o microdatos)
y shopify (ficha pública .js). Toda solicitud web pasa por PoliteClient (RNF-10)."""
import dataclasses
import urllib.error
import urllib.request
from urllib.parse import quote, urlsplit, urlunsplit
from pathlib import Path

from django.utils import timezone

from .base import ExtractionResult, UnrecognizedStructure
from .dataset import AcodecoCabamedExtractor, AcodecoCbaExtractor, CsvDatasetExtractor
from .html import JsonLdHtmlExtractor, MicrodataHtmlExtractor
from .politeness import PoliteClient, Response, StopStore
from .shopify import ShopifyProductExtractor, product_json_url


def _seguro(url):
    p = urlsplit(url)
    return urlunsplit((p.scheme, p.netloc, quote(p.path, safe="/%"), quote(p.query, safe="=&%"), ""))


def urllib_transport(url, headers):
    req = urllib.request.Request(_seguro(url), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return Response(status=r.status, text=r.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        return Response(status=exc.code, text="")


def _ruta(base_dir, p):
    p = Path(p)
    return p if p.is_absolute() else Path(base_dir) / p


def _cliente(store, user_agent):
    client = PoliteClient(transport=lambda u, h: urllib_transport(u, h), user_agent=user_agent,
                          delay_seconds=store.request_delay_seconds, max_requests=store.max_requests_per_run)
    try:
        r = client.get(store.base_url.rstrip("/") + "/robots.txt")
        robots = r.text if r is not None else ""
    except StopStore:
        robots = ""  # sin robots.txt publicado: se aplican igual pausa y tope
    client = PoliteClient(transport=lambda u, h: urllib_transport(u, h), user_agent=user_agent,
                          delay_seconds=store.request_delay_seconds,
                          max_requests=max(store.max_requests_per_run - client.count, 0), robots_txt=robots)
    return client


def _con_ref(listado, ref):
    return dataclasses.replace(listado, product_ref=ref) if ref else listado


def web_collector(source, user_agent):
    def collect(store):
        client = _cliente(store, user_agent)
        ahora = timezone.now()
        res = ExtractionResult()
        items = source.get("items") or [{"url": u} for u in source.get("urls", [])]
        for it in items:
            if source.get("type") == "shopify":
                url = product_json_url(store.base_url, it["handle"])
                r = client.get(url)
                if r is None:
                    res.warnings.append(f"{store.name}: robots.txt no permite {url}")
                    continue
                try:
                    parcial = ShopifyProductExtractor(store.name, base_url=store.base_url).parse(
                        r.text, handle=it["handle"], variant=it.get("variant"), checked_at=ahora)
                except UnrecognizedStructure as exc:
                    res.warnings.append(str(exc))
                    continue
            else:
                r = client.get(it["url"])
                if r is None:
                    res.warnings.append(f"{store.name}: robots.txt no permite {it['url']}")
                    continue
                ext = (MicrodataHtmlExtractor(store.name) if source.get("extractor") == "microdata"
                       else JsonLdHtmlExtractor(store.name))
                try:
                    parcial = ext.parse(r.text, checked_at=ahora)
                except UnrecognizedStructure as exc:
                    res.warnings.append(str(exc))
                    continue
            res.warnings += parcial.warnings
            res.listings += [_con_ref(l, it.get("product")) for l in parcial.listings]
        return res
    return collect


def dataset_listings(source, base_dir):
    """Lee el dataset UNA vez y devuelve (listados, advertencias) para repartir por tienda."""
    tipo = source["type"]
    if tipo == "acodeco_cabamed":
        r = AcodecoCabamedExtractor(path=_ruta(base_dir, source["path"]), dataset_url=source["dataset_url"],
                                    items=source["items"], stores=source.get("stores")).extract()
    elif tipo == "acodeco_cba":
        files = [{**f, "path": _ruta(base_dir, f["path"])} for f in source["files"]]
        r = AcodecoCbaExtractor(files=files, dataset_url=source["dataset_url"], items=source["items"],
                                stores=source["stores"]).extract()
    elif tipo == "dataset":
        r = CsvDatasetExtractor(source=_ruta(base_dir, source["path"])).extract()
    else:
        raise ValueError(f"tipo de fuente desconocido: {tipo}")
    return r
