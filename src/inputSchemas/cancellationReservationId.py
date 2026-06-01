from pydantic import BaseModel
from typing import Optional

class reservationIdSchema(BaseModel):
    reservation_id: Optional[int] = None
    aadhar: Optional[str] = None