
from langgraph.graph import MessagesState, END
from langgraph.types import Command
from langgraph.graph import MessagesState
from src.initializeAgents.initializeAgent import initialize_agents
from src.inputSchemas.queryClassification import QueryClassification
from src.memory.agentState import AgentState
from langchain.messages import AIMessage

def routerNode(state: AgentState):
    """LLM classifies the prompt based on what the user wants."""
    if not state.get("messages"):
        return Command(goto=END)
    # if state.get("request_status") == "pending":
    #     return Command(goto="waitNode")
    structured_output = initialize_agents()["baseModel"].with_structured_output(QueryClassification)

   
    if state.get("awaiting_field"):
        return Command(goto="infoExtractor")

    prompt = f"""
        Classify what this user wants. Classification can be one of the following:
        -> reservation: If the user specifically asks to reserve a parking spot.
        -> cancellation: If the user provides the reservation id to cancel a request. The reservation id is mandatory here.
        -> other: Anything else, especially if related to parking information.

        User message: {state['messages'][-1].content}   
     """
    
    classification = structured_output.invoke(prompt)
        
    if classification["intent"] == "reservation":
        return Command(
            # update = {
            #     "started" : True,
            #     "messages" : [AIMessage("Please enter your aadhar, date, time and the type of vehicle for reservation.\n Valid vehicles are: Four-wheelers, two-wheelrs and Autorickshaws.")],
            #     "awaiting_field": ["aadhar", "date", "time", "vehicle"],
            #     "errors": {}
            # },
            goto="checkForEmptyParkingNode"
        )
    elif classification["intent"] == 'cancellation':
        return Command(
            goto="cancellationNode"
        )
    return Command(
            goto="parkingNode"
        )