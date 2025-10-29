"""
Email Sender Module for Gmail Tracking System
Handles Gmail API integration and email sending functionality
"""

import os
import base64
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta, timezone
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailSender:
    """Handles email sending via Gmail API"""
    
    def __init__(self, credentials_file='credentials.json'):
        self.SCOPES = [
            'https://www.googleapis.com/auth/gmail.send',
            'https://www.googleapis.com/auth/gmail.compose'
        ]
        self.credentials_file = credentials_file
        self.service = None
        self.credentials = None
        
    def authenticate(self, user_credentials=None):
        """Authenticate with Gmail API"""
        try:
            if user_credentials:
                # Use provided user credentials
                self.credentials = Credentials(
                    token=user_credentials.get('token'),
                    refresh_token=user_credentials.get('refresh_token'),
                    token_uri="https://oauth2.googleapis.com/token",
                    client_id=os.getenv('GOOGLE_CLIENT_ID'),
                    client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
                    scopes=self.SCOPES
                )
            else:
                # Use service account or default credentials
                if os.path.exists(self.credentials_file):
                    flow = InstalledAppFlow.from_client_secrets(
                        self.credentials_file, self.SCOPES)
                    self.credentials = flow.run_local_server(port=0)
                else:
                    raise FileNotFoundError(f"Credentials file not found: {self.credentials_file}")
            
            # Build the Gmail service
            self.service = build('gmail', 'v1', credentials=self.credentials)
            logger.info("Gmail API authentication successful")
            return True
            
        except Exception as e:
            logger.error(f"Gmail API authentication failed: {e}")
            return False
    
    def send_email(self, to_emails, subject, body, from_email=None, 
                   reply_to=None, attachments=None, tracking_enabled=True):
        """
        Send an email via Gmail API
        
        Args:
            to_emails (list): List of recipient email addresses
            subject (str): Email subject
            body (str): Email body (HTML)
            from_email (str): Sender email (optional, uses authenticated user)
            reply_to (str): Reply-to email address
            attachments (list): List of file paths to attach
            tracking_enabled (bool): Whether to enable tracking
            
        Returns:
            dict: Response containing message ID and status
        """
        try:
            if not self.service:
                if not self.authenticate():
                    raise Exception("Gmail API not authenticated")
            
            # Create message
            message = self._create_message(
                to_emails, subject, body, from_email, 
                reply_to, attachments, tracking_enabled
            )
            
            # Send message
            sent_message = self.service.users().messages().send(
                userId='me', body={'raw': message}
            ).execute()
            
            logger.info(f"Email sent successfully. Message ID: {sent_message['id']}")
            
            return {
                'success': True,
                'message_id': sent_message['id'],
                'thread_id': sent_message.get('threadId'),
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
            
        except HttpError as error:
            logger.error(f"Gmail API error: {error}")
            return {
                'success': False,
                'error': f"Gmail API error: {error}",
                'error_code': error.resp.status
            }
        except Exception as e:
            logger.error(f"Email sending failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _create_message(self, to_emails, subject, body, from_email, 
                       reply_to, attachments, tracking_enabled):
        """Create a Gmail message with proper MIME structure"""
        
        # Create multipart message
        message = MIMEMultipart('alternative')
        message['to'] = ', '.join(to_emails)
        message['subject'] = subject
        
        if reply_to:
            message['reply-to'] = reply_to
        
        # Add HTML body
        html_part = MIMEText(body, 'html')
        message.attach(html_part)
        
        # Add attachments if any
        if attachments:
            for attachment_path in attachments:
                if os.path.exists(attachment_path):
                    with open(attachment_path, 'rb') as f:
                        attachment = MIMEImage(f.read())
                        attachment.add_header(
                            'Content-Disposition', 
                            'attachment', 
                            filename=os.path.basename(attachment_path)
                        )
                        message.attach(attachment)
        
        # Encode message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        return raw_message
    
    def send_bulk_emails(self, email_list, batch_size=100, delay_seconds=1):
        """
        Send emails in bulk with rate limiting
        
        Args:
            email_list (list): List of email data dictionaries
            batch_size (int): Number of emails to send in each batch
            delay_seconds (int): Delay between batches in seconds
            
        Returns:
            dict: Summary of bulk sending results
        """
        if not self.service:
            if not self.authenticate():
                raise Exception("Gmail API not authenticated")
        
        total_emails = len(email_list)
        successful_sends = 0
        failed_sends = 0
        results = []
        
        logger.info(f"Starting bulk email send: {total_emails} emails")
        
        # Process emails in batches
        for i in range(0, total_emails, batch_size):
            batch = email_list[i:i + batch_size]
            batch_results = []
            
            for email_data in batch:
                try:
                    result = self.send_email(
                        to_emails=email_data['to_emails'],
                        subject=email_data['subject'],
                        body=email_data['body'],
                        from_email=email_data.get('from_email'),
                        reply_to=email_data.get('reply_to'),
                        attachments=email_data.get('attachments'),
                        tracking_enabled=email_data.get('tracking_enabled', True)
                    )
                    
                    if result['success']:
                        successful_sends += 1
                    else:
                        failed_sends += 1
                    
                    batch_results.append(result)
                    
                except Exception as e:
                    logger.error(f"Failed to send email: {e}")
                    failed_sends += 1
                    batch_results.append({
                        'success': False,
                        'error': str(e)
                    })
            
            results.extend(batch_results)
            
            # Log batch progress
            logger.info(f"Batch {i//batch_size + 1} completed: "
                       f"{len(batch)} emails processed")
            
            # Add delay between batches to respect rate limits
            if i + batch_size < total_emails:
                import time
                time.sleep(delay_seconds)
        
        logger.info(f"Bulk email send completed: "
                   f"{successful_sends} successful, {failed_sends} failed")
        
        return {
            'total_emails': total_emails,
            'successful_sends': successful_sends,
            'failed_sends': failed_sends,
            'success_rate': (successful_sends / total_emails) * 100 if total_emails > 0 else 0,
            'results': results
        }
    
    def get_send_quota(self):
        """Get Gmail sending quota information"""
        try:
            if not self.service:
                if not self.authenticate():
                    raise Exception("Gmail API not authenticated")
            
            # Gmail doesn't provide quota info via API, but we can check rate limits
            # This is a placeholder for future implementation
            return {
                'daily_limit': 1000,  # Gmail's typical daily limit
                'rate_limit': '100 emails per second',
                'note': 'Quota information not available via Gmail API'
            }
            
        except Exception as e:
            logger.error(f"Failed to get send quota: {e}")
            return None
    
    def test_connection(self):
        """Test Gmail API connection"""
        try:
            if not self.service:
                if not self.authenticate():
                    return False, "Authentication failed"
            
            # Try to get user profile
            profile = self.service.users().getProfile(userId='me').execute()
            
            return True, f"Connected as {profile['emailAddress']}"
            
        except Exception as e:
            return False, str(e)
    
    def revoke_access(self):
        """Revoke Gmail API access"""
        try:
            if self.credentials:
                self.credentials.revoke(Request())
                self.credentials = None
                self.service = None
                logger.info("Gmail API access revoked")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Failed to revoke access: {e}")
            return False

# Utility functions
def validate_email(email):
    """Validate email address format"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_email_list(emails):
    """Validate a list of email addresses"""
    if isinstance(emails, str):
        emails = [email.strip() for email in emails.split(',')]
    
    valid_emails = []
    invalid_emails = []
    
    for email in emails:
        if validate_email(email):
            valid_emails.append(email)
        else:
            invalid_emails.append(email)
    
    return {
        'valid': valid_emails,
        'invalid': invalid_emails,
        'all_valid': len(invalid_emails) == 0
    }

def format_email_body(html_content, tracking_pixel_url=None, link_tracking_urls=None):
    """
    Format email body with tracking elements
    
    Args:
        html_content (str): Original HTML content
        tracking_pixel_url (str): URL for tracking pixel
        link_tracking_urls (dict): Mapping of original URLs to tracking URLs
        
    Returns:
        str: Formatted HTML with tracking elements
    """
    import re
    
    # Add tracking pixel if provided
    if tracking_pixel_url:
        tracking_pixel = f'<img src="{tracking_pixel_url}" width="1" height="1" style="display:none;" alt="" />'
        
        if '</body>' in html_content:
            html_content = html_content.replace('</body>', f'{tracking_pixel}</body>')
        else:
            html_content += tracking_pixel
    
    # Add link tracking if provided
    if link_tracking_urls:
        for original_url, tracking_url in link_tracking_urls.items():
            # Simple string replacement - in production, use proper HTML parsing
            html_content = html_content.replace(
                f'href="{original_url}"', 
                f'href="{tracking_url}"'
            )
    
    return html_content

# Example usage
if __name__ == "__main__":
    # Initialize email sender
    sender = EmailSender()
    
    # Test authentication
    if sender.authenticate():
        print("Gmail API authenticated successfully")
        
        # Test connection
        success, message = sender.test_connection()
        print(f"Connection test: {message}")
        
        # Get quota info
        quota = sender.get_send_quota()
        print(f"Quota info: {quota}")
        
    else:
        print("Failed to authenticate with Gmail API")
