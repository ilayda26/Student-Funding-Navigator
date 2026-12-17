
import hashlib
import requests

from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from scholarships.models import Scholarship


def generate_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def extract_content(url):
    response = requests.get(url, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    content = soup.find("main") or soup.body

    if content is None:
        raise ValueError("No page content found.")

    text = content.get_text(separator="\n", strip=True)

    if len(text) < 200:
        raise ValueError("Insufficient page content extracted.")

    return text


class Command(BaseCommand):

    help = "Monitor official scholarship websites for changes"

    def add_arguments(self, parser):
        parser.add_argument("--scholarship-id", type=str)

    def handle(self, *args, **options):

        scholarships = Scholarship.objects.all()
        scholarship_id = options.get("scholarship_id")

        if scholarship_id:
            scholarships = scholarships.filter(
                scholarship_id=scholarship_id
            )

        if not scholarships.exists():
            raise CommandError("No matching scholarships found.")

        for scholarship in scholarships:

            self.stdout.write(f"\nChecking: {scholarship.provider}")

            scholarship.source_checked_at = timezone.now()

            try:
                current_text = extract_content(
                    scholarship.source_url
                )

                scholarship.source_check_error = ""

                if not scholarship.source_snapshot:

                    scholarship.source_snapshot = current_text
                    scholarship.pending_source_snapshot = ""

                    self.stdout.write(
                        self.style.SUCCESS("First snapshot saved.")
                    )

                elif generate_hash(
                    scholarship.source_snapshot
                ) == generate_hash(current_text):

                    scholarship.pending_source_snapshot = ""

                    self.stdout.write(
                        self.style.SUCCESS("No changes detected.")
                    )

                else:

                    scholarship.pending_source_snapshot = current_text

                    self.stdout.write(
                        self.style.WARNING(
                            "Changes detected! Administrative review required."
                        )
                    )

            except (requests.RequestException, ValueError) as error:

                scholarship.source_check_error = str(error)

                self.stdout.write(
                    self.style.ERROR(f"Monitoring failed: {error}")
                )

            scholarship.save(update_fields=[
                "source_snapshot",
                "pending_source_snapshot",
                "source_checked_at",
                "source_check_error",
            ])

        self.stdout.write("\nMonitoring check completed.")
