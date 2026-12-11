from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("mocks/", views.mock_list, name="mock_list"),
    path("mock/<int:mock_id>/", views.exam_mock, name="exam_mock"),
    path("practice/", views.practice_list, name="practice_list"),
    path("practice/<slug:question_id>/", views.exam_practice, name="exam_practice"),
    path("draft/save/", views.draft_save, name="draft_save"),
    path("result/<int:pk>/", views.result, name="result"),
    path("history/", views.history, name="history"),
    path("history/<int:pk>/delete/", views.delete_attempt, name="delete_attempt"),
    path("settings/", views.settings_page, name="settings"),
    path("pin/", views.pin_login, name="pin_login"),
]
