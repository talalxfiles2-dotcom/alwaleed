#!/usr/bin/env python3
"""
Database migration script to add the start_date column to lessons table
"""
import sqlite3
import os

def migrate_database():
    db_path = 'study_tracker.db'
    
    # Check if database exists
    if not os.path.exists(db_path):
        print("Database does not exist. It will be created when the app starts.")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if start_date column exists in lessons table
        cursor.execute("PRAGMA table_info(lessons)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'start_date' not in columns:
            print("Adding start_date column to lessons table...")
            cursor.execute("ALTER TABLE lessons ADD COLUMN start_date DATETIME")
            conn.commit()
            print("Successfully added start_date column")
        else:
            print("start_date column already exists")
            
    except sqlite3.Error as e:
        print(f"Error during migration: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()