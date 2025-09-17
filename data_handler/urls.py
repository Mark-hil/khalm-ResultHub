from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Health check endpoint
    path("health/", views.health_check, name="health_check"),
    # path("", views.landing_page, name="landing_page"),
    path("", views.dashboard, name="dashboard"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("collect-user-data/", views.collect_user_data, name="collect_user_data"),
    path(
        "add-test-results/<int:user_id>/",
        views.add_test_results,
        name="add_test_results",
    ),
    path(
        "choose-transmission/<int:user_id>/",
        views.choose_transmission,
        name="choose_transmission",
    ),
    path("generate-pdf/<int:user_id>/", views.generate_pdf, name="generate_pdf"),
    path("users/", views.user_data_list, name="user_data_list"),
    path("users/<int:user_id>/", views.user_detail, name="user_detail"),
    path("view-all-reports/", views.view_all_reports, name="view_all_reports"),
    path('export-all-reports/', views.export_all_reports_pdf, name='export_all_reports_pdf'),
    path('export-all-reports-csv/', views.export_all_reports_csv, name='export_all_reports_csv'),
    path("generate-all-pdfs/", views.generate_all_pdfs, name="generate_all_pdfs"),
    path("generate-class-pdf/", views.generate_class_pdf, name="generate_class_pdf"),
    path("import-csv/", views.import_csv, name="import_csv"),
    path("user/<int:user_id>/delete/", views.delete_user, name="delete_user"),
    path("user/<int:user_id>/update/", views.update_user, name="update_user"),
    path("signup/", views.signup_view, name="signup"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="auth/login.html"),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(template_name="auth/logout.html"),
        name="logout",
    ),
]
