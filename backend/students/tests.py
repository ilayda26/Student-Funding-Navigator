
from datetime import timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from scholarships.models import Scholarship

from .models import (
    StudentProfile,
    SavedScholarship,
    DocumentChecklistItem
)


User = get_user_model()


class StudentIntegrationTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.student = User.objects.create_user(
            username="test_student",
            password="TestPassword123!"
        )

        StudentProfile.objects.create(
            user=cls.student,
            nationality="Turkish",
            german_language_level="B1"
        )

        cls.other_student = User.objects.create_user(
            username="other_student",
            password="TestPassword123!"
        )

        StudentProfile.objects.create(
            user=cls.other_student,
            nationality="French"
        )

        cls.admin = User.objects.create_superuser(
            username="test_admin",
            password="TestAdmin123!"
        )

        cls.scholarship = Scholarship.objects.create(
            scholarship_id="TEST-001",
            provider="Test Provider",
            name="Test Master Scholarship",
            target_country="Germany",
            degree_level="Master",
            application_stage="before_starting_master",
            source_url="https://example.com",
            verification_status="verified",
            funding={"monthly_amount": 900, "currency": "EUR"},
            eligibility={"minimum_german_level": "B2"},
            application={
                "deadline": (
                    timezone.localdate() + timedelta(days=30)
                ).isoformat(),
                "required_documents": [
                    "Curriculum vitae",
                    "Motivation letter"
                ]
            }
        )

    def setUp(self):
        self.client.force_login(self.student)

    def scholarship_url(self, name):
        return reverse(
            name,
            args=[self.scholarship.scholarship_id]
        )

    def test_student_dashboard_access(self):
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)

    def test_anonymous_access_redirect(self):
        self.client.logout()

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_admin_redirect(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse("dashboard"))

        self.assertRedirects(
            response,
            reverse("admin:index"),
            fetch_redirect_response=False
        )

    def test_scholarship_search(self):
        response = self.client.get(
            reverse("dashboard"),
            {"q": "Test Master"}
        )

        self.assertEqual(
            len(response.context["scholarship_results"]), 1
        )

        response = self.client.get(
            reverse("dashboard"),
            {"q": "Nonexistent Scholarship"}
        )

        self.assertEqual(
            len(response.context["scholarship_results"]), 0
        )

    def test_eligibility_filter(self):
        response = self.client.get(
            reverse("dashboard"),
            {"status": "needs_review"}
        )

        self.assertEqual(
            len(response.context["scholarship_results"]), 1
        )

    def test_save_scholarship(self):
        self.client.post(
            self.scholarship_url("save_scholarship")
        )

        self.assertTrue(
            SavedScholarship.objects.filter(
                user=self.student,
                scholarship=self.scholarship
            ).exists()
        )

    def test_duplicate_saved_scholarship(self):
        url = self.scholarship_url("save_scholarship")

        self.client.post(url)
        self.client.post(url)

        self.assertEqual(
            SavedScholarship.objects.filter(
                user=self.student,
                scholarship=self.scholarship
            ).count(),
            1
        )

    def test_save_requires_post(self):
        response = self.client.get(
            self.scholarship_url("save_scholarship")
        )

        self.assertEqual(response.status_code, 405)

    def test_application_status_update(self):
        saved = SavedScholarship.objects.create(
            user=self.student,
            scholarship=self.scholarship
        )

        self.client.post(
            self.scholarship_url("update_application_status"),
            {"application_status": "submitted"}
        )

        saved.refresh_from_db()

        self.assertEqual(saved.application_status, "submitted")

    def test_invalid_application_status(self):
        SavedScholarship.objects.create(
            user=self.student,
            scholarship=self.scholarship
        )

        response = self.client.post(
            self.scholarship_url("update_application_status"),
            {"application_status": "invalid"}
        )

        self.assertEqual(response.status_code, 400)

    def test_other_students_application_is_protected(self):
        saved = SavedScholarship.objects.create(
            user=self.other_student,
            scholarship=self.scholarship
        )

        response = self.client.post(
            self.scholarship_url("update_application_status"),
            {"application_status": "submitted"}
        )

        self.assertEqual(response.status_code, 404)

        saved.refresh_from_db()

        self.assertEqual(
            saved.application_status, "not_started"
        )

    def test_document_checklist(self):
        url = self.scholarship_url("document_checklist")

        self.client.get(url)

        document = DocumentChecklistItem.objects.get(
            user=self.student,
            scholarship=self.scholarship,
            document_name="Curriculum vitae"
        )

        self.client.post(
            url, {"document_id": document.id}
        )

        document.refresh_from_db()

        self.assertTrue(document.is_completed)

        response = self.client.get(url)

        self.assertEqual(response.context["progress"], 50)

    def test_other_students_document_is_protected(self):
        document = DocumentChecklistItem.objects.create(
            user=self.other_student,
            scholarship=self.scholarship,
            document_name="Curriculum vitae"
        )

        response = self.client.post(
            self.scholarship_url("document_checklist"),
            {"document_id": document.id}
        )

        self.assertEqual(response.status_code, 404)

        document.refresh_from_db()

        self.assertFalse(document.is_completed)

    def test_deadline_tracking(self):
        SavedScholarship.objects.create(
            user=self.student,
            scholarship=self.scholarship
        )

        response = self.client.get(
            reverse("deadline_tracking")
        )

        self.assertEqual(response.status_code, 200)

        items = response.context["deadline_items"]

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["status"], "upcoming")

    
    def test_invalid_document_id(self):
        url = self.scholarship_url("document_checklist")

        for document_id in ["invalid", "", "-1", "0"]:
            with self.subTest(document_id=document_id):
                response = self.client.post(
                    url, {"document_id": document_id}
                )

                self.assertEqual(response.status_code, 400)

    def test_outdated_documents_excluded(self):
        DocumentChecklistItem.objects.create(
            user=self.student,
            scholarship=self.scholarship,
            document_name="Outdated document",
            is_completed=True
        )

        response = self.client.get(
            self.scholarship_url("document_checklist")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_documents"], 2)
        self.assertEqual(response.context["completed_documents"], 0)
        self.assertEqual(response.context["progress"], 0)

    def test_invalid_master_semester(self):
        from .forms import StudentProfileForm

        for semester in [0, 6]:
            with self.subTest(semester=semester):
                form = StudentProfileForm(data={
                    "nationality": "Turkish",
                    "current_country": "Germany",
                    "master_started_in_germany": "true",
                    "master_duration_semesters": 4,
                    "current_master_semester": semester
                })

                self.assertFalse(form.is_valid())

                self.assertIn(
                    "current_master_semester",
                    form.errors
                )

    def test_user_without_student_profile(self):
        user = User.objects.create_user(
            username="no_profile_user"
        )

        self.client.force_login(user)

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 403)

    def test_student_registration(self):
        self.client.logout()

        response = self.client.post(reverse("register"), {
            "username": "new_student",
            "email": "new_student@example.com",
            "nationality": "Turkish",
            "password1": "FundingTest2027!",
            "password2": "FundingTest2027!"
        })

        self.assertRedirects(
            response,
            reverse("login"),
            fetch_redirect_response=False
        )

        self.assertTrue(
            StudentProfile.objects.filter(
                user__username="new_student"
            ).exists()
        )

    def test_unknown_or_invalid_deadline(self):
        SavedScholarship.objects.create(
            user=self.student,
            scholarship=self.scholarship
        )

        cases = [
            (None, "unknown"),
            ("2027-02-30", "needs_review")
        ]

        for deadline, expected_status in cases:
            with self.subTest(deadline=deadline):
                self.scholarship.application["deadline"] = deadline

                self.scholarship.save(
                    update_fields=["application"]
                )

                response = self.client.get(
                    reverse("deadline_tracking")
                )

                self.assertEqual(response.status_code, 200)

                self.assertEqual(
                    response.context["deadline_items"][0]["status"],
                    expected_status
                )
