#!/usr/bin/env python3
"""
Simple database test script to check connectivity and table creation
"""

import sqlite3
import os

def test_sqlite_connection():
    """Test direct SQLite connection"""
    db_path = 'instance/gmail_tracking.db'
    
    if not os.path.exists(db_path):
        print(f"ERROR: Database file not found at {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"Tables in database: {[table[0] for table in tables]}")
        
        # Check User table structure
        if 'user' in [table[0] for table in tables]:
            cursor.execute("PRAGMA table_info(user);")
            columns = cursor.fetchall()
            print(f"User table columns: {[col[1] for col in columns]}")
            
            # Check if there are any users
            cursor.execute("SELECT COUNT(*) FROM user;")
            user_count = cursor.fetchone()[0]
            print(f"Current user count: {user_count}")
            
            # Show existing users
            if user_count > 0:
                cursor.execute("SELECT id, email, name FROM user LIMIT 5;")
                users = cursor.fetchall()
                print("Existing users:")
                for user in users:
                    print(f"  ID: {user[0]}, Email: {user[1]}, Name: {user[2]}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    print("Testing database connection...")
    test_sqlite_connection()



