
from datetime import date
from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.http import HttpResponseBadRequest, HttpResponseForbidden

from .forms import StudentRegistrationForm, StudentProfileForm
from .models import SavedScholarship, DocumentChecklistItem

from scholarships.models import Scholarship
from scholarships.services import evaluate_eligibility


# Student access control

def student_required(view_func):

    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):

        if not hasattr(request.user, "student_profile"):
            if request.user.is_staff:
                return redirect("admin:index")

            return HttpResponseForbidden("Student profile required.")

        return view_func(request, *args, **kwargs)

    return login_required(wrapped_view)


# 1. Registration

def register(request):
    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Your account has been created successfully!"
            )
            return redirect("login")

    else:
        form = StudentRegistrationForm()

    return render(request, "students/register.html", {
        "form": form
    })


# 2. Dashboard

@student_required
def dashboard(request):

    student = request.user.student_profile

    scholarships = Scholarship.objects.all().order_by(
        "provider", "name"
    )

    total_scholarships = scholarships.count()

    saved_count = SavedScholarship.objects.filter(
        user=request.user
    ).count()

    search_query = request.GET.get("q", "").strip()
    selected_degree = request.GET.get("degree_level", "").strip()
    selected_status = request.GET.get("status", "").strip()

    valid_statuses = {
        "potentially_eligible",
        "needs_review",
        "not_eligible"
    }

    if selected_status not in valid_statuses:
        selected_status = ""

    if search_query:
        scholarships = scholarships.filter(
            Q(name__icontains=search_query)
            | Q(provider__icontains=search_query)
            | Q(target_country__icontains=search_query)
        )

    if selected_degree:
        scholarships = scholarships.filter(
            degree_level__iexact=selected_degree
        )

    scholarship_results = []

    for scholarship in scholarships:
        result = evaluate_eligibility(student, scholarship)

        if selected_status and result["status"] != selected_status:
            continue

        scholarship_results.append({
            "scholarship": scholarship,
            "result": result
        })

    return render(request, "students/dashboard.html", {
        "scholarship_results": scholarship_results,
        "search_query": search_query,
        "selected_degree": selected_degree,
        "selected_status": selected_status,
        "total_scholarships": total_scholarships,
        "saved_count": saved_count
    })


# 3. Student profile

@student_required
def edit_profile(request):

    profile = request.user.student_profile

    if request.method == "POST":
        form = StudentProfileForm(request.POST, instance=profile)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Your profile has been updated successfully!"
            )
            return redirect("dashboard")

    else:
        form = StudentProfileForm(instance=profile)

    return render(request, "students/edit_profile.html", {
        "form": form
    })


# 4. Scholarship details

@student_required
def scholarship_detail(request, scholarship_id):

    student = request.user.student_profile

    scholarship = get_object_or_404(
        Scholarship,
        scholarship_id=scholarship_id
    )

    result = evaluate_eligibility(student, scholarship)

    is_saved = SavedScholarship.objects.filter(
        user=request.user,
        scholarship=scholarship
    ).exists()

    return render(request, "students/scholarship_detail.html", {
        "scholarship": scholarship,
        "result": result,
        "is_saved": is_saved
    })


# 5. Saved scholarships

@student_required
def saved_scholarships_view(request):

    saved_items = SavedScholarship.objects.filter(
        user=request.user
    ).select_related("scholarship")

    status_choices = SavedScholarship._meta.get_field(
        "application_status"
    ).choices

    return render(request, "students/saved_scholarships.html", {
        "saved_items": saved_items,
        "status_choices": status_choices
    })


# 6. Save scholarship

@student_required
@require_POST
def save_scholarship(request, scholarship_id):

    scholarship = get_object_or_404(
        Scholarship,
        scholarship_id=scholarship_id
    )

    SavedScholarship.objects.get_or_create(
        user=request.user,
        scholarship=scholarship
    )

    return redirect(
        "scholarship_detail",
        scholarship_id=scholarship_id
    )


# 7. Remove saved scholarship

