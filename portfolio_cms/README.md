# Portfolio CMS — Flask

A fully dynamic, database-driven portfolio site with a built-in CMS admin panel and GitHub repo sync.

---

## Project Structure

```
portfolio_cms/
├── app.py              # Main Flask application & public routes
├── admin.py            # Admin Blueprint (login, CRUD for projects/blogs/contacts)
├── github_sync.py      # Syncs GitHub public repos → Project table
├── models.py           # SQLAlchemy models (Admin, SiteSettings, Project, Blog, Contact)
├── config.py           # App configuration
├── wsgi.py             # WSGI entry point (Gunicorn / production)
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── projects.html
│   ├── blog.html
│   ├── blog_post.html
│   ├── contact.html
│   ├── admin_login.html
│   └── admin_dashboard.html
└── static/
    └── uploads/
        └── images/     # Hero & project image uploads land here
```

---

## Quick Start

```bash
# 1. Create & activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) set environment variables
export SECRET_KEY="your-secret-key-here"
export GITHUB_USERNAME="your_github_username"

# 4. Run
python app.py
```

Open http://127.0.0.1:5000

---

## Default Admin Credentials

| Field    | Value    |
|----------|----------|
| Username | admin    |
| Password | admin123 |

**Change the password immediately after first login** by updating the hashed value in the DB or adding a change-password route.

---

## Environment Variables

| Variable          | Default              | Description                          |
|-------------------|----------------------|--------------------------------------|
| `SECRET_KEY`      | `change-this-…`      | Flask session secret (change in prod)|
| `DATABASE_URL`    | `sqlite:///app.db`   | SQLAlchemy DB URI                    |
| `GITHUB_USERNAME` | `achaudhary002`      | GitHub username to sync repos from   |

---

## Features

- **Dynamic homepage** — title, subtitle, and hero image all editable via CMS
- **Projects** — auto-synced from GitHub, also manually addable with images
- **Blog** — create, view, and delete posts; individual post pages
- **Contact form** — messages stored in DB, viewable & deletable in admin
- **Admin dashboard** — full CRUD for all content, protected by login
- **GitHub sync** — runs on startup + manually via "Sync" button in dashboard
- **File uploads** — hero image & project thumbnails stored in `static/uploads/images/`
- **Flash messages** — success/error feedback on all form actions

---

## Production Deployment

```bash
# Using Gunicorn
gunicorn wsgi:app --bind 0.0.0.0:8000 --workers 4
```

For Nginx, proxy to port 8000 and serve `static/` directly.

Set `SECRET_KEY` and `DATABASE_URL` as real environment variables in production.
