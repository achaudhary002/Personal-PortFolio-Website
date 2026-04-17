import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager
from werkzeug.security import generate_password_hash
from config import Config
from models import db, Admin, Project, Blog, Contact, SiteSettings
from admin import admin as admin_bp
from github_sync import sync_github

# Calculate the base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__,
            template_folder=os.path.join(BASE_DIR, "templates"),
            instance_relative_config=True  # Allows relative paths to instance folder
)
app.config.from_object(Config)

# 1. Force the database to be created inside the 'instance' folder
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///portfolio.db"

# 2. Ensure the 'instance' folder exists before initializing the DB
if not os.path.exists(app.instance_path):
    os.makedirs(app.instance_path)

# ── Extensions ────────────────────────────────────────────────────────────────
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "admin.login"
login_manager.login_message = "Please log in to access the admin area."
login_manager.login_message_category = "error"

app.register_blueprint(admin_bp)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Admin, int(user_id))

# ── DB Initialisation ─────────────────────────────────────────────────────────
with app.app_context():
    db.create_all()

    # Seed default admin (only on first run)
    if not Admin.query.filter_by(username="admin").first():
        db.session.add(Admin(
            username="admin",
            password=generate_password_hash("admin123")
        ))
        db.session.commit()
        print("[init] Default admin created (user: admin pass: admin123)")

    # Seed default site settings row
    SiteSettings.get()

    # Sync GitHub repos on startup
    sync_github(app, app.config["GITHUB_USERNAME"])

# ── Public Routes ─────────────────────────────────────────────────────────────

@app.route("/")
def home():
    settings = SiteSettings.get()
    featured = Project.query.order_by(Project.id.desc()).limit(6).all()
    return render_template("index.html", settings=settings, projects=featured)

@app.route("/projects")
def projects():
    all_projects = Project.query.order_by(Project.id.desc()).all()
    return render_template("projects.html", projects=all_projects)

@app.route("/blog")
def blog():
    all_posts = Blog.query.order_by(Blog.date.desc()).all()
    return render_template("blog.html", blogs=all_posts)

@app.route("/blog/<int:id>")
def blog_post(id):
    post = Blog.query.get_or_404(id)
    return render_template("blog_post.html", post=post)

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name    = request.form.get("name", "").strip()
        email   = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if name and email and message:
            db.session.add(Contact(name=name, email=email, message=message))
            db.session.commit()
            flash("Message sent! I'll get back to you within 24 hours.", "success")
        else:
            flash("Please fill in all fields.", "error")

        return redirect(url_for("contact"))

    return render_template("contact.html")

# ── Entry Point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True)
