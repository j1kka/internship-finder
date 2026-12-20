# Internship Finder (MVP)

Web platform that collects internships and entry-level jobs for Computer Science
students in Kyrgyzstan, with a link to every original advertisement.
Diploma project, Ala-Too International University. Author: Zhyldyz Kanatbekova.

Built with Django 5.2 (Python 3.10 or newer). Local database: SQLite. PostgreSQL is supported (see below).

## Functions

Ready (8):
1. Registration and login
2. Student profile with skills, university, year of study
3. List of vacancies
4. Search and filters (words, type, skill, open to novices, verified only)
5. Link to the original advertisement
6. Save vacancy and "Saved" page
7. Skill match: share of the vacancy's skills that the student has
8. Admin panel: add vacancies and mark them as verified

Planned (4): alerts for new vacancies, button "report fake or outdated vacancy",
company details page, collecting real vacancies.

Demo vacancies are marked "Demo record": they are NOT real advertisements
(invented companies, links to example.com). Replace them with real data in /admin/.

## Run it (Windows / macOS / Linux)

```
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo          # optional: demo vacancies
python manage.py createsuperuser    # for /admin/
python manage.py runserver
```
Open http://127.0.0.1:8000/ (site) and http://127.0.0.1:8000/admin/ (admin).

## Tests

```
python manage.py test
```
8 tests: skills parsing, skill match, filters, address map links, registration, profile, saving, login required.

## PostgreSQL

Set environment variables: `USE_POSTGRES=1 DB_NAME=internships DB_USER=postgres DB_PASSWORD=... DB_HOST=localhost`
and install the driver: `pip install psycopg[binary]`. Then run `python manage.py migrate`.

## Before real use

Set `DEBUG=0`, a long random `SECRET_KEY` and `ALLOWED_HOSTS` in the environment.
Contact: zhyldyz.kanatbekova@alatoo.edu.kg

