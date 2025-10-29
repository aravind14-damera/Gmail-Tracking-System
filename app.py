from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
## Remove unused local SQLAlchemy instance
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
import os
from dotenv import load_dotenv
from gmail_service import GmailService
from tracking import TrackingService
import json
from config import get_config

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Load configuration
config = get_config()
app.config.from_object(config)

# Initialize extensions
from models import db
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Import models after db initialization
from models import User, Email, EmailOpen, LinkClick

# Initialize services
gmail_service = GmailService()
tracking_service = TrackingService()

@app.route('/test-db')
def test_db():
    """Test database connectivity and table existence"""
    try:
        # Test if we can query the User table
        user_count = User.query.count()
        print(f"DEBUG: Database connection successful. User count: {user_count}")
        
        # Test if we can create a session
        db.session.execute('SELECT 1')
        print("DEBUG: Database session working")
        
        return jsonify({
            'status': 'success',
            'message': 'Database connection working',
            'user_count': user_count
        })
    except Exception as e:
        print(f"DEBUG: Database error: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')
        
        print(f"DEBUG: Registration attempt - Email: {email}, Name: {name}")
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return render_template('register.html')
        
        try:
            user = User(
                email=email,
                name=name,
                password_hash=generate_password_hash(password)
            )
            print(f"DEBUG: User object created: {user}")
            
            db.session.add(user)
            print("DEBUG: User added to session")
            
            db.session.commit()
            print("DEBUG: User committed to database successfully")
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            print(f"DEBUG: Error during registration: {str(e)}")
            db.session.rollback()
            flash(f'Registration failed: {str(e)}', 'error')
            return render_template('register.html')
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get email statistics
    total_emails = Email.query.filter_by(user_id=current_user.id).count()
    total_opens = EmailOpen.query.join(Email).filter(Email.user_id == current_user.id).count()
    total_clicks = LinkClick.query.join(Email).filter(Email.user_id == current_user.id).count()
    
    # Get recent emails
    recent_emails = Email.query.filter_by(user_id=current_user.id).order_by(Email.sent_at.desc()).limit(5).all()
    
    # Get email performance data for charts
    email_stats = db.session.query(
        Email.subject,
        Email.sent_at,
        db.func.count(EmailOpen.id).label('opens'),
        db.func.count(LinkClick.id).label('clicks')
    ).outerjoin(EmailOpen).outerjoin(LinkClick).filter(Email.user_id == current_user.id).group_by(Email.id).all()
    
    return render_template('dashboard.html', 
                         total_emails=total_emails,
                         total_opens=total_opens,
                         total_clicks=total_clicks,
                         recent_emails=recent_emails,
                         email_stats=email_stats)

@app.route('/compose', methods=['GET', 'POST'])
@login_required
def compose():
    if request.method == 'POST':
        to_emails = request.form.get('to_emails')
        subject = request.form.get('subject')
        body = request.form.get('body')
        
        # Create email record
        email = Email(
            user_id=current_user.id,
            to_emails=to_emails,
            subject=subject,
            body=body,
            sent_at=datetime.now(timezone.utc)
        )
        db.session.add(email)
        db.session.commit()
        
        # Send email via Gmail API
        try:
            # Add tracking pixel to body
            tracked_body = tracking_service.add_tracking_pixel(body, email.id)
            
            # Send email
            gmail_service.send_email(
                to_emails=to_emails.split(','),
                subject=subject,
                body=tracked_body
            )
            
            flash('Email sent successfully!', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Error sending email: {str(e)}', 'error')
            db.session.delete(email)
            db.session.commit()
    
    return render_template('compose.html')

@app.route('/emails')
@login_required
def emails():
    page = request.args.get('page', 1, type=int)
    emails = Email.query.filter_by(user_id=current_user.id).order_by(Email.sent_at.desc()).paginate(
        page=page, per_page=20, error_out=False)
    
    return render_template('emails.html', emails=emails)

@app.route('/email/<int:email_id>')
@login_required
def email_detail(email_id):
    email = Email.query.filter_by(id=email_id, user_id=current_user.id).first_or_404()
    
    # Get tracking data
    opens = EmailOpen.query.filter_by(email_id=email_id).order_by(EmailOpen.opened_at.desc()).all()
    clicks = LinkClick.query.filter_by(email_id=email_id).order_by(LinkClick.clicked_at.desc()).all()
    
    return render_template('email_detail.html', email=email, opens=opens, clicks=clicks)

@app.route('/tracking/pixel/<int:email_id>')
def tracking_pixel(email_id):
    """Serve tracking pixel and record email open"""
    try:
        # Record email open
        tracking_service.record_email_open(email_id, request.remote_addr, request.headers.get('User-Agent'))
        
        # Return 1x1 transparent pixel
        return tracking_service.generate_tracking_pixel()
    except Exception as e:
        app.logger.error(f"Error recording email open: {e}")
        return tracking_service.generate_tracking_pixel()

@app.route('/tracking/link/<int:email_id>/<path:original_url>')
def tracking_link(email_id, original_url):
    """Track link clicks and redirect to original URL"""
    try:
        # Record link click
        tracking_service.record_link_click(email_id, original_url, request.remote_addr, request.headers.get('User-Agent'))
        
        # Redirect to original URL
        return redirect(original_url)
    except Exception as e:
        app.logger.error(f"Error recording link click: {e}")
        return redirect(original_url)

@app.route('/api/stats')
@login_required
def api_stats():
    """API endpoint for dashboard statistics"""
    # Get last 30 days of data
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    
    daily_stats = db.session.query(
        db.func.date(Email.sent_at).label('date'),
        db.func.count(Email.id).label('sent'),
        db.func.count(EmailOpen.id).label('opens'),
        db.func.count(LinkClick.id).label('clicks')
    ).outerjoin(EmailOpen).outerjoin(LinkClick).filter(
        Email.user_id == current_user.id,
        Email.sent_at >= thirty_days_ago
    ).group_by(db.func.date(Email.sent_at)).all()
    
    return jsonify([{
        'date': stat.date.strftime('%Y-%m-%d'),
        'sent': stat.sent,
        'opens': stat.opens,
        'clicks': stat.clicks
    } for stat in daily_stats])

@app.route('/gmail/auth')
@login_required
def gmail_auth():
    """Initiate Gmail OAuth2 flow"""
    return redirect(gmail_service.get_auth_url())

@app.route('/gmail/callback')
@login_required
def gmail_callback():
    """Handle Gmail OAuth2 callback"""
    try:
        gmail_service.handle_callback(request.args.get('code'))
        flash('Gmail connected successfully!', 'success')
    except Exception as e:
        flash(f'Error connecting Gmail: {str(e)}', 'error')
    
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

