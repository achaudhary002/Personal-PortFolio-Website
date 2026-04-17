from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


class Admin(UserMixin, db.Model):
    __tablename__ = "admins"
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class SiteSettings(db.Model):
    """Single-row table for editable homepage content."""
    __tablename__ = "site_settings"
    id            = db.Column(db.Integer, primary_key=True)
    hero_title    = db.Column(db.String(200), default="Hi, I'm a Developer.")
    hero_subtitle = db.Column(db.Text,        default="I build fast, beautiful, and scalable web applications.")
    hero_image    = db.Column(db.String(250), default="default.png")

    @staticmethod
    def get():
        """Return the single settings row, creating it if absent."""
        row = SiteSettings.query.first()
        if not row:
            row = SiteSettings()
            db.session.add(row)
            db.session.commit()
        return row


class Project(db.Model):
    __tablename__ = "projects"
    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text,        default="")
    tech        = db.Column(db.String(120), default="Unknown")
    github_url  = db.Column(db.String(250), default="")
    image       = db.Column(db.String(250), default="default.png")
    link        = db.Column(db.String(250), default="")   # alias to github_url for template compat

    def to_dict(self):
        return {
            "id":          self.id,
            "title":       self.title,
            "description": self.description,
            "tech":        self.tech,
            "github_url":  self.github_url,
            "image":       self.image,
            "link":        self.github_url,
        }


class Blog(db.Model):
    __tablename__ = "blogs"
    id      = db.Column(db.Integer, primary_key=True)
    title   = db.Column(db.String(150), nullable=False)
    content = db.Column(db.Text,        default="")
    date    = db.Column(db.DateTime,    default=datetime.utcnow)


class Contact(db.Model):
    __tablename__ = "contacts"
    id      = db.Column(db.Integer, primary_key=True)
    name    = db.Column(db.String(120))
    email   = db.Column(db.String(120))
    message = db.Column(db.Text)
    date    = db.Column(db.DateTime, default=datetime.utcnow)
