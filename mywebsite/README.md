# Personal Blog — Django Project Guide

This is a Django personal-blog website with four public views: Home, All Blog Posts, a single post page, and an Author profile page. Content, tags, authors, comments, and image uploads are managed from Django Admin.

## Quick start

1. Open a terminal in this folder.
2. Activate the virtual environment:

   ```bash
   source .venv/bin/activate
   ```

3. Ensure the project secret is available in the parent `.env` file:

   ```text
   MYWEBSITE_SECRET_KEY=your-secret-value
   ```

4. Apply database migrations and start the development server:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

5. Open the local website at `http://127.0.0.1:8000/` and Admin at `http://127.0.0.1:8000/admin/`.

## Visual map

```text
Home (/)
 ├─ Panda welcome section
 ├─ Latest Featured Posts (latest 6 posts)
 │   ├─ Card image: 4:3
 │   ├─ Preview text
 │   └─ Clickable tags
 └─ Explore All Blogs → All Blog Posts

All Blog Posts (/all-posts/)
 ├─ Topic filter
 ├─ Paginated post cards
 └─ Post card → Full post

Full Post (/all-posts/<slug>/)
 ├─ Breadcrumbs
 ├─ Hero image: 16:9
 ├─ Author link → Author profile
 └─ Comments and comment form

Author Profile (/authors/<id>/)
 ├─ Circular profile image: 1:1
 ├─ Email and mail button
 └─ Author's post list with icon image: 1:1
```

> A live website screenshot is not committed to the repository because it becomes outdated whenever content or uploaded images change. Use the local URLs above for the current visual result.

## Public routes

| URL | Purpose |
|---|---|
| `/` | Home page with the latest six posts and a tag filter. |
| `/all-posts/` | All posts, tag filtering, and pagination. |
| `/all-posts/<slug>/` | One full blog post and its comments. |
| `/authors/<id>/` | One author profile and that author's posts. |
| `/admin/` | Django content-management interface. |

## Project structure

```text
mywebsite/
├── blogs/
│   ├── admin.py                 # Django Admin configuration
│   ├── forms.py                 # Comment form
│   ├── models.py                # Author, Post, Tag, Comment models
│   ├── views.py                 # Page and form request logic
│   ├── urls.py                  # Blog URLs
│   ├── migrations/              # Database history; do not delete
│   ├── static/blogs/images/
│   │   └── panda.png            # Only the fixed Home hero panda
│   └── templates/blogs/
│       ├── 01_index.html        # Home page
│       ├── 02_blog_list.html    # All Blog Posts page
│       ├── 03_posts.html        # Full post page
│       ├── 04_author_profile.html
│       └── includes/
│           ├── posts.html       # Reusable post card
│           ├── post_thumbnail.html
│           └── image_placeholder.html
├── media/                       # Admin-uploaded files; do not put code here
│   ├── author_images/
│   └── post_images/
│       ├── card_4x3/
│       ├── hero_16x9/
│       └── icon_1x1/
├── mywebsite/
│   ├── settings.py
│   └── urls.py
├── static/style.css             # All public-site styles
├── templates/base.html          # Shared page shell
└── templates/404.html           # Missing-post page
```

## Data model

### Author

An Author has:

- First name and last name
- Email address
- Optional `profile_image`

The profile image is saved under `media/author_images/`. The display is a circle, so use a square source image.

### Post

Each Post has:

- Title, slug, preview, full content, publish date
- One author
- Any number of tags
- Three optional image variants

| Field | Where it appears | Ratio | Recommended source size |
|---|---|---:|---:|
| `icon_image` | Author profile post list | 1:1 | 400 × 400 px |
| `card_image` | Home and All Blog Posts cards | 4:3 | 1200 × 900 px |
| `hero_image` | Full post page | 16:9 | 1600 × 900 px |

### Tag

A Tag is a reusable topic label. Clicking a tag filters posts by that topic.

### Comment

A Comment has a visitor name, email, message, date, and the post it belongs to.

## Image upload system

All changeable images are uploaded through Django Admin. Image files are not stored inside the SQLite database; the database stores their relative file path, while the actual files live in `media/`.

### Posts

On **Admin → Posts → Add post** (or Edit post), the image upload order is:

1. **Icon image**
2. **Card image**
3. **Hero image**

The name is automatic. For example, a post with slug `python-introduction` is saved as:

```text
media/post_images/icon_1x1/python-introduction.png
media/post_images/card_4x3/python-introduction.png
media/post_images/hero_16x9/python-introduction.png
```

The extension matches the uploaded file (`.png`, `.jpg`, `.jpeg`, or `.webp`). You can choose any local filename in the file picker; the system creates the final name from the post slug.

### Authors

