import sqlite3
import os

DB_NAME = "library.db"

def init_db():
    """Initializes the local SQLite database and creates the books table."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            edition TEXT,
            publisher TEXT,
            language TEXT,
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    conn.commit()
    conn.close()
    print(f"Database initialized successfully at: {os.path.abspath(DB_NAME)}")

def insert_books_batch(books_list: list):
    """Inserts a list of dictionary items into the database in one transaction."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Safely extract values, defaulting to None if key is missing
    insert_data = [
        (
            b.get("title"),
            b.get("author"),
            b.get("edition"),
            b.get("publisher"),
            b.get("language")
        )
        for b in books_list
    ]
    
    cursor.executemany("""
        INSERT INTO books (title, author, edition, publisher, language)
        VALUES (?, ?, ?, ?, ?)
    """, insert_data)
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    # If run directly, initialize the database
    init_db()