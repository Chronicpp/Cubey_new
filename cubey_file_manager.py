import sqlite3
import json
import cubey_globals as g
import cubey_migrations
from sqlite_utils import Database
from contextlib import closing


def init_db():
    
    db = Database(g.DB_PATH)
    cubey_migrations.migration.apply(db)
    db.close()

    with closing(get_db_conn()) as conn:
        # cursor = conn.cursor()
        # cursor.execute("INSERT OR IGNORE INTO player_profile (id) VALUES (1)")
        # cursor.execute("INSERT OR IGNORE INTO settings (id) VALUES (1)")
        # conn.commit()

        with conn:
            conn.execute("INSERT OR IGNORE INTO player_profile (id) VALUES (1)")
            conn.execute("INSERT OR IGNORE INTO settings (id) VALUES (1)")

    # with sqlite3.connect(g.DB_PATH) as data:
        
    #     cursor = data.cursor()  # cursor is the object used to do SQL commands

    #     cursor.execute("PRAGMA journal_mode = WAL;")
    #     # Safe with WAL mode; avoids waiting for full OS disk flushes on every commit
    #     cursor.execute("PRAGMA synchronous = NORMAL;")
    #     # Increase cache size to 64MB (negative number means kilobytes)
    #     cursor.execute("PRAGMA cache_size = -64000;")
    #     # Keep temporary tables and indices in RAM instead of disk
    #     cursor.execute("PRAGMA temp_store = MEMORY;")
    #     # Use memory-mapped I/O (e.g., 256MB) to speed up read-heavy operations
    #     cursor.execute("PRAGMA mmap_size = 268435456;")


    #     # cursor.execute("""
    #     #         CREATE TABLE IF NOT EXISTS player_profile (  
    #     #             id INTEGER PRIMARY KEY CHECK (id = 1),
    #     #             username TEXT DEFAULT 'Player',
    #     #             high_score INTEGER DEFAULT 0,
    #     #             kills INTEGER DEFAULT 0
    #     #         )
    #     #     """) # creates table if none exists |  forces only one row, so multiples are never created (remove the id=1 check for multiple rows)  |  username  |  high score  |  kdr  |  keybinds

    #     # cursor.execute("""
    #     #     CREATE TABLE IF NOT EXISTS "settings" (
    #     #         id INTEGER PRIMARY KEY CHECK (id = 1),
    #     #         volume INTEGER DEFAULT 100,
    #     #         aim_line BOOLEAN DEFAULT 0,
    #     #         crosshair_length INTEGER DEFAULT 4
    #     #     );
    #     # """)
        
    #     # ensure a default row exists
    #     cursor.execute("INSERT OR IGNORE INTO player_profile (id) VALUES (1)")  # creates default row
    #     cursor.execute("INSERT OR IGNORE INTO settings (id) VALUES (1)")  # creates default row
        

def get_db_conn():
    
    conn = sqlite3.connect(g.DB_PATH)
    
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA cache_size = -64000;")
    conn.execute("PRAGMA temp_store = MEMORY;")
    conn.execute("PRAGMA mmap_size = 268435456;")
    
    return conn


def save_plr_data(username: str, high_score: int, kills: int):
    
    with closing(get_db_conn()) as conn:

        with conn:

            conn.execute(
                """
                    UPDATE player_profile 
                    SET username = ?, high_score = ?, kills = ?
                    WHERE id = 1
                """,
                # always use "= ?" to prevent crashes and SQL injection.

                (username, high_score, kills),  # SQL only supports basic types, convert dictionary into json string
            )


def load_plr_data():
    
    with closing(get_db_conn()) as conn:

        with conn:
            
            row = conn.execute(
                "SELECT username, high_score, kills FROM player_profile WHERE"
                " id = 1"
            ).fetchone()

    if row is None:
        return {
            "username": "Player",
            "high_score": 0,
            "kills": 0,
        }

    return {
        "username": row[0],
        "high_score": row[1],
        "kills": row[2],
    }


def save_settings(volume: int, aim_line: bool, crosshair_length: int):
    
    with closing(get_db_conn()) as conn:
        
        with conn:

            conn.execute(
                """
                    UPDATE settings 
                    SET volume = ?, aim_line = ?, crosshair_length = ?
                    WHERE id = 1
                """,
                (volume, aim_line, crosshair_length),
            )


def load_settings():
    
    with closing(get_db_conn()) as conn:
        
        with conn:

            row = conn.execute(
                "SELECT volume, aim_line, crosshair_length FROM settings WHERE"
                " id = 1"
            ).fetchone()  # grabs matching row from the SELECT query

    if row is None:
        return {
            "volume": 100,
            "aim_line": False,
            "crosshair_length": 4,
        }
    
    return {
        "volume": row[0],
        "aim_line": bool(row[1]),
        "crosshair_length": row[2],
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
