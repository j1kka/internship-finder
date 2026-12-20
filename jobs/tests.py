from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Profile, SavedVacancy, Vacancy, parse_skills


def make_vacancy(**kw):
    data = dict(
        title="Python intern",
        company="Demo Co",
        kind="internship",
        skills="Python, SQL, Git",
        source_url="https://example.com/1",
        posted_date=date.today(),
    )
    data.update(kw)
    return Vacancy.objects.create(**data)


class ModelTests(TestCase):
    def test_parse_skills(self):
        self.assertEqual(parse_skills(" Python, sql ,,GIT "), {"python", "sql", "git"})

    def test_match(self):
        v = make_vacancy()
        self.assertEqual(v.match_for("python, git"), 67)
        self.assertEqual(v.match_for(""), 0)
        self.assertIsNone(make_vacancy(skills="").match_for("python"))


class ViewTests(TestCase):
    def setUp(self):
        self.v1 = make_vacancy()
        self.v2 = make_vacancy(
            title="Frontend junior", kind="entry", skills="HTML, CSS", verified=True,
            open_to_novices=False,
        )

    def test_list_and_original_link(self):
        r = self.client.get(reverse("vacancy_list"))
        self.assertContains(r, "Python intern")
        self.assertContains(r, "https://example.com/1")

    def test_address_map_links(self):
        v = make_vacancy(title="With address", address="Bishkek, Ibraimova 115/1")
        r = self.client.get(reverse("vacancy_detail", args=[v.pk]))
        self.assertContains(r, "Open in Google Maps")
        self.assertContains(r, "Open in 2GIS")
        self.assertContains(r, "Ibraimova%20115/1")
        r = self.client.get(reverse("vacancy_detail", args=[self.v1.pk]))
        self.assertNotContains(r, "Open in Google Maps")

    def test_filters(self):
        r = self.client.get(reverse("vacancy_list"), {"kind": "entry"})
        self.assertContains(r, "Frontend junior")
        self.assertNotContains(r, "Python intern")
        r = self.client.get(reverse("vacancy_list"), {"q": "python"})
        self.assertNotContains(r, "Frontend junior")
        r = self.client.get(reverse("vacancy_list"), {"verified": "1"})
        self.assertContains(r, "Frontend junior")
        self.assertNotContains(r, "Python intern")
        r = self.client.get(reverse("vacancy_list"), {"novices": "1"})
        self.assertNotContains(r, "Frontend junior")
        r = self.client.get(reverse("vacancy_list"), {"skill": "css"})
        self.assertContains(r, "Frontend junior")

    def test_register_login_profile_match_and_save(self):
        r = self.client.post(
            reverse("register"),
            {"username": "ala", "email": "a@x.kg", "password1": "Str0ng-pass-77", "password2": "Str0ng-pass-77"},
        )
        self.assertRedirects(r, reverse("profile"))
        self.assertTrue(Profile.objects.filter(user__username="ala").exists())

        r = self.client.post(
            reverse("profile"),
            {"university": "Ala-Too", "year_of_study": 4, "skills": "Python, Git"},
        )
        self.assertRedirects(r, reverse("profile"))

        r = self.client.get(reverse("vacancy_detail", args=[self.v1.pk]))
        self.assertContains(r, "Skill match 67%")

        self.client.post(reverse("toggle_save", args=[self.v1.pk]))
        self.assertEqual(SavedVacancy.objects.count(), 1)
        self.assertContains(self.client.get(reverse("saved_list")), "Python intern")
        self.client.post(reverse("toggle_save", args=[self.v1.pk]))
        self.assertEqual(SavedVacancy.objects.count(), 0)

    def test_save_requires_login(self):
        r = self.client.post(reverse("toggle_save", args=[self.v1.pk]))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login/", r["Location"])

    def test_profile_year_validation(self):
        User.objects.create_user("bob", password="x-Pass-12345")
        self.client.login(username="bob", password="x-Pass-12345")
        r = self.client.post(reverse("profile"), {"year_of_study": 9, "skills": "x"})
        self.assertContains(r, "Year of study must be from 1 to 6")
