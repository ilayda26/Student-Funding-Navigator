
import difflib
from itertools import islice

from django.contrib import admin
from django.db.models import F
from django.utils.html import format_html

from .models import Scholarship


@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "provider",
        "degree_level",
        "target_country",
        "verification_status",
        "monitoring_status",
        "source_checked_at",
    )

    list_filter = (
        "degree_level",
        "target_country",
        "verification_status",
    )

    search_fields = ("name", "provider")

    readonly_fields = (
        "monitoring_status",
        "source_checked_at",
        "source_check_error",
        "source_changes",
    )

    actions = ["accept_reviewed_changes"]

    @admin.display(description="Monitoring status")
    def monitoring_status(self, obj):

        if obj.source_check_error:
            if obj.pending_source_snapshot:
                return "Review Required - Latest Check Failed"
            return "Check Failed"

        if obj.pending_source_snapshot:
            return "Review Required"

        if obj.source_snapshot:
            return "No Pending Changes"

        return "Not Checked"

    @admin.display(description="Detected source changes")
    def source_changes(self, obj):

        if not obj.pending_source_snapshot:
            return "No pending changes."

        differences = difflib.unified_diff(
            obj.source_snapshot.splitlines(),
            obj.pending_source_snapshot.splitlines(),
            fromfile="Previous content",
            tofile="Current content",
            lineterm=""
        )

        preview = "\n".join(islice(differences, 80))[:12000]

        return format_html(
            "<pre style='white-space: pre-wrap;'>{}</pre>",
            preview
        )

    @admin.action(description="Accept reviewed source changes")
    def accept_reviewed_changes(self, request, queryset):

        updated = queryset.exclude(
            pending_source_snapshot=""
        ).filter(
            source_check_error=""
        ).update(
            source_snapshot=F("pending_source_snapshot"),
            pending_source_snapshot=""
        )

        self.message_user(
            request,
            f"{updated} source snapshot(s) updated after review."
        )
