"""Seed initial service categories defined in PRD Section 5."""
from django.db import migrations


SEED_CATEGORIES = [
    ("Electrical", "Electrical wiring, repairs, and installations."),
    ("Plumbing", "Pipe repairs, leak fixing, and bathroom/kitchen plumbing."),
    ("Cleaning", "Home, office, and deep cleaning services."),
    ("Photography", "Event, portrait, and commercial photography."),
    ("Vehicle Repair", "Two-wheeler and four-wheeler maintenance and repair."),
    ("Carpentry", "Furniture repair, woodwork, and custom fittings."),
]


def seed_categories(apps, schema_editor):
    Category = apps.get_model("categories", "Category")
    for name, description in SEED_CATEGORIES:
        Category.objects.get_or_create(
            name=name,
            defaults={"description": description, "is_active": True},
        )


def unseed_categories(apps, schema_editor):
    Category = apps.get_model("categories", "Category")
    Category.objects.filter(name__in=[name for name, _ in SEED_CATEGORIES]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("categories", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_categories, unseed_categories),
    ]
