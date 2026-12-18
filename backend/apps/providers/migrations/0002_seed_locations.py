"""Seed initial Kathmandu Valley locations for Phase 2 provider service areas."""
from django.db import migrations


SEED_LOCATIONS = [
    ("Bagmati", "Kathmandu", "Kathmandu Metropolitan City", "Thamel"),
    ("Bagmati", "Kathmandu", "Kathmandu Metropolitan City", "Baneshwor"),
    ("Bagmati", "Kathmandu", "Kathmandu Metropolitan City", "Kalanki"),
    ("Bagmati", "Kathmandu", "Kirtipur Municipality", "Kirtipur"),
    ("Bagmati", "Lalitpur", "Lalitpur Metropolitan City", "Pulchowk"),
    ("Bagmati", "Lalitpur", "Lalitpur Metropolitan City", "Jawalakhel"),
    ("Bagmati", "Bhaktapur", "Bhaktapur Municipality", "Durbar Square"),
    ("Bagmati", "Bhaktapur", "Madhyapur Thimi Municipality", "Thimi"),
]


def seed_locations(apps, schema_editor):
    Location = apps.get_model("providers", "Location")
    for province, district, municipality, area in SEED_LOCATIONS:
        Location.objects.get_or_create(
            province=province,
            district=district,
            municipality=municipality,
            area=area,
        )


def unseed_locations(apps, schema_editor):
    Location = apps.get_model("providers", "Location")
    for province, district, municipality, area in SEED_LOCATIONS:
        Location.objects.filter(
            province=province,
            district=district,
            municipality=municipality,
            area=area,
        ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("providers", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_locations, unseed_locations),
    ]
