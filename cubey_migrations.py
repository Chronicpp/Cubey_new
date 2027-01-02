from sqlite_utils import Migrations

migration = Migrations("cubey")


@migration()
def init(db):
    db.execute("""
        CREATE TABLE IF NOT EXISTS "player_profile" (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            username TEXT DEFAULT 'Player',
            high_score INTEGER DEFAULT 0,
            kills INTEGER DEFAULT 0
        );
    """)

@migration()
def m002_remove_keybinds(db):
    pass

@migration()
def m003_remove_keybinds_retry(db):
    # drop= is the column which needs to be deleted
    if "keybinds" in db["player_profile"].columns_dict:
        db["player_profile"].transform(drop={"keybinds"})

@migration()
def m004_remove_keybinds_retry_2(db):
    if "items" in db.table_names():
        db["items"].drop()

    if "keybinds_json" in db["player_profile"].columns_dict:
        db["player_profile"].transform(drop={"keybinds_json"})

@migration()
def m005_add_settings_table(db):
    db.execute("""
        CREATE TABLE IF NOT EXISTS "settings" (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            volume INTEGER DEFAULT 100,
            aim_line BOOLEAN DEFAULT 0,
            crosshair_length INTEGER DEFAULT 4
        );
    """)