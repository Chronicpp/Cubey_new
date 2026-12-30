import sqlite3
import json
import cubey_globals as g
import cubey_migrations
from sqlite_utils import Database

def init_db():
  
    with sqlite3.connect(g.DB_PATH) as data:
        
        db = Database(g.DB_PATH)
        cubey_migrations.migration.apply(db)
        db.close()
        
        cursor = data.cursor()  # cursor is the object used to do SQL commands

        cursor.execute("PRAGMA journal_mode = WAL;")
        # Safe with WAL mode; avoids waiting for full OS disk flushes on every commit
        cursor.execute("PRAGMA synchronous = NORMAL;")
        # Increase cache size to 64MB (negative number means kilobytes)
        cursor.execute("PRAGMA cache_size = -64000;")
        # Keep temporary tables and indices in RAM instead of disk
        cursor.execute("PRAGMA temp_store = MEMORY;")
        # Use memory-mapped I/O (e.g., 256MB) to speed up read-heavy operations
        cursor.execute("PRAGMA mmap_size = 268435456;")


        cursor.execute("""
                CREATE TABLE IF NOT EXISTS player_profile (  
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    username TEXT DEFAULT 'Player',
                    high_score INTEGER DEFAULT 0,
                    kills INTEGER DEFAULT 0,
                    keybinds_json TEXT DEFAULT '{}'
                )
            """) # creates table if none exists |  forces only one row, so multiples are never created (remove the id=1 check for multiple rows)  |  username  |  high score  |  kdr  |  keybinds
        
        # ensure a default row exists
        cursor.execute("INSERT OR IGNORE INTO player_profile (id) VALUES (1)")  # creates default row
        


def save_data(username: str, high_score: int, kills: int):
    
    with sqlite3.connect(g.DB_PATH) as data:
        cursor = data.cursor()
        
        cursor.execute(
            """
                UPDATE player_profile 
                SET username = ?, high_score = ?, kills = ?
                WHERE id = 1
            """,
            # always use "= ?" to prevent crashes and SQL injection.

            (username, high_score, kills),  # SQL only supports basic types, convert dictionary into json string
        )


def load_data():
    
    with sqlite3.connect(g.DB_PATH) as conn:
        
        cursor = conn.cursor()

        cursor.execute(
            "SELECT username, high_score, kills FROM player_profile WHERE"
            " id = 1"
        )

        row = cursor.fetchone()  # grabs matching row from the SELECT query

    conn.close()

    return {
        "username": row[0],
        "high_score": row[1],
        "kills": row[2],
    }


# def load_data(player_id: int = 1) -> dict:
#     with closing(sqlite3.connect(g.DB_PATH)) as conn:
#         conn.row_factory = sqlite3.Row
#         cursor = conn.cursor()

#         cursor.execute("SELECT * FROM player_profile WHERE id = ?", (player_id,))
#         row = cursor.fetchone()

#         if not row:
#             return {}

#         return {
#             key: row[key]
#             for key in row.keys()
#             if key.lower() != "id"
#         }
