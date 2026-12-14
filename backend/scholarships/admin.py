from django.contrib import admin
from .models import Scholarship


@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'provider',
        'degree_level',
        'target_country',
        'verification_status',
    )

    search_fields = ('name', 'provider')
    list_filter = ('degree_level', 'target_country', 'verification_status')
