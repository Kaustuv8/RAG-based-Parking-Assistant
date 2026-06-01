from mcp.server.fastmcp import FastMCP
from src.database.sqlDB import db
import asyncio

mcp = FastMCP("parking-server")

@mcp.tool()
async def create_reservation(
    aadhar_id: str,
    spot_id: int,
    reservation_time: str,
    approval_time: str,
    vehicle_number: str,
    vehicle_type: str
):

    result = await asyncio.to_thread(
        db.insertReservation,
        aadhar_id=aadhar_id,
        spot_id=spot_id,
        reservation_time=reservation_time,
        approval_time=approval_time,
        vehicle_type=vehicle_type,
        vehicle_number=vehicle_number
    )

    return {
        "success": True,
        "reservation_id": result
    }

if __name__ == "__main__":
    mcp.run()