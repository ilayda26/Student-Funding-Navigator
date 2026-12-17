
from django.db import models


class Scholarship(models.Model):

    scholarship_id = models.CharField(max_length=50, unique=True)
    provider = models.CharField(max_length=150)
    name = models.CharField(max_length=255)
    target_country = models.CharField(max_length=100)
    degree_level = models.CharField(max_length=50)
    application_stage = models.CharField(max_length=100)

    funding = models.JSONField(default=dict)
    eligibility = models.JSONField(default=dict)
    application = models.JSONField(default=dict)

    source_url = models.URLField()
    last_checked = models.DateField(null=True, blank=True)
    verification_status = models.CharField(max_length=50)
    notes = models.JSONField(default=list)

    # Source monitoring

    source_snapshot = models.TextField(
        default="", blank=True, editable=False
    )

    pending_source_snapshot = models.TextField(
        default="", blank=True, editable=False
    )

    source_checked_at = models.DateTimeField(
        null=True, blank=True
    )

    source_check_error = models.TextField(
        default="", blank=True
    )

    def __str__(self):
        return self.name
