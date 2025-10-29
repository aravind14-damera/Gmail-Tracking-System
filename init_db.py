#!/usr/bin/env python3
"""
Database initialization script for Gmail Tracking System
Creates the necessary tables in PostgreSQL
"""

import psycopg2
from config import get_config
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_tables():
    """Create the necessary database tables"""
    
    # Get configuration
    config = get_config()
    database_url = config.SQLALCHEMY_DATABASE_URI
    
    print(f"Connecting to database: {database_url}")
    
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()
        
        print("Connected to PostgreSQL successfully!")
        
        # Create user table
        create_user_table = """
        CREATE TABLE IF NOT EXISTS public.user (
            id SERIAL NOT NULL,
            email CHARACTER VARYING(120) NOT NULL,
            name CHARACTER VARYING(100) NOT NULL,
            password_hash CHARACTER VARYING(255) NOT NULL,
            gmail_token TEXT NULL,
            gmail_refresh_token TEXT NULL,
            gmail_token_expiry TIMESTAMP WITHOUT TIME ZONE NULL,
            created_at TIMESTAMP WITHOUT TIME ZONE NULL DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT user_pkey PRIMARY KEY (id),
            CONSTRAINT user_email_key UNIQUE (email)
        ) TABLESPACE pg_default;
        """
        
        cursor.execute(create_user_table)
        print("✓ User table created successfully")
        
        # Create email table
        create_email_table = """
        CREATE TABLE IF NOT EXISTS public.email (
            id SERIAL NOT NULL,
            user_id INTEGER NOT NULL,
            to_emails TEXT NOT NULL,
            subject CHARACTER VARYING(200) NOT NULL,
            body TEXT NOT NULL,
            sent_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
            gmail_message_id CHARACTER VARYING(100),
            CONSTRAINT email_pkey PRIMARY KEY (id),
            CONSTRAINT email_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.user(id) ON DELETE CASCADE
        ) TABLESPACE pg_default;
        """
        
        cursor.execute(create_email_table)
        print("✓ Email table created successfully")
        
        # Create email_open table
        create_email_open_table = """
        CREATE TABLE IF NOT EXISTS public.email_open (
            id SERIAL NOT NULL,
            email_id INTEGER NOT NULL,
            ip_address CHARACTER VARYING(45),
            user_agent TEXT,
            opened_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
            location CHARACTER VARYING(100),
            CONSTRAINT email_open_pkey PRIMARY KEY (id),
            CONSTRAINT email_open_email_id_fkey FOREIGN KEY (email_id) REFERENCES public.email(id) ON DELETE CASCADE
        ) TABLESPACE pg_default;
        """
        
        cursor.execute(create_email_open_table)
        print("✓ Email_open table created successfully")
        
        # Create link_click table
        create_link_click_table = """
        CREATE TABLE IF NOT EXISTS public.link_click (
            id SERIAL NOT NULL,
            email_id INTEGER NOT NULL,
            original_url TEXT NOT NULL,
            ip_address CHARACTER VARYING(45),
            user_agent TEXT,
            clicked_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
            location CHARACTER VARYING(100),
            CONSTRAINT link_click_pkey PRIMARY KEY (id),
            CONSTRAINT link_click_email_id_fkey FOREIGN KEY (email_id) REFERENCES public.email(id) ON DELETE CASCADE
        ) TABLESPACE pg_default;
        """
        
        cursor.execute(create_link_click_table)
        print("✓ Link_click table created successfully")
        
        # Commit the changes
        conn.commit()
        print("✓ All tables created and committed successfully!")
        
        # Check existing tables
        cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';")
        tables = cursor.fetchall()
        print(f"\nExisting tables: {[table[0] for table in tables]}")
        
        # Check if user table has any data
        cursor.execute("SELECT COUNT(*) FROM public.user;")
        user_count = cursor.fetchone()[0]
        print(f"Current user count: {user_count}")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        return False

if __name__ == "__main__":
    print("Initializing Gmail Tracking System Database...")
    print("=" * 50)
    
    if create_tables():
        print("\n✓ Database initialization completed successfully!")
    else:
        print("\n✗ Database initialization failed!")



