
from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import patch
from io import StringIO

from django.test import SimpleTestCase, TestCase
from django.core.management import call_command

from .models import Scholarship
from .services import evaluate_eligibility


class EligibilityTests(SimpleTestCase):

    def evaluate(self, requirements, application=None, **profile):
        student = SimpleNamespace(**profile)

        scholarship = SimpleNamespace(
            eligibility=requirements,
            application=application if application is not None else {
                "deadline": (date.today() + timedelta(days=30)).isoformat()
            },
            verification_status="verified",
            notes=[]
        )

        return evaluate_eligibility(student, scholarship)

    def test_potentially_eligible_student(self):
        result = self.evaluate(
            {"minimum_german_level": "B2"},
            german_language_level="C1"
        )

        self.assertEqual(result["status"], "potentially_eligible")

    def test_missing_profile_information(self):
        result = self.evaluate(
            {"minimum_german_level": "B2"}
        )

        self.assertEqual(result["status"], "needs_review")
        self.assertIn("German language level", result["unknown_checks"])

    def test_insufficient_german_level(self):
        result = self.evaluate(
            {"minimum_german_level": "B2"},
            german_language_level="B1"
        )

        self.assertIn(
            "German language level",
            result["action_required_checks"]
        )

    def test_already_started_master(self):
        result = self.evaluate(
            {"already_started_master_in_germany_allowed": False},
            master_started_in_germany=True
        )

        self.assertEqual(result["status"], "not_eligible")
        self.assertIn("Master studies", result["failed_checks"])

    def test_second_master_semester(self):
        result = self.evaluate(
            {"maximum_current_master_semester": 1},
            master_started_in_germany=True,
            current_master_semester=2
        )

        self.assertIn(
            "Master application timing",
            result["failed_checks"]
        )

    def test_eu_citizenship_restriction(self):
        result = self.evaluate(
            {"non_eu_citizenship_required": True},
            has_eu_citizenship=True
        )

        self.assertEqual(result["status"], "not_eligible")

    def test_remaining_semesters_boundary(self):
        result = self.evaluate(
            {"minimum_remaining_semesters": 2},
            remaining_semesters=2
        )

        self.assertEqual(result["status"], "potentially_eligible")

        result = self.evaluate(
            {"minimum_remaining_semesters": 2},
            remaining_semesters=1
        )

        self.assertEqual(result["status"], "not_eligible")

    def test_admission_is_not_enrolment(self):
        result = self.evaluate(
            {"university_enrollment_required": True},
            university_status="admitted"
        )

        self.assertIn(
            "University enrolment",
            result["action_required_checks"]
        )

    def test_missing_deadline(self):
        result = self.evaluate(
            {"maximum_residence_in_germany_months": 15},
            application={"deadline": None},
            months_in_germany=8
        )

        self.assertIn(
            "Residence in Germany",
            result["unknown_checks"]
        )

    def test_empty_eligibility_rules(self):
        result = self.evaluate({})

        self.assertEqual(result["status"], "needs_review")


class MonitoringTests(TestCase):

    def setUp(self):
        self.scholarship = Scholarship.objects.create(
            scholarship_id="TEST-MONITOR",
            provider="Test Provider",
            name="Test Scholarship",
            target_country="Germany",
            degree_level="Master",
            application_stage="before_starting_master",
            source_url="https://example.com",
            verification_status="partially_verified",
            source_snapshot="Original scholarship requirements."
        )

    def test_no_source_changes(self):
        with patch(
            "scholarships.management.commands.monitor_sources.extract_content",
            return_value="Original scholarship requirements."
        ):
            call_command(
                "monitor_sources",
                scholarship_id="TEST-MONITOR",
                stdout=StringIO()
            )

        self.scholarship.refresh_from_db()

        self.assertEqual(
            self.scholarship.pending_source_snapshot, ""
        )

    def test_source_changes_detected(self):
        with patch(
            "scholarships.management.commands.monitor_sources.extract_content",
            return_value="Updated scholarship requirements."
        ):
            call_command(
                "monitor_sources",
                scholarship_id="TEST-MONITOR",
                stdout=StringIO()
            )

        self.scholarship.refresh_from_db()

        self.assertEqual(
            self.scholarship.pending_source_snapshot,
            "Updated scholarship requirements."
        )

        self.assertEqual(
            self.scholarship.source_snapshot,
            "Original scholarship requirements."
        )
