from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, timezone

# Create db instance that will be initialized later
db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    gmail_token = db.Column(db.Text)
    gmail_refresh_token = db.Column(db.Text)
    gmail_token_expiry = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relationships
    emails = db.relationship('Email', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.email}>'

class Email(db.Model):
    __tablename__ = 'email'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    to_emails = db.Column(db.Text, nullable=False)  # Comma-separated emails
    subject = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    sent_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    gmail_message_id = db.Column(db.String(100))  # Gmail's message ID
    
    # Relationships
    opens = db.relationship('EmailOpen', backref='email', lazy=True, cascade='all, delete-orphan')
    clicks = db.relationship('LinkClick', backref='email', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Email {self.subject}>'
    
    @property
    def open_count(self):
        return len(self.opens)
    
    @property
    def click_count(self):
        return len(self.clicks)
    
    @property
    def open_rate(self):
        if not self.to_emails:
            return 0
        recipient_count = len(self.to_emails.split(','))
        return (self.open_count / recipient_count) * 100 if recipient_count > 0 else 0
    
    @property
    def click_rate(self):
        if not self.to_emails:
            return 0
        recipient_count = len(self.to_emails.split(','))
        return (self.click_count / recipient_count) * 100 if recipient_count > 0 else 0

class EmailOpen(db.Model):
    __tablename__ = 'email_open'
    
    id = db.Column(db.Integer, primary_key=True)
    email_id = db.Column(db.Integer, db.ForeignKey('email.id'), nullable=False)
    ip_address = db.Column(db.String(45))  # IPv6 compatible
    user_agent = db.Column(db.Text)
    opened_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    location = db.Column(db.String(100))  # Could be populated with geolocation data
    
    def __repr__(self):
        return f'<EmailOpen {self.email_id} at {self.opened_at}>'

class LinkClick(db.Model):
    __tablename__ = 'link_click'
    
    id = db.Column(db.Integer, primary_key=True)
    email_id = db.Column(db.Integer, db.ForeignKey('email.id'), nullable=False)
    original_url = db.Column(db.Text, nullable=False)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    clicked_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    location = db.Column(db.String(100))
    
    def __repr__(self):
        return f'<LinkClick {self.email_id} -> {self.original_url}>'

