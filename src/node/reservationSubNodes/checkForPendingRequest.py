
from langgraph.graph import MessagesState, END
from langgraph.types import Command
from langgraph.graph import MessagesState
from src.initializeAgents.initializeAgent import initialize_agents
from src.inputSchemas.queryClassification import QueryClassification
from src.memory.agentState import AgentState
from langchain.messages import AIMessage, SystemMessage
from src.database.sqlDB import db

def checkForPendingRequestNode(state: AgentState):
    """Checks if any parking spot is available."""
    print("-"*100)
    print(db.containsPendingRequests(state["aadhar"]))
    print("-"*100)
    if(db.containsPendingRequests(state["aadhar"])):
        # print("Dah Controller was here!")
        return Command(
            update={
                "messages": [AIMessage("Sorry, the given aadhar already has a pending request. Please try again later.")],
                "aadhar": None,
                "date": None,
                "time": None,
                "vehicle": None,
                "vehicle_number": None,
                "awaiting_field": None
            },
            goto=END
        )
    else:
        return Command(
            goto="validationNode"
        )

    