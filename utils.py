"""
Utility functions for Gmail Tracking System
Common helper functions used throughout the application
"""

import os
import re
import json
import hashlib
import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Union
import requests
from urllib.parse import urlparse, urljoin

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailUtils:
    """Utility functions for email operations"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email address format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_email_list(emails: Union[str, List[str]]) -> Dict:
        """Validate a list of email addresses"""
        if isinstance(emails, str):
            emails = [email.strip() for email in emails.split(',')]
        
        valid_emails = []
        invalid_emails = []
        
        for email in emails:
            if EmailUtils.validate_email(email):
                valid_emails.append(email)
            else:
                invalid_emails.append(email)
        
        return {
            'valid': valid_emails,
            'invalid': invalid_emails,
            'all_valid': len(invalid_emails) == 0,
            'total': len(emails)
        }
    
    @staticmethod
    def extract_domain(email: str) -> str:
        """Extract domain from email address"""
        if '@' in email:
            return email.split('@')[1].lower()
        return ''
    
    @staticmethod
    def is_disposable_email(email: str) -> bool:
        """Check if email is from a disposable email service"""
        disposable_domains = {
            'tempmail.org', 'guerrillamail.com', '10minutemail.com',
            'mailinator.com', 'yopmail.com', 'trashmail.com'
        }
        
        domain = EmailUtils.extract_domain(email)
        return domain in disposable_domains

class TrackingUtils:
    """Utility functions for tracking operations"""
    
    @staticmethod
    def generate_tracking_id(email_id: int, recipient: str) -> str:
        """Generate unique tracking ID for email recipient"""
        data = f"{email_id}_{recipient}_{datetime.now(timezone.utc).isoformat()}"
        return hashlib.md5(data.encode()).hexdigest()[:16]
    
    @staticmethod
    def extract_user_agent_info(user_agent: str) -> Dict:
        """Extract device and browser information from user agent"""
        if not user_agent:
            return {'device': 'Unknown', 'browser': 'Unknown', 'os': 'Unknown'}
        
        # Simple user agent parsing (in production, use a proper library)
        user_agent = user_agent.lower()
        
        # Detect device type
        device = 'Desktop'
        if 'mobile' in user_agent or 'android' in user_agent or 'iphone' in user_agent:
            device = 'Mobile'
        elif 'tablet' in user_agent or 'ipad' in user_agent:
            device = 'Tablet'
        
        # Detect browser
        browser = 'Unknown'
        if 'chrome' in user_agent:
            browser = 'Chrome'
        elif 'firefox' in user_agent:
            browser = 'Firefox'
        elif 'safari' in user_agent:
            browser = 'Safari'
        elif 'edge' in user_agent:
            browser = 'Edge'
        elif 'opera' in user_agent:
            browser = 'Opera'
        
        # Detect OS
        os_name = 'Unknown'
        if 'windows' in user_agent:
            os_name = 'Windows'
        elif 'mac' in user_agent or 'os x' in user_agent:
            os_name = 'macOS'
        elif 'linux' in user_agent:
            os_name = 'Linux'
        elif 'android' in user_agent:
            os_name = 'Android'
        elif 'ios' in user_agent:
            os_name = 'iOS'
        
        return {
            'device': device,
            'browser': browser,
            'os': os_name,
            'raw': user_agent
        }
    
    @staticmethod
    def is_bot_request(user_agent: str) -> bool:
        """Check if request is from a bot/crawler"""
        if not user_agent:
            return False
        
        bot_patterns = [
            'bot', 'crawler', 'spider', 'scraper', 'crawling',
            'googlebot', 'bingbot', 'slurp', 'duckduckbot'
        ]
        
        user_agent_lower = user_agent.lower()
        return any(pattern in user_agent_lower for pattern in bot_patterns)
    
    @staticmethod
    def sanitize_url(url: str) -> str:
        """Sanitize and validate URL"""
        if not url:
            return ''
        
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        try:
            parsed = urlparse(url)
            if parsed.scheme and parsed.netloc:
                return url
        except Exception:
            pass
        
        return ''

class AnalyticsUtils:
    """Utility functions for analytics and reporting"""
    
    @staticmethod
    def calculate_open_rate(opens: int, total_sent: int) -> float:
        """Calculate email open rate percentage"""
        if total_sent == 0:
            return 0.0
        return round((opens / total_sent) * 100, 2)
    
    @staticmethod
    def calculate_click_rate(clicks: int, total_sent: int) -> float:
        """Calculate email click rate percentage"""
        if total_sent == 0:
            return 0.0
        return round((clicks / total_sent) * 100, 2)
    
    @staticmethod
    def calculate_click_to_open_rate(clicks: int, opens: int) -> float:
        """Calculate click-to-open rate percentage"""
        if opens == 0:
            return 0.0
        return round((clicks / opens) * 100, 2)
    
    @staticmethod
    def format_percentage(value: float, decimal_places: int = 1) -> str:
        """Format percentage with specified decimal places"""
        return f"{value:.{decimal_places}f}%"
    
    @staticmethod
    def format_number(value: int) -> str:
        """Format number with commas for thousands"""
        return f"{value:,}"
    
    @staticmethod
    def get_time_period_label(period: str) -> str:
        """Get human-readable label for time period"""
        period_labels = {
            '1d': 'Last 24 Hours',
            '7d': 'Last 7 Days',
            '30d': 'Last 30 Days',
            '90d': 'Last 90 Days',
            '1y': 'Last Year',
            'all': 'All Time'
        }
        return period_labels.get(period, period)

class SecurityUtils:
    """Utility functions for security operations"""
    
    @staticmethod
    def sanitize_input(input_string: str) -> str:
        """Sanitize user input to prevent XSS"""
        if not input_string:
            return ''
        
        # Remove potentially dangerous HTML tags
        dangerous_tags = ['script', 'iframe', 'object', 'embed', 'form']
        for tag in dangerous_tags:
            pattern = rf'<{tag}[^>]*>.*?</{tag}>'
            input_string = re.sub(pattern, '', input_string, flags=re.IGNORECASE | re.DOTALL)
        
        # Remove other potentially dangerous attributes
        input_string = re.sub(r'on\w+\s*=', '', input_string, flags=re.IGNORECASE)
        input_string = re.sub(r'javascript:', '', input_string, flags=re.IGNORECASE)
        
        return input_string
    
    @staticmethod
    def generate_csrf_token() -> str:
        """Generate CSRF token"""
        return hashlib.sha256(os.urandom(32)).hexdigest()
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using SHA-256 (use bcrypt in production)"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return SecurityUtils.hash_password(password) == hashed

class FileUtils:
    """Utility functions for file operations"""
    
    @staticmethod
    def ensure_directory(directory: str) -> bool:
        """Ensure directory exists, create if it doesn't"""
        try:
            os.makedirs(directory, exist_ok=True)
            return True
        except Exception as e:
            logger.error(f"Failed to create directory {directory}: {e}")
            return False
    
    @staticmethod
    def get_file_extension(filename: str) -> str:
        """Get file extension from filename"""
        return os.path.splitext(filename)[1].lower()
    
    @staticmethod
    def is_allowed_file(filename: str, allowed_extensions: List[str]) -> bool:
        """Check if file extension is allowed"""
        return FileUtils.get_file_extension(filename) in allowed_extensions
    
    @staticmethod
    def get_file_size_mb(filepath: str) -> float:
        """Get file size in megabytes"""
        try:
            size_bytes = os.path.getsize(filepath)
            return round(size_bytes / (1024 * 1024), 2)
        except (OSError, IOError):
            return 0.0

