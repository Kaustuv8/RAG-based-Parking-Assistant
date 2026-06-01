from src.memory.agentState import AgentState
from src.initializeAgents.initializeAgent import initialize_agents
from langgraph.types import Command
import requests
from langgraph.types import interrupt
from langgraph.config import get_config
from uuid import uuid4
import time
from src.database.sqlDB import db

def waitNode(state: AgentState):
    requestId = state["request_id"]
    status = "pending"
    while(True):
        time.sleep(5)
        print("awaiting admin approval")
        condition, status = db.isNotPendingWithStatus(request_id=requestId, aadhar_id=state["aadhar"])
        if condition:
            break   

    return Command(
        update= {
            # "request_status": response["approval_status"],
            "request_id": requestId,
            "request_status": status,
            },
        goto="reservationResultNode"
    )

    
   
