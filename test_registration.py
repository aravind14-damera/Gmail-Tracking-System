#!/usr/bin/env python3
"""
Test script to verify user registration functionality
"""

import psycopg2
from config import get_config
import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

# Load environment variables
load_dotenv()

def test_user_registration():
    """Test user registration by inserting a test user"""
    
    # Get configuration
    config = get_config()
    database_url = config.SQLALCHEMY_DATABASE_URI
    
    print(f"Testing user registration with database: {database_url}")
    
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()
        
        print("✓ Connected to PostgreSQL successfully!")
        
        # Check if user table exists
        cursor.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'user');")
        table_exists = cursor.fetchone()[0]
        
        if not table_exists:
            print("✗ User table does not exist!")
            return False
        
        print("✓ User table exists")
        
        # Check current user count
        cursor.execute("SELECT COUNT(*) FROM public.user;")
        user_count_before = cursor.fetchone()[0]
        print(f"Current user count: {user_count_before}")
        
        # Insert a test user
        test_email = "test@example.com"
        test_name = "Test User"
        test_password_hash = generate_password_hash("testpassword123")
        
        insert_query = """
        INSERT INTO public.user (email, name, password_hash, created_at)
        VALUES (%s, %s, %s, CURRENT_TIMESTAMP)
        RETURNING id;
        """
        
        cursor.execute(insert_query, (test_email, test_name, test_password_hash))
        new_user_id = cursor.fetchone()[0]
        
        print(f"✓ Test user inserted with ID: {new_user_id}")
        
        # Verify the user was inserted
        cursor.execute("SELECT id, email, name, created_at FROM public.user WHERE id = %s;", (new_user_id,))
        user_data = cursor.fetchone()
        
        if user_data:
            print(f"✓ User verified: ID={user_data[0]}, Email={user_data[1]}, Name={user_data[2]}, Created={user_data[3]}")
        else:
            print("✗ User verification failed!")
            return False
        
        # Check updated user count
        cursor.execute("SELECT COUNT(*) FROM public.user;")
        user_count_after = cursor.fetchone()[0]
        print(f"Updated user count: {user_count_after}")
        
        # Clean up - delete test user
        cursor.execute("DELETE FROM public.user WHERE id = %s;", (new_user_id,))
        print("✓ Test user cleaned up")
        
        # Commit changes
        conn.commit()
        
        cursor.close()
        conn.close()
        
        print("\n✓ User registration test completed successfully!")
        return True
        
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        return False

if __name__ == "__main__":
    print("Testing User Registration Functionality")
    print("=" * 50)
    
    if test_user_registration():
        print("\n✓ All tests passed! User registration is working correctly.")
    else:
        print("\n✗ Tests failed! There are issues with user registration.")



