"""
db_utils.py
Utility functions for interacting with Supabase tables: user, email, email_open, link_click.
"""

from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_KEY

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# USER TABLE FUNCTIONS

def register_user(email, name, password_hash):
    return supabase.table('user').insert({
        'email': email,
        'name': name,
        'password_hash': password_hash
    }).execute()


def get_user_by_email(email):
    return supabase.table('user').select('*').eq('email', email).single().execute()


def save_gmail_token(user_id, token, refresh_token, expiry):
    return supabase.table('user').update({
        'gmail_token': token,
        'gmail_refresh_token': refresh_token,
        'gmail_token_expiry': expiry
    }).eq('id', user_id).execute()


def get_gmail_token(user_id):
    return supabase.table('user').select('gmail_token, gmail_refresh_token, gmail_token_expiry').eq('id', user_id).single().execute()

# EMAIL TABLE FUNCTIONS

def save_email(user_id, to_emails, subject, body, gmail_message_id=None):
    return supabase.table('email').insert({
        'user_id': user_id,
        'to_emails': to_emails,
        'subject': subject,
        'body': body,
        'gmail_message_id': gmail_message_id
    }).execute()


def get_user_emails(user_id):
    return supabase.table('email').select('*').eq('user_id', user_id).order('sent_at', desc=True).execute()


def get_email_by_id(email_id):
    return supabase.table('email').select('*').eq('id', email_id).single().execute()

# EMAIL_OPEN TABLE FUNCTIONS

def log_email_open(email_id, ip_address=None, user_agent=None, location=None):
    return supabase.table('email_open').insert({
        'email_id': email_id,
        'ip_address': ip_address,
        'user_agent': user_agent,
        'location': location
    }).execute()


def get_email_opens(email_id):
    return supabase.table('email_open').select('*').eq('email_id', email_id).order('opened_at', desc=True).execute()

# LINK_CLICK TABLE FUNCTIONS

def log_link_click(email_id, original_url, ip_address=None, user_agent=None, location=None):
    return supabase.table('link_click').insert({
        'email_id': email_id,
        'original_url': original_url,
        'ip_address': ip_address,
        'user_agent': user_agent,
        'location': location
    }).execute()


def get_link_clicks(email_id):
    return supabase.table('link_click').select('*').eq('email_id', email_id).order('clicked_at', desc=True).execute()
