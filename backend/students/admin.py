
from django.contrib import admin
from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'nationality',
        'current_country',
        'university_name',
        'months_in_germany',
    )

    search_fields = (
        'user__username',
        'nationality',
        'university_name',
    )

    list_filter = (
        'nationality',
        'current_country',
        'master_started_in_germany',
        'has_language_certificate',
    )
