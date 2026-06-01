from src.initializeAgents.initializeAgent import initialize_agents
from src.memory.agentState import AgentState
from langchain.messages import SystemMessage, AIMessage
from uuid import uuid4
from langgraph.graph import END
from langgraph.types import Command
from src.inputSchemas.confirmationSchema import confirmationSchema
import time
from src.database.sqlDB import db

def reservationResultNode(state: AgentState):
    request_id = state["request_id"]
    if state["request_status"] == "rejected":
        returnMessage = f"Reservation request rejected by admin. Please try contacting the office for further descrepancy. Note down the request id for reference: {request_id}"
        return Command(
            update = {
                "messages": [AIMessage(returnMessage)],
                "request_status": None,
                "aadhar": None,
                "date": None,
                "time": None,
                "awaiting_field": None,
                "errors": None,
                "request_id": None,
                "request_status": None,
                "vehicle_number": None
                },
            goto = END
        )
    # try:
    #Fetch an empty parking spot
    spot_id = db.retrieveEmptyParkingSpot()
    print("spot_id obtained!")
    approval_time = db.fetchApprovalTime(request_id=request_id)[0]
    print("approval time obtained!")
    date = state["date"] + " " + state["time"]
    try:
        if(spot_id is None):
            returnMessage = "Sorry, all the spots are reserved. Try again later when we have some empty spots."
        else:
            # UPDATE Reservation Requests
            spot = db.insertReservation(
                aadhar_id= state["aadhar"],
                spot_id= spot_id,
                reservation_time=date,
                approval_time=approval_time,
                vehicle_number=state["vehicle_number"],
                vehicle_type=state["vehicle"]
            )
            with open("src/database/reservation.text", "a") as f:
                f.write(f"{state['aadhar']} | {state['vehicle_number']} | {date} | {approval_time}\n")
        print("This step is done as well!")
        returnMessage = f"Reservation request Successful. Please note down the reservation_id for future queries: {spot}"

        return Command(
            update = {
                "messages": [AIMessage(returnMessage)],
                "request_status": None,
                "aadhar": None,
                "date": None,
                "time": None,
                "awaiting_field": None,
                "errors": None,
                "request_id": None,
                "request_status": None,
                "vehicle_number": None
                },
            goto = END
        )
    except Exception as e:
        print(e)
        return Command(
            update = {
                "messages": [AIMessage("Reservation failed due to a database insertion error, try again later")],
                },
            goto = END
        )
    
    