import sqlite3

# Connect to the database
conn = sqlite3.connect('instance/chatbot.db')
cursor = conn.cursor()

# Update all token_usage records to the new limit
cursor.execute('UPDATE token_usage SET token_limit = 50000 WHERE token_limit = 10000')

# Commit the changes
conn.commit()

# Get the number of rows updated
rows_updated = cursor.rowcount
print(f"Updated {rows_updated} token_usage records with new limit of 50,000 tokens per day")

# Close the connection
conn.close()
