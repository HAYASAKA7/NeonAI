#!/usr/bin/env python3
"""Check database schema"""

import os
import sqlite3

db_path = 'instance/chatbot.db'

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get table names
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print("Tables in database:")
    for table in tables:
        print(f"  - {table[0]}")
    
    # Get columns in api_settings table
    print("\nColumns in api_settings table:")
    cursor.execute("PRAGMA table_info(api_settings)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    conn.close()
else:
    print(f"Database not found at {db_path}")
