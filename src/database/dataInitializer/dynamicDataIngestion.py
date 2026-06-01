from src.database.sqlDB import SQLDB

if __name__ == "__main__":
    db = SQLDB()
    conn = db.get_connection()
    cursor = conn.cursor()
    db.removeTable()
    cursor.execute("SELECT sqlite_version();")
    print("SQLite version:", cursor.fetchone()[0])
    db = SQLDB()
    conn.close()