import os
from flask import (Blueprint, render_template, request,
                   redirect, url_for, flash, current_app)
from flask_login import login_user, login_required, logout_user
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename
from models import db, Admin, Project, Blog, Contact, SiteSettings

admin = Blueprint("admin", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file_field_name):
    """Save an uploaded image; return filename or None."""
    f = request.files.get(file_field_name)
    if f and f.filename and allowed_file(f.filename):
        filename = secure_filename(f.filename)
        upload_dir = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(upload_dir, exist_ok=True)
        f.save(os.path.join(upload_dir, filename))
        return filename
    return None


# ── Auth ─────────────────────────────────────────────────────────────────────

@admin.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = Admin.query.filter_by(username=request.form["username"]).first()
        if user and check_password_hash(user.password, request.form["password"]):
            login_user(user)
            return redirect(url_for("admin.dashboard"))
        flash("Invalid credentials.", "error")
    return render_template("admin_login.html")


@admin.route("/admin/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("admin.login"))


# ── Dashboard ─────────────────────────────────────────────────────────────────

@admin.route("/admin/dashboard")
@login_required
def dashboard():
    return render_template(
        "admin_dashboard.html",
        settings=SiteSettings.get(),
        projects=Project.query.order_by(Project.id.desc()).all(),
        blogs=Blog.query.order_by(Blog.date.desc()).all(),
        contacts=Contact.query.order_by(Contact.date.desc()).all(),
    )


# ── Site Settings ─────────────────────────────────────────────────────────────

@admin.route("/admin/update-home", methods=["POST"])
@login_required
def update_home():
    settings = SiteSettings.get()
    settings.hero_title    = request.form.get("hero_title", settings.hero_title).strip()
    settings.hero_subtitle = request.form.get("hero_subtitle", settings.hero_subtitle).strip()

    img = save_upload("hero_image")
    if img:
        settings.hero_image = img

    db.session.commit()
    flash("Homepage updated successfully.", "success")
    return redirect(url_for("admin.dashboard"))


# ── GitHub Sync ───────────────────────────────────────────────────────────────

@admin.route("/admin/sync")
@login_required
def sync():
    from github_sync import sync_github
    sync_github(current_app._get_current_object(),
                current_app.config["GITHUB_USERNAME"])
    flash("GitHub repos synced.", "success")
    return redirect(url_for("admin.dashboard"))


# ── Projects ──────────────────────────────────────────────────────────────────

@admin.route("/admin/project/add", methods=["POST"])
@login_required
def add_project():
    img = save_upload("image") or "default.png"
    url = request.form.get("github", "").strip()
    db.session.add(Project(
        title=request.form["title"].strip(),
        description=request.form.get("description", "").strip(),
        tech=request.form.get("tech", "").strip(),
        github_url=url,
        link=url,
        image=img,
    ))
    db.session.commit()
    flash("Project added.", "success")
    return redirect(url_for("admin.dashboard"))


@admin.route("/admin/project/edit/<int:id>", methods=["POST"])
@login_required
def edit_project(id):
    p = Project.query.get_or_404(id)
    p.title       = request.form.get("title", p.title).strip()
    p.description = request.form.get("description", p.description).strip()
    p.tech        = request.form.get("tech", p.tech).strip()
    url           = request.form.get("github", p.github_url).strip()
    p.github_url  = url
    p.link        = url
    img = save_upload("image")
    if img:
        p.image = img
    db.session.commit()
    flash("Project updated.", "success")
    return redirect(url_for("admin.dashboard"))


@admin.route("/admin/project/delete/<int:id>")
@login_required
def delete_project(id):
    Project.query.filter_by(id=id).delete()
    db.session.commit()
    flash("Project deleted.", "success")
    return redirect(url_for("admin.dashboard"))


# ── Blog ──────────────────────────────────────────────────────────────────────

@admin.route("/admin/blog/add", methods=["POST"])
@login_required
def add_blog():
    db.session.add(Blog(
        title=request.form["title"].strip(),
        content=request.form.get("content", "").strip(),
    ))
    db.session.commit()
    flash("Blog post published.", "success")
    return redirect(url_for("admin.dashboard"))


@admin.route("/admin/blog/edit/<int:id>", methods=["POST"])
@login_required
def edit_blog(id):
    b = Blog.query.get_or_404(id)
    b.title   = request.form.get("title", b.title).strip()
    b.content = request.form.get("content", b.content).strip()
    db.session.commit()
    flash("Blog post updated.", "success")
    return redirect(url_for("admin.dashboard"))


@admin.route("/admin/blog/delete/<int:id>")
@login_required
def delete_blog(id):
    Blog.query.filter_by(id=id).delete()
    db.session.commit()
    flash("Blog post deleted.", "success")
    return redirect(url_for("admin.dashboard"))


# ── Contacts ──────────────────────────────────────────────────────────────────

@admin.route("/admin/contact/delete/<int:id>")
@login_required
def delete_contact(id):
    Contact.query.filter_by(id=id).delete()
    db.session.commit()
    flash("Contact message deleted.", "success")
    return redirect(url_for("admin.dashboard"))
