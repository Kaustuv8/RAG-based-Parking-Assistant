from src.database.sqlDB import SQLDB

db = SQLDB()
db.removeTable()  # Clear existing data for testing
db.initialize_database()  # Ensure the database is initialized
cursor = db.get_connection().cursor()

def test_sql_connection():
    conn = db.get_connection()
    assert conn is not None

def test_sql_tables():
    cursor.execute("SELECT * from parking_spots;")
    assert cursor.fetchone() is not None
    
    cursor.execute("SELECT * from reservations;")
    assert cursor.fetchone() is not None

def test_sql_data():
    cursor.execute("SELECT * from parking_spots;")
    parking_spots = cursor.fetchall()
    assert len(parking_spots) > 0

    cursor.execute("SELECT * from reservations;")
    reservations = cursor.fetchall()
    assert len(reservations) > 0

def test_sql_reservation_query():
    aadhar_id = 123456789012
    cursor.execute("SELECT * from reservations WHERE aadhar_id = ?", (aadhar_id,))
    reservation = cursor.fetchone()
    assert reservation is not None
    assert reservation[0] == aadhar_id