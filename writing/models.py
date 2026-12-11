from django.db import models


class Attempt(models.Model):
    """One sitting: either a full mock (both tasks) or single-task practice.

    Drafts are saved here too while writing, so a browser crash or a
    Render free-tier restart does not lose the essay.
    """

    ACADEMIC = "academic"
    GENERAL = "general"
    TEST_TYPES = [
        (ACADEMIC, "Academic"),
        (GENERAL, "General Training"),
    ]

    MOCK = "mock"
    PRACTICE = "practice"
    MODES = [
        (MOCK, "Full mock test"),
        (PRACTICE, "Practice"),
    ]

    DRAFT = "draft"
    SUBMITTED = "submitted"  # handed in, but no AI feedback (e.g. no API key)
    MARKED = "marked"
    STATUSES = [
        (DRAFT, "Draft"),
        (SUBMITTED, "Submitted"),
        (MARKED, "Marked"),
    ]

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    test_type = models.CharField(max_length=20, choices=TEST_TYPES, default=ACADEMIC)
    mode = models.CharField(max_length=20, choices=MODES, default=PRACTICE)
    # "1", "2", or "both" for a full mock
    task_number = models.CharField(max_length=10, default="2")

    prompt_title = models.CharField(max_length=200, blank=True)
    prompt_text = models.TextField(blank=True)

    essay_task1 = models.TextField(blank=True)
    essay_task2 = models.TextField(blank=True)
    word_count_task1 = models.PositiveIntegerField(default=0)
    word_count_task2 = models.PositiveIntegerField(default=0)

    time_used_seconds = models.PositiveIntegerField(default=0)

    overall_band = models.FloatField(null=True, blank=True)
    # Full examiner feedback as returned by Gemini (see marking.py).
    feedback = models.JSONField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default=DRAFT)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.prompt_title or 'Attempt'} ({self.created_at:%Y-%m-%d})"

    @property
    def total_words(self):
        return self.word_count_task1 + self.word_count_task2

    @property
    def task_label(self):
        if self.task_number == "both":
            return "Task 1 + 2"
        return f"Task {self.task_number}"

    @property
    def time_used_display(self):
        minutes, seconds = divmod(self.time_used_seconds, 60)
        return f"{minutes}m {seconds:02d}s"


class UserSettings(models.Model):
    """Settings for the single user of this app. Only one row ever exists."""

    target_band = models.FloatField(default=7.0)

    def __str__(self):
        return f"Target band {self.target_band}"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
