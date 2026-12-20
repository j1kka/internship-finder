from django.conf import settings
from django.db import models


def parse_skills(text):
    """Turn 'Python, django ,SQL' into a set of lower-case skills."""
    return {s.strip().lower() for s in (text or "").split(",") if s.strip()}


class Vacancy(models.Model):
    INTERNSHIP = "internship"
    ENTRY = "entry"
    KIND_CHOICES = [(INTERNSHIP, "Internship"), (ENTRY, "Entry-level job")]

    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default=INTERNSHIP)
    location = models.CharField(max_length=100, blank=True, default="Bishkek")
    address = models.CharField(
        max_length=250, blank=True, help_text="Office address, e.g. Bishkek, Ibraimova 115/1"
    )
    skills = models.CharField(
        max_length=300, blank=True, help_text="Comma separated, e.g. Python, SQL, Git"
    )
    source_url = models.URLField(help_text="Link to the original advertisement")
    contact = models.CharField(max_length=200, blank=True)
    posted_date = models.DateField()
    deadline = models.DateField(null=True, blank=True)
    open_to_novices = models.BooleanField(default=True)
    verified = models.BooleanField(
        default=False, help_text="Checked by an administrator"
    )
    is_demo = models.BooleanField(default=False, help_text="Demo record, not a real ad")

    class Meta:
        ordering = ["-posted_date", "-id"]
        verbose_name_plural = "vacancies"

    def __str__(self):
        return f"{self.title} - {self.company}"

    @property
    def skill_set(self):
        return parse_skills(self.skills)

    def match_for(self, profile_skills):
        """Share (0-100) of the vacancy's skills that the student already has."""
        required = self.skill_set
        if not required:
            return None
        return round(100 * len(required & parse_skills(profile_skills)) / len(required))


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    university = models.CharField(max_length=200, blank=True)
    year_of_study = models.PositiveSmallIntegerField(null=True, blank=True)
    skills = models.CharField(
        max_length=300, blank=True, help_text="Comma separated, e.g. Python, SQL, Git"
    )

    def __str__(self):
        return f"Profile of {self.user}"


class SavedVacancy(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    vacancy = models.ForeignKey(Vacancy, on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "vacancy")
