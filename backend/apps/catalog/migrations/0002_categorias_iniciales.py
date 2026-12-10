"""Carga las categorías iniciales desde datos (REQ §4); no hay nombres en el código."""
import json
from pathlib import Path

from django.db import migrations

from common.text import fold

DATA = Path(__file__).resolve().parents[1] / "data" / "initial_categories.json"


def cargar(apps, schema_editor):
    Category = apps.get_model("catalog", "Category")
    for nombre in json.loads(DATA.read_text(encoding="utf-8")):
        Category.objects.get_or_create(normalized_name=fold(nombre), defaults={"name": nombre})


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_inicial")]
    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
