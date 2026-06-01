from src.database.sqlDB import db
from langchain.tools import tool
from uuid import uuid4
'''
TODO:
 -> Make a function that can update reservations table as the data arrives. 
'''




@tool
def parkingInfo():
    """Fetches parking information from the SQL database. Covers the number of free parking spaces, and whether they are reserved or not. Good for if user specifically asks about the free or reserved parking lot."""
    results = db.fetchParkingInfo()
    return str(results)


@tool
def reservationInfo(id: str):
    """Fetches reservation information from the SQL database. Required id."""
    results = db.fetchReservationInfo(id)
    return str(results)


@tool 
def reservationRequestLookup(aadhar_id: str, request_id: int = None):
    """Looks up reservation request status from the sql database. Only if the user asks."""
   
    return str(db.fetchReservationInfo(aadhar_id, request_id))