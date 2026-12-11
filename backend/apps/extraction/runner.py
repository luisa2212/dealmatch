"""Ejecución por tienda: política RNF-10, aislamiento de fallos y registro (T-JOB-003, T-OBS-001/002/004)."""
from django.utils import timezone

from .base import ExtractionResult
from .ingest import ingest_listings
from .models import ExtractionRun
from .observability import log_error, redact
from .politeness import StopStore


def run_stores(stores, collect, curated=None, source=""):
    """collect(store) -> ExtractionResult | lista de NormalizedListing. Una tienda que falla no detiene las demás."""
    runs = []
    for store in stores:
        run = ExtractionRun.objects.create(store=store, source=source)
        if not store.is_active:
            run.status = ExtractionRun.Status.SKIPPED_INACTIVE
        elif not store.extraction_allowed:
            run.status = ExtractionRun.Status.SKIPPED_POLICY  # sin ninguna solicitud (T-EXT-020)
        else:
            try:
                res = collect(store)
                if not isinstance(res, ExtractionResult):
                    res = ExtractionResult(listings=list(res or []))
                errores = []
                stats = ingest_listings(store, res.listings, curated=curated, errors_out=errores)
                run.processed = stats["procesados"] + len(res.warnings)
                run.created, run.updated = stats["nuevos"], stats["actualizados"]
                run.invalid, run.errors = len(res.warnings), stats["errores"]
                run.warnings = [redact(w) for w in res.warnings]
                run.error_detail = errores
                run.status = ExtractionRun.Status.OK
            except StopStore as exc:
                run.status = ExtractionRun.Status.STOPPED
                run.error_detail = [redact(str(exc))]
            except Exception as exc:  # aislamiento: se registra y se sigue con la siguiente tienda
                log_error(operation="collect", store=store.name, exc=exc)
                run.status = ExtractionRun.Status.FAILED
                run.errors += 1
                run.error_detail = [redact(f"{type(exc).__name__}: {exc}")]
        run.finished_at = timezone.now()
        run.save()
        runs.append(run)
    return runs
