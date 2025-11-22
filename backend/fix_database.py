#!/usr/bin/env python3
"""
Database fix script to add new TTS columns to api_settings table
Adds missing columns to existing database without losing data
"""

import os
import sqlite3
from app import create_app, db
from app.models import User, APISettings, ChatHistory, TokenUsage

def fix_database():
    app = create_app()
    
    with app.app_context():
        print("[Database Fix] Starting database fix...")
        
        # Get database URL
        db_url = os.getenv('DATABASE_URL', 'sqlite:///chatbot.db')
        
        if 'sqlite' in db_url:
            print("[Database Fix] Using SQLite - adding missing columns...")
            
            # Get the database path
            if db_url.startswith('sqlite:///'):
                db_path = db_url.replace('sqlite:///', '')
            else:
                db_path = 'instance/chatbot.db'
            
            # Connect to SQLite directly to add columns
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            try:
                # Check if enable_tts column exists
                cursor.execute("PRAGMA table_info(api_settings)")
                columns = [col[1] for col in cursor.fetchall()]
                
                print(f"[Database Fix] Current columns: {columns}")
                
                # Add missing columns one by one
                if 'enable_tts' not in columns:
                    print("[Database Fix] Adding enable_tts column...")
                    cursor.execute("ALTER TABLE api_settings ADD COLUMN enable_tts BOOLEAN DEFAULT 0")
                    print("[Database Fix] ✓ enable_tts added")
                
                if 'tts_voice' not in columns:
                    print("[Database Fix] Adding tts_voice column...")
                    cursor.execute("ALTER TABLE api_settings ADD COLUMN tts_voice VARCHAR(50) DEFAULT 'alloy'")
                    print("[Database Fix] ✓ tts_voice added")
                
                if 'voice_choice' not in columns:
                    print("[Database Fix] Adding voice_choice column...")
                    cursor.execute("ALTER TABLE api_settings ADD COLUMN voice_choice VARCHAR(50) DEFAULT 'alloy'")
                    print("[Database Fix] ✓ voice_choice added")
                
                if 'voice_files_path' not in columns:
                    print("[Database Fix] Adding voice_files_path column...")
                    cursor.execute("ALTER TABLE api_settings ADD COLUMN voice_files_path VARCHAR(500)")
                    print("[Database Fix] ✓ voice_files_path added")
                
                conn.commit()
                print("[Database Fix] ✅ All columns added successfully!")
                
                # Verify columns
                cursor.execute("PRAGMA table_info(api_settings)")
                new_columns = [col[1] for col in cursor.fetchall()]
                print(f"[Database Fix] Updated columns: {new_columns}")
                
            except Exception as e:
                print(f"[Database Fix] Error adding columns: {e}")
                conn.rollback()
                raise
            finally:
                conn.close()
            
            # Create default user if not exists (using ORM)
            default_user = User.query.filter_by(id=1).first()
            if not default_user:
                print("[Database Fix] Creating default user...")
                default_user = User(
                    id=1,
                    username='default_user',
                    email='default@chatbot.local'
                )
                default_user.set_password('default_password_change_me')
                db.session.add(default_user)
                db.session.commit()
                print("[Database Fix] ✓ Default user created")
            
            print("[Database Fix] ✅ Database fix completed!")
        else:
            print("[Database Fix] For non-SQLite databases, please run migrations manually")

if __name__ == '__main__':
    fix_database()
