from src.memory.agentState import AgentState
from src.initializeAgents.initializeAgent import initialize_agents
from langgraph.types import Command
import requests
from langgraph.types import interrupt
from langgraph.config import get_config
from uuid import uuid4
import time
from langchain.messages import AIMessage
from langgraph.graph import END
from src.database.sqlDB import db



def humanEscalationNode(state: AgentState):

    config = get_config()
    requestId = str(uuid4().fields[-1])[:5]
    print('-'*50)
    print(state["aadhar"])
    print(requestId)
    print(state["date"])
    print(state["time"])
    print(state["vehicle"])
    print(state["request_status"])
    print(state["vehicle_number"])
    print('-'*50)
    # insertRequest(str(requestId), str(thread_id))
    
    db.reservationRequestInsert(
        state["aadhar"], 
        request_id=requestId, 
        vehicle_type=state["vehicle"], 
        time=state["date"] + " " + state["time"],
        vehicle_number=state["vehicle_number"]
    )


    payload = {
        "request_id": int(requestId),
        "aadhar": state["aadhar"],
        "date_time": state["date"] + " " + state["time"],
        "vehicle": state["vehicle"],
        "vehicle_number": state["vehicle_number"]
    }

    requests.post(
        "http://localhost:8001/approval-request",
        json=payload
    )
    # response = interrupt({
    #     "type": "admin_approval",
    #     "request_id": requestId
    # })

    # status = "pending"
    # while(True):
    #     time.sleep(5)
    #     print("awaiting admin approval")
    #     condition, status = isNotPendingWithStatus(request_id=requestId, aadhar_id=state["aadhar"])
    #     if condition:
    #         break   
    
    return Command(
        update= {
            "messages": [
                AIMessage("Please await administrator approval.")
            ],
            "request_id": requestId,
            "status": "pending",
            },
        goto="waitNode"
    )

    
   
