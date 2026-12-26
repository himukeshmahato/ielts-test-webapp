from django.contrib.auth import views as django_auth_views
from django.urls import path, reverse_lazy

from . import auth_views, skill_views, soc_dashboard, views, book_views, training, writing_workshop, listening_workshop, reading_workshop, speaking_workshop, dictation, retest

urlpatterns = [
    # Public pages
    path("", views.landing, name="landing"),
    path("healthz", views.healthz, name="healthz"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.login_page, name="login"), path("login/password/", auth_views.password_login, name="login_password"), path("login/google/", auth_views.google_login, name="login_google"), path("login/otp/send/", auth_views.otp_send, name="login_otp_send"), path("login/otp/verify/", auth_views.otp_verify, name="login_otp_verify"),
    path("logout/", django_auth_views.LogoutView.as_view(), name="logout"),
    path("password/change/", django_auth_views.PasswordChangeView.as_view(
        template_name="writing/password_change.html",
        success_url=reverse_lazy("password_change_done"),
    ), name="password_change"),
    path("password/change/done/", django_auth_views.PasswordChangeDoneView.as_view(
        template_name="writing/password_change_done.html",
    ), name="password_change_done"),

    # The app itself (all login-required, enforced in the views)
    path("dashboard/", views.dashboard, name="dashboard"),
    path("training/", training.training, name="training"),
    path("training/writing/", writing_workshop.workshop, name="writing_workshop"),
    path("training/writing/review/", writing_workshop.review, name="writing_workshop_review"),
    path("training/listening/", listening_workshop.workshop, name="listening_workshop"),
    path("training/listening/check/", listening_workshop.check, name="listening_workshop_check"),
    path("training/reading/", reading_workshop.workshop, name="reading_workshop"),
    path("training/reading/check/", reading_workshop.check, name="reading_workshop_check"),
    path("training/dictation/", dictation.workshop, name="dictation_workshop"),
    path("training/speaking/", speaking_workshop.workshop, name="speaking_workshop"),
    path("training/speaking/review/", speaking_workshop.review, name="speaking_workshop_review"),
    path("tips/", training.tips, name="training_tips"),
    path("mocks/", views.mock_list, name="mock_list"),
    path("mock/<int:mock_id>/", views.exam_mock, name="exam_mock"),
    path("practice/", views.practice_list, name="practice_list"),
    path("practice/<slug:question_id>/", views.exam_practice, name="exam_practice"),
    path("draft/save/", views.draft_save, name="draft_save"),
    path("result/<int:pk>/", views.result, name="result"),
    path("result/<int:pk>/retest/", retest.writing_retest, name="writing_retest"),
    path("result/<int:pk>/remark/", views.remark, name="remark"),
    path("result/<int:pk>/band9/<int:task_number>/", views.band9,
         name="band9"),
    path("history/", views.history, name="history"),
    path("history/<int:pk>/delete/", views.delete_attempt, name="delete_attempt"),
    path("settings/", views.settings_page, name="settings"),
    # Owner-only SOC incident dashboard (see writing/soc_dashboard.py)
    path("soc/", soc_dashboard.soc_dashboard, name="soc_dashboard"),
    path("settings/providers/<int:pk>/delete/", views.delete_provider,
         name="delete_provider"),
    path("pin/", views.pin_login, name="pin_login"),

    # Exam library: Listening / Reading / Speaking + full tests
    path("library/", skill_views.library, name="library"),
    path("books/", skill_views.library, name="books"),
    path("private-files/", book_views.books, name="private_books"),
    path("books/read-writing-images/", book_views.read_writing_images, name="read_writing_images"),
    path("books/<int:book>/<int:test_id>/<str:skill>/", book_views.book_exam, name="book_exam"),
    path("library/speaking/<int:test_id>/", skill_views.speaking_test,
         name="speaking_test"),
    path("library/<str:skill>/<int:test_id>/", skill_views.skill_test,
         name="skill_test"),
    path("skill-result/<int:pk>/", skill_views.skill_result,
         name="skill_result"),
    path("skill-result/<int:pk>/speaking-feedback/", skill_views.speaking_feedback,
         name="speaking_feedback"),
    path("full-test/<int:test_id>/start/", skill_views.full_test_start,
         name="full_test_start"),
    path("full-test/<int:pk>/", skill_views.full_test_result,
         name="full_test_result"),
]
