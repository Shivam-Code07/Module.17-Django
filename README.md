# Module 17 — Django Personal Blog

The deployable application is in [`mywebsite/`](mywebsite/README.md). It is a
Django personal blog with Admin-managed posts, authors, tags, comments, and
image uploads.

## Start locally

```bash
cd mywebsite
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env
python manage.py migrate
python manage.py runserver
```

Set a real `MYWEBSITE_SECRET_KEY` in the local `.env` before starting. See the
application README for media, environment variables, tests, and deployment.