class NetworkUtils:
    """Utility functions for network operations"""
    
    @staticmethod
    def get_client_ip(request) -> str:
        """Get client IP address from request"""
        # Check for forwarded headers first
        forwarded_for = request.headers.get('X-Forwarded-For')
        if forwarded_for:
            return forwarded_for.split(',')[0].strip()
        
        # Check for real IP header
        real_ip = request.headers.get('X-Real-IP')
        if real_ip:
            return real_ip
        
        # Use remote address as fallback
        return request.remote_addr or 'Unknown'
    
    @staticmethod
    def get_geolocation(ip_address: str) -> Dict:
        """Get geolocation information for IP address"""
        try:
            # Use free IP geolocation service (rate limited)
            response = requests.get(f'http://ip-api.com/json/{ip_address}', timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    return {
                        'country': data.get('country'),
                        'region': data.get('regionName'),
                        'city': data.get('city'),
                        'lat': data.get('lat'),
                        'lon': data.get('lon'),
                        'isp': data.get('isp')
                    }
        except Exception as e:
            logger.error(f"Failed to get geolocation for {ip_address}: {e}")
        
        return {}
    
    @staticmethod
    def is_private_ip(ip_address: str) -> bool:
        """Check if IP address is private/internal"""
        private_ranges = [
            '10.0.0.0/8',
            '172.16.0.0/12',
            '192.168.0.0/16',
            '127.0.0.0/8',
            '::1/128'
        ]
        
        try:
            import ipaddress
            ip = ipaddress.ip_address(ip_address)
            return ip.is_private
        except (ValueError, TypeError):
            # Fallback for simple IP checking
            if ip_address.startswith(('10.', '172.', '192.168.', '127.')):
                return True
            return False

class DateTimeUtils:
    """Utility functions for date and time operations"""
    
    @staticmethod
    def format_datetime(dt: datetime, format_str: str = '%Y-%m-%d %H:%M:%S') -> str:
        """Format datetime object to string"""
        return dt.strftime(format_str)
    
    @staticmethod
    def parse_datetime(date_string: str, format_str: str = '%Y-%m-%d %H:%M:%S') -> Optional[datetime]:
        """Parse datetime string to datetime object"""
        try:
            return datetime.strptime(date_string, format_str)
        except ValueError:
            return None
    
    @staticmethod
    def get_time_ago(dt: datetime) -> str:
        """Get human-readable time ago string"""
        now = datetime.now(timezone.utc)
        diff = now - dt
        
        if diff.days > 0:
            return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours != 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        else:
            return "Just now"
    
    @staticmethod
    def is_recent(dt: datetime, hours: int = 24) -> bool:
        """Check if datetime is within specified hours"""
        now = datetime.now(timezone.utc)
        return (now - dt).total_seconds() < (hours * 3600)

# Export all utility classes
__all__ = [
    'EmailUtils',
    'TrackingUtils', 
    'AnalyticsUtils',
    'SecurityUtils',
    'FileUtils',
    'NetworkUtils',
    'DateTimeUtils'
]

# Example usage
if __name__ == "__main__":
    # Test email validation
    test_emails = ["test@example.com", "invalid-email", "user@domain.org"]
    for email in test_emails:
        is_valid = EmailUtils.validate_email(email)
        print(f"{email}: {'Valid' if is_valid else 'Invalid'}")
    
    # Test tracking utilities
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    device_info = TrackingUtils.extract_user_agent_info(user_agent)
    print(f"Device info: {device_info}")
    
    # Test analytics utilities
    open_rate = AnalyticsUtils.calculate_open_rate(45, 100)
    print(f"Open rate: {open_rate}%")
    
    # Test security utilities
    sanitized = SecurityUtils.sanitize_input("<script>alert('xss')</script>Hello")
    print(f"Sanitized: {sanitized}")
