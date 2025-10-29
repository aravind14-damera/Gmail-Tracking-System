"""
Configuration file for Gmail Tracking System
Environment variables and application settings
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration class"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Database Configuration
    # Supabase API URL and Key
    SUPABASE_URL = 'https://uhlcxkivslegxzubjijk.supabase.co'  # Replace with your Supabase project URL
    SUPABASE_API_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InVobGN4a2l2c2xlZ3h6dWJqaWprIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NDMyNDUzNjAsImV4cCI6MjA1ODgyMTM2MH0.oxh7xfQhpnJGqmzpdYUn3JkVatagshbFPuHD-d4rde8'  # Replace with your Supabase API key
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Gmail API Configuration
    GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
    GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')
    GOOGLE_REDIRECT_URI = os.getenv('GOOGLE_REDIRECT_URI', 'http://localhost:5000/gmail/callback')
    
    # Gmail API Scopes
    GMAIL_SCOPES = [
        'https://www.googleapis.com/auth/gmail.send',
        'https://www.googleapis.com/auth/gmail.compose'
    ]
    
    # Email Configuration
    MAX_EMAILS_PER_DAY = int(os.getenv('MAX_EMAILS_PER_DAY', '1000'))
    MAX_RECIPIENTS_PER_EMAIL = int(os.getenv('MAX_RECIPIENTS_PER_EMAIL', '100'))
    EMAIL_RATE_LIMIT = int(os.getenv('EMAIL_RATE_LIMIT', '100'))  # emails per second
    
    # Tracking Configuration
    TRACKING_PIXEL_ENABLED = os.getenv('TRACKING_PIXEL_ENABLED', 'True').lower() == 'true'
    LINK_TRACKING_ENABLED = os.getenv('LINK_TRACKING_ENABLED', 'True').lower() == 'true'
    TRACKING_RETENTION_DAYS = int(os.getenv('TRACKING_RETENTION_DAYS', '365'))
    
    # Security Configuration
    SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'False').lower() == 'true'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = int(os.getenv('SESSION_LIFETIME_HOURS', '24')) * 3600
    
    # Rate Limiting
    RATE_LIMIT_ENABLED = os.getenv('RATE_LIMIT_ENABLED', 'True').lower() == 'true'
    RATE_LIMIT_DEFAULT = os.getenv('RATE_LIMIT_DEFAULT', '200 per day')
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'gmail_tracker.log')
    LOG_MAX_SIZE = int(os.getenv('LOG_MAX_SIZE_MB', '10')) * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = int(os.getenv('LOG_BACKUP_COUNT', '5'))
    
    # File Upload Configuration
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_FILE_SIZE_MB', '16')) * 1024 * 1024  # 16MB
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}
    
    # Analytics Configuration
    ANALYTICS_ENABLED = os.getenv('ANALYTICS_ENABLED', 'True').lower() == 'true'
    ANALYTICS_RETENTION_DAYS = int(os.getenv('ANALYTICS_RETENTION_DAYS', '730'))  # 2 years
    
    # Cache Configuration
    CACHE_TYPE = os.getenv('CACHE_TYPE', 'simple')  # simple, redis, memcached
    CACHE_REDIS_URL = os.getenv('CACHE_REDIS_URL', 'redis://localhost:6379/0')
    CACHE_DEFAULT_TIMEOUT = int(os.getenv('CACHE_TIMEOUT_SECONDS', '300'))  # 5 minutes
    
    # External Services
    IP_GEOLOCATION_API = os.getenv('IP_GEOLOCATION_API', 'http://ip-api.com/json/')
    SENTRY_DSN = os.getenv('SENTRY_DSN')  # For error tracking
    
    # Development Configuration
    TESTING = False
    WTF_CSRF_ENABLED = True
    
    @staticmethod
    def init_app(app):
        """Initialize application with configuration"""
        pass

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///gmail_tracking_dev.db'
    LOG_LEVEL = 'DEBUG'
    
    # Development-specific settings
    TESTING = False
    WTF_CSRF_ENABLED = False  # Disable CSRF for development

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///gmail_tracking_test.db'
    WTF_CSRF_ENABLED = False
    LOG_LEVEL = 'DEBUG'
    
    # Use in-memory database for testing
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    
    # Production-specific settings
    LOG_LEVEL = 'WARNING'
    
    @staticmethod
    def init_app(app):
        """Initialize production app with additional security"""
        Config.init_app(app)
        
        # Production security headers
        @app.after_request
        def add_security_headers(response):
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
            return response

class StagingConfig(Config):
    """Staging configuration"""
    DEBUG = True
    LOG_LEVEL = 'INFO'
    
    # Staging-specific settings
    SQLALCHEMY_DATABASE_URI = os.getenv('STAGING_DATABASE_URL', 'sqlite:///gmail_tracking_staging.db')

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'staging': StagingConfig,
    'default': DevelopmentConfig
}

def get_config(config_name=None):
    """Get configuration class by name"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')
    
    return config.get(config_name, config['default'])

