"""Load clearly marked DEMO vacancies so the site can be shown before real data is added.

These are NOT real advertisements: company names are invented and links
point to example.com. Replace them with real vacancies in /admin/.
"""
from datetime import date, timedelta

from django.core.management.base import BaseCommand

from jobs.models import Vacancy

DEMO = [
    ("Python intern (Django)", "Demo Company A", "internship", "Python, Django, Git",
     "Help the team build small web features. No experience required, mentoring included."),
    ("Junior frontend developer", "Demo Company B", "entry", "HTML, CSS, JavaScript",
     "Build pages from designs and fix small bugs. Students in their final year are welcome."),
    ("QA intern", "Demo Company C", "internship", "Testing, SQL",
     "Write test cases and report bugs. Open to students without experience."),
    ("Data analyst intern", "Demo Company D", "internship", "Python, SQL, Excel",
     "Prepare simple reports from company data."),
    ("Junior backend developer", "Demo Company E", "entry", "Python, SQL, Git, Docker",
     "Work on APIs under a senior developer. English level B1 or above is helpful."),
]


class Command(BaseCommand):
    help = "Create demo vacancies (marked as demo, example.com links)."

    def handle(self, *args, **options):
        created = 0
        for i, (title, company, kind, skills, desc) in enumerate(DEMO, start=1):
            _, was_created = Vacancy.objects.get_or_create(
                title=title,
                company=company,
                defaults={
                    "kind": kind,
                    "skills": skills,
                    "description": desc + "\n\n(Demo record: not a real advertisement.)",
                    "source_url": f"https://example.com/demo-vacancy-{i}",
                    "posted_date": date.today() - timedelta(days=i),
                    "deadline": date.today() + timedelta(days=30 + i),
                    "open_to_novices": True,
                    "verified": False,
                    "is_demo": True,
                },
            )
            created += was_created
        self.stdout.write(self.style.SUCCESS(f"Demo vacancies created: {created}"))
