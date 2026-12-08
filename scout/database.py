"""SQLite database for saving repositories."""
import sqlite3
from pathlib import Path

# Store the database in the project root
DB_PATH = Path(__file__).parent.parent / "scout.db"

def init_db():
    """Create the table if it doesn't exist."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS saved_repos (
                full_name TEXT PRIMARY KEY,
                url TEXT,
                description TEXT,
                language TEXT,
                stars INTEGER
            )
        """)

def save_repo(repo) -> bool:
    """Save a repo to the database. Returns True if new, False if already saved."""
    init_db()
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "INSERT INTO saved_repos (full_name, url, description, language, stars) VALUES (?, ?, ?, ?, ?)",
                (repo.full_name, repo.url, repo.description, repo.language, repo.stars)
            )
        return True
    except sqlite3.IntegrityError:
        return False  # Already saved

def get_saved_repos() -> list[dict]:
    """Retrieve all saved repos from the database."""
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("SELECT * FROM saved_repos ORDER BY stars DESC")
        return [dict(row) for row in cursor.fetchall()]

def delete_repo(full_name: str):
    """Remove a repo from the database."""
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM saved_repos WHERE full_name = ?", (full_name,))