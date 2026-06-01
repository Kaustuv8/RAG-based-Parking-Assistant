from pydantic import BaseModel
from typing import Optional

class ReservationInfo(BaseModel):
    aadhar: Optional[str]
    date: Optional[str]
    time: Optional[str]
    vehicle: Optional[str]
    vehicle_number: Optional[str]