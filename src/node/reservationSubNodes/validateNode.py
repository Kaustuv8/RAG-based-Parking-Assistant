
from src.memory.agentState import AgentState
from datetime import datetime
import re
from langgraph.types import Command
from langgraph.graph import END
from langchain.messages import AIMessage

def validationNode(state: AgentState):
    errors = {}

    #Vehicle number validation
    vehicle_number = state["vehicle_number"].strip().upper()

    pattern = r'^[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,3}\s?\d{1,4}$'

    if not re.match(pattern, vehicle_number):
        errors["vehicle_number"] = "Invalid vehicle number."
    # else:
    #     print("Invalid vehicle number")
    #Vehicle validation
    if not state["vehicle"] or not state["vehicle"] in ("auto", "four-wheeler", "two-wheeler"):
        errors["vehicle"] = "Invalid vehicle type.\n Vehicle can be: auto, four-wheeler or two-wheeler."
        state["vehicle"] = None
    # Aadhar validation
    
    if not state["aadhar"] or not re.fullmatch(r"\d{12}", state["aadhar"]):
        errors["aadhar"] = "Aadhar must be 12 digits"
        state["aadhar"] = None
    # Date validation
    try:
        date_obj = datetime.strptime(state["date"], "%Y-%m-%d")
        if date_obj.date() < datetime.today().date():
            errors["date"] = "Date must be in future"
            state["date"] = None

    except:
        errors["date"] = "Invalid date format"
        state["date"] = None

    # Time validation
    try:
        time_obj = datetime.strptime(state["time"], "%H:%M:%S")
    except:
        errors["time"] = "Invalid time format"
        state["time"] = None

    if(not errors):
        
        return Command(
        update={
            "request_status": "pending",
        },
         goto="humanEscalationNode"
    )
        
    #     return Command(
    #      goto="reservationResultNode"
    # )
    awaiting = []
    aiResponse = "Error in valdiation, please check the following fields: "
    for k,v in errors.items():
        aiResponse+=f"\n{k} : {v}"
        awaiting.append(k)
    aiResponse += "\nPlease rewrite these values."
    
    return Command(
        update={
            "messages":[AIMessage(aiResponse)],
            "errors":errors,
            "awaiting_field": awaiting
        },
        goto=END
    )