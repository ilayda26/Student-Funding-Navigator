
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.db import transaction

from .models import StudentProfile

User = get_user_model()


class StudentRegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    nationality = forms.CharField(
        max_length=100,
        required=True
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"]

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email address is already registered."
            )

        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]

        if commit:
            with transaction.atomic():
                user.save()

                StudentProfile.objects.create(
                    user=user,
                    nationality=self.cleaned_data["nationality"]
                )

        return user


class StudentProfileForm(forms.ModelForm):

    master_started_in_germany = forms.NullBooleanField(
        required=False,
        widget=forms.NullBooleanSelect
    )

    university_recognized = forms.NullBooleanField(
        required=False,
        widget=forms.NullBooleanSelect
    )

    has_language_certificate = forms.NullBooleanField(
        required=False,
        widget=forms.NullBooleanSelect
    )

    has_eu_citizenship = forms.NullBooleanField(
        required=False,
        label="Do you hold citizenship of an EU country?",
        widget=forms.NullBooleanSelect
    )

    first_degree_completed_abroad = forms.NullBooleanField(
        required=False,
        label="First degree completed outside Germany",
        widget=forms.NullBooleanSelect
    )

    social_engagement = forms.NullBooleanField(
        required=False,
        label="Social or voluntary engagement",
        widget=forms.NullBooleanSelect
    )

    has_german_language_proof = forms.NullBooleanField(
        required=False,
        label="Do you have proof of your German language level?",
        widget=forms.NullBooleanSelect
    )

    full_time_study = forms.NullBooleanField(
        required=False,
        label="Are you studying full-time?",
        widget=forms.NullBooleanSelect
    )


    class Meta:
        model = StudentProfile

        fields = [
            "nationality",
            "has_eu_citizenship",
            "current_country",
            "university_name",
            "university_status",
            "university_recognized",
            "first_degree_date",
            "first_degree_completed_abroad",
            "master_started_in_germany",
            "master_duration_semesters",
            "remaining_semesters",
            "months_in_germany",
            "german_language_level",
            "has_language_certificate",
            "social_engagement",
            "has_german_language_proof",
            "full_time_study",
            "current_master_semester",
        ]

        labels = {
            "university_status": "University status in Germany",
        }

        widgets = {
            "first_degree_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"}
            ),
        }

    
    def clean(self):
        cleaned_data = super().clean()

        duration = cleaned_data.get("master_duration_semesters")
        remaining = cleaned_data.get("remaining_semesters")
        semester = cleaned_data.get("current_master_semester")
        master_started = cleaned_data.get("master_started_in_germany")

        if duration is not None and duration == 0:
            self.add_error(
                "master_duration_semesters",
                "Programme duration must be greater than zero."
            )

        if duration is not None and remaining is not None:
            if remaining > duration:
                self.add_error(
                    "remaining_semesters",
                    "Remaining semesters cannot exceed programme duration."
                )

        if semester is not None:

            if semester < 1:
                self.add_error(
                    "current_master_semester",
                    "Current semester must be at least 1."
                )

            elif duration is not None and semester > duration:
                self.add_error(
                    "current_master_semester",
                    "Current semester cannot exceed programme duration."
                )

            elif master_started is False:
                self.add_error(
                    "current_master_semester",
                    "Leave this field empty if your Master's programme has not started in Germany."
                )

        return cleaned_data
