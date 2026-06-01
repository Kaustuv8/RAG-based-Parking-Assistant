import sqlite3
con = sqlite3.connect("parking.db")
con.execute("PRAGMA journal_mode=WAL;")
con.close()
class SQLDB():

    def __init__(self):

        self.initialize_database()
    
    def is_table_empty(self, table_name):
        con = self.get_connection()
        cursor = con.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        con.close()
        return count == 0

    def get_connection(self):
        """Returns the SQLite database connection."""
        return sqlite3.connect("parking.db", timeout=30)

    
    def seed_data(self):
        con = self.get_connection()
        cursor = con.cursor()
        cursor.execute("""
            INSERT INTO parking_spots (id, location, is_reserved) VALUES
            (1, "Location B", 0),
            (2, "Location E", 0),
            (3, "Location C", 1),
            (4, "Location A", 0),
            (5, "Location B", 0),
            (6, "Location B", 0),
            (10, "Location D", 1),
            (143, "Location D", 0)
        """)
        cursor.execute("""
            INSERT INTO reservations (aadhar_id, spot_id, reservation_time, vehicle_type, approval_time, vehicle_number) VALUES
            (123456789012, 3, '2024-01-01 10:00:00','two-wheeler', '2024-01-01 19:00:00', 'XX88 XY8888')
        """)
        con.commit()
        con.close()

    def initialize_database(self):
        """Initializes the database with necessary tables."""
        con = self.get_connection()
        cursor = con.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parking_spots (
                id INTEGER PRIMARY KEY,
                location TEXT NOT NULL,
                is_reserved BOOLEAN NOT NULL
            )
        """)
        cursor.execute("""
                CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                aadhar_id BIGINT,
                spot_id INTEGER NOT NULL,
                reservation_time TEXT NOT NULL,
                approval_time TEXT,
                vehicle_type TEXT,
                vehicle_number TEXT,
                FOREIGN KEY (spot_id) REFERENCES parking_spots (id)
            )
        """) #Vehicle type can be: two-wheeler, four-wheeler or auto
        cursor.execute("""
                CREATE TABLE IF NOT EXISTS approvals (
                request_id INTEGER PRIMARY KEY,
                aadhar_id BIGINT,
                request_time TEXT,
                vehicle_type TEXT,
                status TEXT,
                vehicle_number TEXT,
                approval_time TEXT
            )
        """) #status can be :pending, approved or rejected.
        if self.is_table_empty("parking_spots") and self.is_table_empty("reservations"):
            self.seed_data()
        con.commit()
        con.close()
        
    
    def removeTable(self):
        """Removes all data from the database tables."""
        con = self.get_connection()
        cursor = con.cursor()
        cursor.execute("DROP TABLE IF EXISTS parking_spots;")
        cursor.execute("DROP TABLE IF EXISTS reservations;")
        cursor.execute("DROP TABLE IF EXISTS approvals;")
        con.commit()
        con.close()

    def fetchParkingInfo(self):
        con = self.get_connection()
        cursor = con.cursor()
        cursor.execute(""" SELECT * FROM parking_spots""")
        result = cursor.fetchall()
        con.close()
        return result
############# Correct from here below:
    def fetchReservationInfo(self, id: str):
        con = self.get_connection()
        cursor = con.cursor()
        cursor.execute(
            """ SELECT * FROM reservations WHERE id = ?""", 
            (id,)
        )
        result = cursor.fetchall()
        con.close()
        return result
    
    def fetchReservationRequests(self,aadhar_id: str, request_id: int = None):
        con = self.get_connection()
        cursor = con.cursor()
        if request_id is None :
            cursor.execute("""
            SELECT * FROM approvals WHERE aadhar_id = ?;
            """,
            (aadhar_id,)
        )
        else: 
            cursor.execute("""
            SELECT * FROM approvals WHERE aadhar_id = ? and request_id = ?;
            """,
            (aadhar_id, request_id,)
            )
        result = cursor.fetchall()
        con.close()
        return result
    
    def containsPendingRequests(self, aadhar_id: str) -> bool:
        """Check if there is a pending request."""
        
        con = self.get_connection()
        cursor = con.cursor()
        result = cursor.execute(
            """SELECT * FROM approvals WHERE aadhar_id = ? and status = 'pending';
            """,
            (aadhar_id,)
        )
        #conn.commit()  
        result = result.fetchall()
        con.close()
        return len(result) > 0

    def isNotPendingWithStatus(self, aadhar_id: str, request_id: int):
        con = self.get_connection()
        cursor = con.cursor()
        result = cursor.execute(
            """SELECT status FROM approvals WHERE request_id = ? and aadhar_id = ?;
            """,
            (request_id, aadhar_id,)
        )
        result = result.fetchall()[0][0]
        con.close()
        return result != 'pending', result
        


    def updatePendingRequest(self, request_id: int, status: str, approval_time: str):
        """Used for upadating a pending request."""
        con = self.get_connection()
        cursor = con.cursor()
        cursor.execute("""
            UPDATE approvals SET status = ?, approval_time = ? WHERE request_id = ?
        """,
        (status, approval_time, request_id,)
        )

        con.commit()
        con.close()

    def reservationRequestInsert(self,aadhar_id: str, request_id: int, time: str, vehicle_number: str, vehicle_type,status: str = "pending"):
        """Inserts a reservation request for the given aadhar id and request_id."""
        
        con = self.get_connection()
        cursor = con.cursor()
        cursor.execute(
            """INSERT INTO approvals (request_id, aadhar_id, status, request_time, vehicle_type, vehicle_number) VALUES
                    (?, ?, ?, ?, ?, ?);
            """,
            (request_id, aadhar_id, status, time, vehicle_type, vehicle_number,)
        )
        con.commit()
        con.close()
    

    def insertReservation(self, aadhar_id: str, spot_id: int, reservation_time: str, approval_time: str, vehicle_type: str, vehicle_number: str):
        """Inserts reservation. Updates Parking spot. Returns the id of the new reservation spot."""
        con = self.get_connection()
        cursor = con.cursor()
        # print(type(param5))
        result = cursor.execute("SELECT id FROM reservations GROUP BY id HAVING id = MAX(id);").fetchone()
        result = 1 if result is None else result[0] + 1
        cursor.execute(
            """ INSERT INTO reservations (aadhar_id, spot_id, reservation_time, vehicle_type, approval_time, vehicle_number) VALUES
            (?, ?, ?, ?, ?, ?)
        """,
            (aadhar_id, spot_id, reservation_time, vehicle_type, approval_time, vehicle_number,)
        )
        cursor.execute(
            """UPDATE parking_spots SET is_reserved = 1 WHERE id = ?""",
            (spot_id,)
        )
        con.commit()
        con.close()
        return result



    def retrieveEmptyParkingSpot(self):
        """The first empty parking spot is returned. If not found, returns None."""
        con = self.get_connection()
        cursor = con.cursor()
        cursor.execute(
            """
            SELECT id FROM parking_spots
            WHERE is_reserved = 0;
            """
        )    
        result = cursor.fetchone()
        con.close()

        if result is None:
            return None
        return result[0]
        
    def fetchApprovalTime(self, request_id):
        """Fetches the approval time from the approvals table"""
        con = self.get_connection()
        cursor = con.cursor()
        result = cursor.execute(
            """
            SELECT approval_time from approvals WHERE request_id = ?
            """,
            (request_id,)
        ).fetchone()
        con.close()
        return result
    
    def removeReservation(self, id: str, aadhar: str):
        """Removes Reservation from the reservation table. Updates the parking_spot table. Returns None if the spot is not found"""
        con = self.get_connection()
        cursor = con.cursor()
        # Fetch spot_id of the parking_lot
        spot = cursor.execute("SELECT spot_id FROM reservations WHERE id = ? and aadhar_id = ?", (id,aadhar,)).fetchone()
        if spot is None:
            return 0
        
        cursor.execute("DELETE FROM reservations WHERE id = ? and aadhar_id = ?;", (id, aadhar,))
        cursor.execute("UPDATE parking_spots SET is_reserved = 0 WHERE id = ?;", (spot[0],))
        con.commit()
        con.close()
        return 1
    
db = SQLDB()

# if __name__ == "__main__":
#     db = SQLDB()
#     conn = db.get_connection()
#     cursor = conn.cursor()
#     db.removeTable()
#     cursor.execute("SELECT sqlite_version();")
#     print("SQLite version:", cursor.fetchone()[0])
#     conn.close()
    