On **Admin → Authors → Add author** (or Edit author), upload **Profile image**. Use a square file, ideally 400 × 400 px or 800 × 800 px. The file is saved as:

```text
media/author_images/<author-full-name-as-slug>.<extension>
```

Example:

```text
media/author_images/piyush-kumar.jpeg
```

### Missing image behavior

There is no default post image and no default author panda image. If an uploaded image is unavailable, the corresponding frame displays:

```text
Image not available
Upload image from Admin
```

This appears consistently on post cards, post hero areas, author profile photos, and author post icons.

### Why image updates now appear correctly

The image URL includes the file's last-modified time as a version query, for example:

```text
/media/post_images/card_4x3/python-introduction.png?v=1796194138
```

When an image is replaced, the version changes. Browsers then request the new file rather than reusing an old cached image. If a file is manually deleted while its database path remains, the site safely shows the placeholder instead of a broken image.

## Django Admin

### Posts list

The Posts list shows:

```text
TITLE | IMAGES | DATE | AUTHOR
```

`IMAGES` reports the number of uploaded variants, such as `3 / 3`.

### Authors list

The Authors list shows:

```text
AUTHOR | EMAIL | PHOTO
```

`PHOTO` is a status icon:

- ✓: profile image exists
- ✕: no profile image uploaded

### Time format

The project uses `Asia/Kolkata` and 24-hour time. Admin dates and comment/post timestamps use this format:

```text
02 Dec 2026, 14:30
```

## Reusable code and cleanup decisions

The current code intentionally keeps reusable pieces in one place:

- `includes/posts.html` renders every post card on Home and All Blog Posts.
- `includes/post_thumbnail.html` chooses card or icon images based on the display context.
- `includes/image_placeholder.html` renders the one shared missing-image placeholder.
- `models.py` centralizes image-path generation, missing-file checks, and cache-busted URLs.
- `static/style.css` is the only public-site stylesheet.

Old static post images, old image-position settings, default panda fallbacks, duplicate stylesheet files, obsolete navigation includes, and legacy image code were removed. Migration files remain because they are the database history required by Django.

## Development checks

Run these after code changes:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
```

For a local server:

```bash
python manage.py runserver 127.0.0.1:8000
```

## Important maintenance rules

1. Do not delete migration files that have already been applied.
2. Do not manually rename files inside `media/` unless you also update the database image field through Admin.
3. If you must remove an image, use the clear checkbox in its Admin edit form and save the record.
4. Keep `media/` when backing up the project; `db.sqlite3` alone does not contain uploaded image files.
5. In production, configure a proper media server or cloud storage. Django's local media route is enabled here for development because `DEBUG=True`.

## Production deployment

Install only the pinned runtime dependencies:

```bash
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
```

Copy the repository-root `.env.example` to a private deployment environment and
set real values there. Never commit `.env`, `db.sqlite3`, `media/`, or
`staticfiles/`.

For production set `DJANGO_DEBUG=false`, a comma-separated
`DJANGO_ALLOWED_HOSTS`, HTTPS settings, SMTP credentials, and a PostgreSQL
`DATABASE_URL`. The app uses local SQLite only when `DATABASE_URL` is empty.
Uploaded media needs persistent storage: use your hosting provider's persistent
disk for a small deployment, or configure object storage/CDN before scaling.

The app deliberately does not serve user uploads in production. Configure the
web server or storage provider to serve `/media/`. Static files are collected
to `staticfiles/` and should be served by the web server or a static-files
service.

### Environment variables

| Group | Variables |
|---|---|
| Required | `MYWEBSITE_SECRET_KEY` |
| Django | `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` |
| Database | `DATABASE_URL`, `DATABASE_CONN_MAX_AGE`, `DATABASE_SSLMODE` |
| HTTPS | `DJANGO_SECURE_SSL_REDIRECT`, `DJANGO_SESSION_COOKIE_SECURE`, `DJANGO_CSRF_COOKIE_SECURE`, `DJANGO_SECURE_HSTS_SECONDS`, `DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS`, `DJANGO_BEHIND_PROXY` |
| Email | `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `DEFAULT_FROM_EMAIL`, `SERVER_EMAIL` |
| Runtime | `COMMENT_RATE_LIMIT_MAX`, `COMMENT_RATE_LIMIT_SECONDS`, `DJANGO_LOG_LEVEL` |

Image uploads accept verified JPEG, PNG, and WebP files up to 5 MB. Valid
comments are rate-limited per client and post (default: 3 per minute) to reduce
repeat submissions without an external service.

## Verification

Run the local quality checks before a release:

```bash
python manage.py check
python manage.py check --deploy
python manage.py makemigrations --check --dry-run
python manage.py test
python -m pip check
```
