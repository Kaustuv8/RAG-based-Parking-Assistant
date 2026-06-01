
from langgraph.graph import MessagesState, END
from langgraph.types import Command
from langgraph.graph import MessagesState
from src.initializeAgents.initializeAgent import initialize_agents
from src.inputSchemas.queryClassification import QueryClassification
from src.memory.agentState import AgentState
from langchain.messages import AIMessage, SystemMessage

def checkForEmptyParkingNode(state: AgentState):
    """Checks if any parking spot is available."""
    parkingAssistant = initialize_agents()["parkingAssistant"]
    if state.get("awaiting_field"):
        return Command(goto="infoExtractor")

    prompt = f"""
        Use the sql tools to see whether any empty parking lot is available. Reply simply as "available" or "not available". Nothing more, or nothing less. 
     """
    
    response = parkingAssistant.invoke(
        {
            "messages" : [SystemMessage(prompt)]
        }
    )
    response = response["messages"][-1].content.lower()

    if "not available" in response:
        return Command(
            update = {
                "messages" : [AIMessage("Sorry, no parking spot is available.")],
            },
            goto=END
        )
    aiMssg = "Please enter your aadhar, date, time, the type of vehicle and the vehicle number for reservation.\n Valid vehicles are: Four-wheelers, two-wheelrs and Autorickshaws."
    awaitingField = ["aadhar", "date", "time", "vehicle", "vehicle_number"]
    return Command(
            update = {
                "started" : True,
                "messages" : [AIMessage(aiMssg)],
                "awaiting_field": awaitingField,
                "errors": {}
            },
            goto=END
        )