from django.contrib import admin

from .models import AIProvider, Attempt, FullTest, SkillAttempt, UserSettings


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "prompt_title", "test_type", "mode",
                    "task_number", "overall_band", "status")
    list_filter = ("test_type", "mode", "status")


@admin.register(UserSettings)
class UserSettingsAdmin(admin.ModelAdmin):
    list_display = ("user", "target_band", "exam_date", "weekly_goal")


@admin.register(AIProvider)
class AIProviderAdmin(admin.ModelAdmin):
    # Deliberately no api_key column: keys stay out of list views.
    list_display = ("name", "user", "model", "base_url", "created_at")


@admin.register(SkillAttempt)
class SkillAttemptAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "skill", "test_id", "mode",
                    "score_raw", "score_total", "band")
    list_filter = ("skill", "mode")


@admin.register(FullTest)
class FullTestAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "test_id", "overall_band")