@student_required
@require_POST
def remove_saved_scholarship(request, scholarship_id):

    saved_item = get_object_or_404(
        SavedScholarship,
        user=request.user,
        scholarship__scholarship_id=scholarship_id
    )

    saved_item.delete()

    return redirect("saved_scholarships")


# 8. Document checklist

@student_required
def document_checklist_view(request, scholarship_id):

    scholarship = get_object_or_404(
        Scholarship,
        scholarship_id=scholarship_id
    )

    application = scholarship.application or {}
    documents = application.get("required_documents", [])

    required_documents = []

    if isinstance(documents, list):
        for document in documents:
            if isinstance(document, str):
                document = document.strip()

                if document and len(document) <= 255:
                    required_documents.append(document)

    required_documents = list(dict.fromkeys(required_documents))

    checklist_items = DocumentChecklistItem.objects.filter(
        user=request.user,
        scholarship=scholarship,
        document_name__in=required_documents
    )

    if request.method == "POST":

        try:
            document_id = int(request.POST.get("document_id", ""))

            if not 1 <= document_id <= 2**63 - 1:
                raise ValueError

        except (ValueError, TypeError):
            return HttpResponseBadRequest("Invalid document ID.")

        item = get_object_or_404(
            checklist_items,
            id=document_id
        )

        item.is_completed = not item.is_completed
        item.save(update_fields=["is_completed", "updated_at"])

        return redirect(
            "document_checklist",
            scholarship_id=scholarship_id
        )

    for document in required_documents:
        DocumentChecklistItem.objects.get_or_create(
            user=request.user,
            scholarship=scholarship,
            document_name=document
        )

    total_documents = checklist_items.count()

    completed_documents = checklist_items.filter(
        is_completed=True
    ).count()

    progress = (
        round(completed_documents / total_documents * 100)
        if total_documents > 0 else 0
    )

    return render(request, "students/document_checklist.html", {
        "scholarship": scholarship,
        "checklist_items": checklist_items,
        "total_documents": total_documents,
        "completed_documents": completed_documents,
        "progress": progress
    })


# 9. Deadline tracking

@student_required
def deadline_tracking_view(request):

    saved_items = SavedScholarship.objects.filter(
        user=request.user
    ).select_related("scholarship")

    today = timezone.localdate()
    deadline_items = []

    for item in saved_items:

        application = item.scholarship.application or {}
        raw_deadline = application.get("deadline")

        deadline_date = None

        if isinstance(raw_deadline, str):
            try:
                deadline_date = parse_date(raw_deadline)
            except ValueError:
                deadline_date = None

        if deadline_date:

            if deadline_date < today:
                status = "overdue"

            elif deadline_date == today:
                status = "due_today"

            else:
                status = "upcoming"

            display_deadline = deadline_date.strftime("%d %B %Y")

        elif raw_deadline:
            status = "needs_review"
            display_deadline = str(raw_deadline)

        else:
            status = "unknown"
            display_deadline = "Not verified / Not extracted"

        deadline_items.append({
            "scholarship": item.scholarship,
            "deadline": display_deadline,
            "deadline_date": deadline_date,
            "status": status
        })

    deadline_items.sort(
        key=lambda item: item["deadline_date"] or date.max
    )

    return render(request, "students/deadline_tracking.html", {
        "deadline_items": deadline_items
    })


# 10. Application status tracking

@student_required
@require_POST
def update_application_status(request, scholarship_id):

    saved_item = get_object_or_404(
        SavedScholarship,
        user=request.user,
        scholarship__scholarship_id=scholarship_id
    )

    new_status = request.POST.get("application_status")

    valid_statuses = dict(
        SavedScholarship._meta.get_field(
            "application_status"
        ).choices
    )

    if new_status not in valid_statuses:
        return HttpResponseBadRequest("Invalid application status.")

    saved_item.application_status = new_status
    saved_item.save(update_fields=["application_status"])

    messages.success(
        request,
        "Application status updated successfully."
    )

    return redirect("saved_scholarships")
