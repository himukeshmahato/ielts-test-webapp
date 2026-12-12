from django.conf import settings
from django.db import models


class Attempt(models.Model):
    """One sitting: either a full mock (both tasks) or single-task practice.

    Drafts are saved here too while writing, so a browser crash or a
    Render free-tier restart does not lose the essay.

    Each attempt belongs to a user. The user field is nullable only so
    attempts written before login existed survive the migration; the
    first person who registers claims those old attempts (see the
    register view).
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

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attempts",
        null=True,
        blank=True,
    )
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
    # Full examiner feedback as returned by the AI (see marking.py).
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
    """Per-user preferences: target band, exam date and weekly goal.

    One row per user, created the first time they open the dashboard
    or settings page. The user field is nullable for the single legacy
    row from before login existed; the first registered user claims it.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="writing_settings",
        null=True,
        blank=True,
    )
    target_band = models.FloatField(default=7.0)
    exam_date = models.DateField(null=True, blank=True)
    weekly_goal = models.PositiveIntegerField(default=3)
    # Which AI marks this user's essays: "auto" (try the best
    # available provider, fall back if one fails), a built-in name
    # ("groq", "openrouter", "gemini"), or "custom:<provider id>"
    # for one of the user's own AIProvider rows below.
    ai_mode = models.CharField(max_length=50, default="auto")

    def __str__(self):
        who = self.user.username if self.user else "legacy"
        return f"Settings for {who} (target band {self.target_band})"

    @classmethod
    def load(cls, user):
        """Get (or create) the settings row for this user."""
        obj, _ = cls.objects.get_or_create(user=user)
        return obj


class AIProvider(models.Model):
    """A user's own AI provider, added on the settings page.

    Anything that speaks the OpenAI chat-completions format works:
    the app POSTs to {base_url}/chat/completions with the API key as
    a Bearer token. The key is stored in the user's account and only
    ever used to mark that user's essays; it is shown masked.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ai_providers",
    )
    name = models.CharField(max_length=80)
    base_url = models.URLField(max_length=300)
    api_key = models.CharField(max_length=300)
    model = models.CharField(max_length=150)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Newest first: in Auto mode the most recently added provider
        # is tried before the built-in ones.
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.name} ({self.model}) for {self.user.username}"

    @property
    def masked_key(self):
        """Key hint for the settings page, e.g. "sk-...a1b2"."""
        key = self.api_key or ""
        if len(key) <= 4:
            return "...."
        return f"{key[:3]}...{key[-4:]}"
