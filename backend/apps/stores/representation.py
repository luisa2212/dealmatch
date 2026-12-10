def store_summary(store) -> dict:
    """El logo es opcional: sin logo se muestra solo el nombre (T-STO-006)."""
    return {"id": store.pk, "name": store.name, "logo_url": store.logo_url or None}
