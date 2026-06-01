from langchain.messages import SystemMessage, ToolMessage, AIMessage
from langgraph.graph import MessagesState, END
from langgraph.types import Command
from langgraph.graph import MessagesState
from src.initializeAgents.initializeAgent import initialize_agents
import json, re
from src.memory.agentState import AgentState
from src.inputSchemas.reservationSchema import ReservationInfo

from src.inputSchemas.reservationSchema import ReservationInfo
import re
import datetime

def infoExtractor(state: AgentState):
    """Extracts information from the user query."""
    model = initialize_agents()["baseModel"].with_structured_output(ReservationInfo)
    date = datetime.datetime.now()
    currentYear = date.year
    response = model.invoke([
        SystemMessage(content=f"""
                      Extract aadhar, date, time, vehicle and vehicle number. 
                      If the year is not specified, enter {currentYear}.Make the necessary conversions as needed:
                      \nDate should be in the following format: YYYY-MM-DD\n
                      Time should be in the following format: HH:MM:SS\n
                      \n vehicle key can be one of the following: two-wheeler, four-wheeler or auto
                      If the specific fields are not specified, leave the fields as None.
                      """),
        state["messages"][-1]
    ])

    update = {
        "aadhar": re.sub(r"\D", "", response.aadhar) if response.aadhar else state.get("aadhar"),
        "date": response.date if response.date else state.get("date"),
        "time": response.time if response.time else state.get("time"),
        "vehicle": response.vehicle if response.vehicle else state.get("vehicle"),
        "vehicle_number": response.vehicle_number if response.vehicle_number else state.get("vehicle_number"),
        "awaiting_field": state.get("awaiting_field", [])
    }
    print(update)
    return Command(update=update, goto="checkForPendingRequestNode")