# Environment variable validation
def validate_environment():
    """Validate required environment variables"""
    required_vars = [
        'SECRET_KEY',
        'GOOGLE_CLIENT_ID',
        'GOOGLE_CLIENT_SECRET'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("Warning: Missing required environment variables:")
        for var in missing_vars:
            print(f"  - {var}")
        print("\nPlease set these variables in your .env file")
        return False
    
    return True

# Database URL configuration
def get_database_url():
    """Get database URL with fallback"""
    database_url = os.getenv('DATABASE_URL')
    
    if database_url:
        return database_url
    
    # Fallback to SQLite
    db_path = os.getenv('DATABASE_PATH', 'gmail_tracking.db')
    return f'sqlite:///{db_path}'

# Gmail API configuration
def get_gmail_config():
    """Get Gmail API configuration"""
    return {
        'client_id': os.getenv('GOOGLE_CLIENT_ID'),
        'client_secret': os.getenv('GOOGLE_CLIENT_SECRET'),
        'redirect_uri': os.getenv('GOOGLE_REDIRECT_URI', 'http://localhost:5000/gmail/callback'),
        'scopes': Config.GMAIL_SCOPES
    }

# Security configuration
def get_security_config():
    """Get security configuration"""
    return {
        'csrf_enabled': not Config.TESTING,
        'session_secure': Config.SESSION_COOKIE_SECURE,
        'session_httponly': Config.SESSION_COOKIE_HTTPONLY,
        'session_samesite': Config.SESSION_COOKIE_SAMESITE,
        'session_lifetime': Config.PERMANENT_SESSION_LIFETIME
    }

# Logging configuration
def get_logging_config():
    """Get logging configuration"""
    return {
        'level': Config.LOG_LEVEL,
        'file': Config.LOG_FILE,
        'max_size': Config.LOG_MAX_SIZE,
        'backup_count': Config.LOG_BACKUP_COUNT
    }

# Example .env file template
ENV_TEMPLATE = """
# Flask Configuration
SECRET_KEY=your-super-secret-key-here
FLASK_DEBUG=True
FLASK_ENV=development

# Database Configuration
DATABASE_URL=sqlite:///gmail_tracking.db
DATABASE_PATH=gmail_tracking.db

# Gmail API Configuration
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:5000/gmail/callback

# Email Configuration
MAX_EMAILS_PER_DAY=1000
MAX_RECIPIENTS_PER_EMAIL=100
EMAIL_RATE_LIMIT=100

# Tracking Configuration
TRACKING_PIXEL_ENABLED=True
LINK_TRACKING_ENABLED=True
TRACKING_RETENTION_DAYS=365

# Security Configuration
SESSION_COOKIE_SECURE=False
SESSION_LIFETIME_HOURS=24

# Rate Limiting
RATE_LIMIT_ENABLED=True
RATE_LIMIT_DEFAULT=200 per day

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=gmail_tracker.log
LOG_MAX_SIZE_MB=10
LOG_BACKUP_COUNT=5

# File Upload Configuration
MAX_FILE_SIZE_MB=16
UPLOAD_FOLDER=uploads

# Analytics Configuration
ANALYTICS_ENABLED=True
ANALYTICS_RETENTION_DAYS=730

# Cache Configuration
CACHE_TYPE=simple
CACHE_REDIS_URL=redis://localhost:6379/0
CACHE_TIMEOUT_SECONDS=300

# External Services
IP_GEOLOCATION_API=http://ip-api.com/json/
SENTRY_DSN=

# Development Configuration
TESTING=False
WTF_CSRF_ENABLED=True
"""

if __name__ == "__main__":
    # Print configuration information
    print("Gmail Tracking System Configuration")
    print("=" * 40)
    
    # Validate environment
    if validate_environment():
        print("✓ Environment variables validated")
    else:
        print("✗ Environment validation failed")
    
    # Print current configuration
    current_config = get_config()
    print(f"\nCurrent configuration: {current_config.__name__}")
    print(f"Debug mode: {current_config.DEBUG}")
    print(f"Database: {current_config.SQLALCHEMY_DATABASE_URI}")
    print(f"Log level: {current_config.LOG_LEVEL}")
    
    # Print .env template
    print(f"\n.env file template:")
    print(ENV_TEMPLATE)
