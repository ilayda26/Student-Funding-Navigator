
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from scholarships.models import Scholarship


class Command(BaseCommand):
    help = "Import scholarships from the research JSON file"

    def handle(self, *args, **options):

        json_path = (
            Path(__file__).resolve().parents[4]
            / "research"
            / "scholarships.json"
        )

        if not json_path.exists():
            raise CommandError(
                f"Scholarship file not found: {json_path}"
            )

        try:
            with open(json_path, "r", encoding="utf-8") as file:
                scholarships = json.load(file)
        except json.JSONDecodeError as error:
            raise CommandError(f"Invalid JSON file: {error}")

        created_count = 0
        updated_count = 0

        for item in scholarships:
            scholarship, created = Scholarship.objects.update_or_create(
                scholarship_id=item["scholarship_id"],
                defaults={
                    "provider": item["provider"],
                    "name": item["name"],
                    "target_country": item["target_country"],
                    "degree_level": item["degree_level"],
                    "application_stage": item["application_stage"],
                    "funding": item["funding"],
                    "eligibility": item["eligibility"],
                    "application": item["application"],
                    "source_url": item["source_url"],
                    "last_checked": item.get("last_checked"),
                    "verification_status": item["verification_status"],
                    "notes": item.get("notes", []),
                },
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Import completed! Created: {created_count}, "
                f"Updated: {updated_count}"
            )
        )
