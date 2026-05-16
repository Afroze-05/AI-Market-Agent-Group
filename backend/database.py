import sqlite3
import os

# Database file path
DB_PATH = os.path.join(os.path.dirname(__file__), "history.db")

def init_db():
    """Initializes the database and creates the history table."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_input TEXT NOT NULL,
            response TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_history(user_input, response):
    """Saves a new analysis entry to the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO history (user_input, response) VALUES (?, ?)', (user_input, response))
    conn.commit()
    conn.close()

def get_history():
    """Retrieves all history entries from the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, user_input, response, created_at FROM history ORDER BY created_at DESC')
    rows = cursor.fetchall()
    conn.close()
    
    history_list = []
    for row in rows:
        history_list.append({
            "id": row[0],
            "user_input": row[1],
            "response": row[2],
            "created_at": row[3]
        })
    return history_list

def delete_history_item(item_id):
    """Deletes a single history item by ID."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM history WHERE id = ?', (item_id,))
    conn.commit()
    conn.close()

def clear_all_history():
    """Clears all history from the table."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM history')
    conn.commit()
    conn.close()

# Initialize the DB when this module is imported
init_db()
