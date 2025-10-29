import os
import base64
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta, timezone
from models import db, User
from flask import current_app

class GmailService:
    def __init__(self):
        self.SCOPES = [
            'https://www.googleapis.com/auth/gmail.send',
            'https://www.googleapis.com/auth/gmail.readonly',
            'https://www.googleapis.com/auth/userinfo.email',
            'openid'
        ]
        self.credentials = None
        self.service = None
        
    def get_auth_url(self):
        """Get OAuth2 authorization URL"""
        flow = InstalledAppFlow.from_client_secrets_file(
            'credentials.json', self.SCOPES)
        flow.redirect_uri = 'http://localhost:5000/gmail/callback'
        
        auth_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true'
        )
        
        # Store flow in session for callback
        current_app.config['GMAIL_FLOW'] = flow
        
        return auth_url
    
    def handle_callback(self, authorization_code):
        """Handle OAuth2 callback and store credentials"""
        if 'GMAIL_FLOW' not in current_app.config:
            raise Exception("No authorization flow found")
        flow = current_app.config['GMAIL_FLOW']
        flow.fetch_token(code=authorization_code)
        credentials = flow.credentials
        # Get Gmail account email from credentials
        from googleapiclient.discovery import build
        gmail_service = build('gmail', 'v1', credentials=credentials)
        profile = gmail_service.users().getProfile(userId='me').execute()
        gmail_email = profile.get('emailAddress')
        # Store credentials in user's session/database
        from flask_login import current_user
        current_user.gmail_token = credentials.token
        current_user.gmail_refresh_token = credentials.refresh_token
        current_user.gmail_token_expiry = credentials.expiry
        db.session.commit()
        current_app.config.pop('GMAIL_FLOW', None)
        return credentials, gmail_email
    
    def get_credentials(self, user):
        """Get stored credentials for a user"""
        if not user.gmail_token:
            return None
        
        credentials = Credentials(
            token=user.gmail_token,
            refresh_token=user.gmail_refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=os.getenv('GOOGLE_CLIENT_ID'),
            client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
            scopes=self.SCOPES
        )
        
        # Refresh token if expired
        if credentials.expired and credentials.refresh_token:
            try:
                credentials.refresh(Request())
                # Update stored credentials
                user.gmail_token = credentials.token
                user.gmail_token_expiry = credentials.expiry
                db.session.commit()
            except Exception as e:
                print(f"Error refreshing token: {e}")
                return None
        
        return credentials
    
    def send_email(self, to_emails, subject, body, user=None):
        """Send email via Gmail API"""
        if not user:
            raise Exception("User required for Gmail authentication")
        
        credentials = self.get_credentials(user)
        if not credentials:
            raise Exception("Gmail not authenticated. Please connect your Gmail account.")
        
        try:
            # Build Gmail service
            service = build('gmail', 'v1', credentials=credentials)
            
            # Create message
            message = MIMEMultipart()
            message['to'] = ', '.join(to_emails)
            message['subject'] = subject
            
            # Add HTML body
            html_part = MIMEText(body, 'html')
            message.attach(html_part)
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            # Send message
            sent_message = service.users().messages().send(
                userId='me', body={'raw': raw_message}
            ).execute()
            
            return sent_message['id']
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            raise Exception(f"Gmail API error: {error}")
    
    def test_connection(self, user):
        """Test Gmail connection"""
        try:
            credentials = self.get_credentials(user)
            if not credentials:
                return False, "No credentials found"
            
            service = build('gmail', 'v1', credentials=credentials)
            profile = service.users().getProfile(userId='me').execute()
            return True, f"Connected as {profile['emailAddress']}"
            
        except Exception as e:
            return False, str(e)
    
    def revoke_access(self, user):
        """Revoke Gmail access"""
        try:
            credentials = self.get_credentials(user)
            if credentials:
                credentials.revoke(Request())
            
            # Clear stored credentials
            user.gmail_token = None
            user.gmail_refresh_token = None
            user.gmail_token_expiry = None
            db.session.commit()
            
            return True, "Gmail access revoked successfully"
            
        except Exception as e:
            return False, str(e)

