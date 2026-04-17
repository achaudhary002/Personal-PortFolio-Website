import requests
from models import db, Project


def sync_github(app, username: str):
    """
    Fetch public repos for `username` from the GitHub API and upsert
    them into the Project table.  Runs inside an app context.
    """
    url = f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated"

    try:
        res = requests.get(url, timeout=10,
                           headers={"Accept": "application/vnd.github+json"})
    except requests.RequestException as exc:
        print(f"[github_sync] Network error: {exc}")
        return

    if res.status_code != 200:
        print(f"[github_sync] GitHub API returned {res.status_code}: {res.text[:200]}")
        return

    repos = res.json()

    with app.app_context():
        for r in repos:
            name        = r.get("name", "")
            description = r.get("description") or ""
            tech        = r.get("language") or "Unknown"
            html_url    = r.get("html_url", "")

            existing = Project.query.filter_by(title=name).first()
            if existing:
                existing.description = description
                existing.tech        = tech
                existing.github_url  = html_url
                existing.link        = html_url
            else:
                db.session.add(Project(
                    title=name,
                    description=description,
                    tech=tech,
                    github_url=html_url,
                    link=html_url,
                ))

        db.session.commit()
        print(f"[github_sync] Synced {len(repos)} repos for '{username}'.")
