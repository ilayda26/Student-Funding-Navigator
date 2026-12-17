
from django.db import models
from django.conf import settings


class StudentProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile"
    )

    nationality = models.CharField(max_length=100)

    current_country = models.CharField(
        max_length=100,
        default="Germany"
    )

    university_name = models.CharField(
        max_length=255,
        blank=True
    )

    university_recognized = models.BooleanField(
        null=True,
        blank=True
    )

    first_degree_date = models.DateField(
        null=True,
        blank=True
    )

    master_started_in_germany = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )
    current_master_semester = models.PositiveSmallIntegerField(
    null=True,
    blank=True,
    help_text="Current semester of the Master's programme."
)

    months_in_germany = models.PositiveIntegerField(
        null=True,
        blank=True,
        default=None
    )

    has_language_certificate = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )

    german_language_level = models.CharField(
        max_length=10,
        choices=[
            ("none", "No German knowledge"),
            ("A1", "A1"),
            ("A2", "A2"),
            ("B1", "B1"),
            ("B2", "B2"),
            ("C1", "C1"),
            ("C2", "C2"),
        ],
        blank=True
    )

    has_eu_citizenship = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )

    first_degree_completed_abroad = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )

    university_status = models.CharField(
        max_length=20,
        choices=[
            ("not_admitted", "Not admitted yet"),
            ("admitted", "Admitted"),
            ("enrolled", "Enrolled"),
        ],
        blank=True
    )

    remaining_semesters = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    master_duration_semesters = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    social_engagement = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )
    
    has_german_language_proof = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )

    full_time_study = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )


    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - Student Profile"


class SavedScholarship(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_scholarships"
    )

    scholarship = models.ForeignKey(
        "scholarships.Scholarship",
        on_delete=models.CASCADE,
        related_name="saved_by_users"
    )

    application_status = models.CharField(
        max_length=20,
        choices=[
            ("not_started", "Not Started"),
            ("preparing", "Preparing Documents"),
            ("submitted", "Submitted"),
            ("under_review", "Under Review"),
            ("accepted", "Accepted"),
            ("rejected", "Rejected"),
        ],
        default="not_started"
    )


    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-saved_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["user", "scholarship"],
                name="unique_saved_scholarship_per_user"
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.scholarship.name}"


class DocumentChecklistItem(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="document_checklist"
    )

    scholarship = models.ForeignKey(
        "scholarships.Scholarship",
        on_delete=models.CASCADE,
        related_name="document_checklist_items"
    )

    document_name = models.CharField(max_length=255)

    is_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["document_name"]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "user",
                    "scholarship",
                    "document_name"
                ],
                name="unique_document_checklist_item"
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.document_name}"
