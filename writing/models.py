from django.conf import settings
from django.db import models


class OriginalPracticeTest(models.Model):
    """A versioned, independently authored four-skill practice test.

    Seeded with the app release and read by Django, never directly by
    browser database clients. Existing attempts keep their original IDs.
    """

    test_id = models.PositiveIntegerField(primary_key=True)
    book_number = models.PositiveSmallIntegerField()
    test_number = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    revision = models.PositiveIntegerField(default=1)
    payload = models.JSONField()
    content_hash = models.CharField(max_length=64)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["book_number", "test_number"]
        constraints = [
            models.UniqueConstraint(fields=["book_number", "test_number"],
                                    name="original_book_test_unique"),
            models.CheckConstraint(condition=models.Q(book_number__gte=1, book_number__lte=20),
                                   name="original_book_range"),
            models.CheckConstraint(condition=models.Q(test_number__gte=1, test_number__lte=4),
                                   name="original_test_range"),
        ]

    def __str__(self):
        return self.title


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
    # Band 9 rewrites the student asked for, saved so the AI is only
    # called once per task: {"1": {"answer": "...", "upgrades": [...]}}.
    # Kept separate from feedback so re-marking does not delete them.
    band9_answers = models.JSONField(default=dict, blank=True)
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


class SkillAttempt(models.Model):
    """One Listening, Reading or Speaking test sitting.

    Writing keeps its own Attempt model above (essays + AI feedback);
    the other three skills share this one. Answers and feedback are
    JSON so each skill can store what it needs: chosen answers for
    Listening/Reading, transcripts + AI feedback for Speaking.
    """

    LISTENING = "listening"
    READING = "reading"
    SPEAKING = "speaking"
    SKILLS = [
        (LISTENING, "Listening"),
        (READING, "Reading"),
        (SPEAKING, "Speaking"),
    ]

    PRACTICE = "practice"
    SIMULATION = "simulation"
    MODES = [
        (PRACTICE, "Practice"),
        (SIMULATION, "Simulation"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="skill_attempts",
    )
    skill = models.CharField(max_length=20, choices=SKILLS)
    # Stable test identifier from the bundled and original collections.
    test_id = models.PositiveIntegerField()
    mode = models.CharField(max_length=20, choices=MODES, default=PRACTICE)
    # A browser-generated sitting ID makes submission retries idempotent.
    client_session_id = models.CharField(max_length=64, blank=True, default="")
    # Which parts were taken, e.g. [1, 2, 3, 4] or [2] for one part.
    parts = models.JSONField(default=list, blank=True)
    # Listening/Reading: {"1": "TRUE", "2": "B", ...} by question number.
    # Speaking: {"part1": [transcripts], "part2": "...", "part3": [...]}
    answers = models.JSONField(default=dict, blank=True)
    score_raw = models.PositiveIntegerField(null=True, blank=True)
    score_total = models.PositiveIntegerField(null=True, blank=True)
    band = models.FloatField(null=True, blank=True)
    # Speaking AI feedback (criteria, summary, fixes).
    feedback = models.JSONField(null=True, blank=True)
    time_used_seconds = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["user", "skill", "test_id", "client_session_id"],
                condition=~models.Q(client_session_id=""),
                name="unique_skill_client_session",
            ),
        ]

    def __str__(self):
        return f"{self.get_skill_display()} Test {self.test_id} ({self.created_at:%Y-%m-%d})"

    @property
    def time_used_display(self):
        minutes, seconds = divmod(self.time_used_seconds, 60)
        return f"{minutes}m {seconds:02d}s"


class FullTest(models.Model):
    """A full four-skill test: Listening + Reading + Writing + Speaking.

    Each skill is taken one after another and linked here as it is
    finished. The overall band is the average of the four skill
    bands, rounded to the nearest half band, like the real test.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="full_tests",
    )
    # Practice Test collection number (1-4); Writing uses the mock
    # with the same number.
    test_id = models.PositiveIntegerField()
    listening = models.ForeignKey(
        SkillAttempt, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+")
    reading = models.ForeignKey(
        SkillAttempt, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+")
    speaking = models.ForeignKey(
        SkillAttempt, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+")
    writing = models.ForeignKey(
        Attempt, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+")
    overall_band = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Full Test {self.test_id} ({self.created_at:%Y-%m-%d})"

    def skill_bands(self):
        """Band per skill so far, in test order (None = not done)."""
        return {
            "listening": self.listening.band if self.listening else None,
            "reading": self.reading.band if self.reading else None,
            "writing": self.writing.overall_band if self.writing else None,
            "speaking": self.speaking.band if self.speaking else None,
        }

    def refresh_overall(self):
        """Recompute the overall band once all four skills are done."""
        bands = list(self.skill_bands().values())
        if all(band is not None for band in bands):
            self.overall_band = int((sum(bands) / 4) * 2 + 0.5) / 2
        else:
            self.overall_band = None
        return self.overall_band


class TipSourceCache(models.Model):
    """Backend-only cache of publisher title indexes and short source excerpts."""
    key = models.CharField(max_length=96, primary_key=True)
    payload = models.JSONField(default=dict)
    fetched_at = models.DateTimeField(null=True, blank=True)
    next_fetch_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Source tips cache entry"
