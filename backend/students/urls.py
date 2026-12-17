
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("register/", views.register, name="register"),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="students/login.html"
        ),
        name="login"
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(next_page="login"),
        name="logout"
    ),

    path("dashboard/", views.dashboard, name="dashboard"),

    path("profile/edit/", views.edit_profile, name="edit_profile"),

    path(
        "scholarships/<str:scholarship_id>/",
        views.scholarship_detail,
        name="scholarship_detail"
    ),

    path("saved-scholarships/", views.saved_scholarships_view, name="saved_scholarships"),
    path("scholarships/<str:scholarship_id>/save/", views.save_scholarship, name="save_scholarship"),
    path("scholarships/<str:scholarship_id>/remove/", views.remove_saved_scholarship, name="remove_saved_scholarship"),

    path(
        "scholarships/<str:scholarship_id>/documents/",
        views.document_checklist_view,
        name="document_checklist"
    ),

    path(
        "deadlines/",
        views.deadline_tracking_view,
        name="deadline_tracking"
    ),

    path(
        "scholarships/<str:scholarship_id>/status/",
        views.update_application_status,
        name="update_application_status"
    ),
]   



