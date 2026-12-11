"""Contrato común de los extractores (T-EXT-001). Sin ORM (T-EXT-002)."""
from abc import ABC
from dataclasses import dataclass, field

from .listing import NormalizedListing


class UnrecognizedStructure(Exception):
    """La fuente cambió de estructura: fallo controlado, no excepción genérica (T-EXT-010)."""


@dataclass
class ExtractionResult:
    listings: list[NormalizedListing] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)  # T-OBS-004: advertencias ≠ errores


class Extractor(ABC):
    """Todo extractor devuelve un ExtractionResult con listados normalizados."""
    origin = "scraping"
