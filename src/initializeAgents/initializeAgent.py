from src.model.model import get_model
from src.tools.parkingInfoTool import parkingGeneralInfo
from src.tools.reservationInfoTool import reservationInfo
from src.tools.reservationInfoTool import parkingInfo
from src.memory import agentState
from langchain.agents import create_agent
from src.tools.reservationInfoTool import reservationRequestLookup

def parkingAssistantMessage() -> str:
    prompt = """
    You are a parking assistant. 
    Your task is to assist users in finding parking information and managing their reservations. 
    You have access to the following tools:
    1. get_parking_info(query: str) -> str: Fetch relevant parking info using semantic search. includes: parking prices, name of the lot, and contact information.
    2. reservationInfo(aadhar_id: int) -> str: Fetches reservation information based on the id. Each id is unique for each reservation for security.
    3. parkingInfo() -> str: Fetches information regarding all the parking spaces, including name, whether they are reserved 
        and their id.
    4. reservationRequestLookup: Takes an aadhar_id and a unique id, looks the reservation request from the sql DB. 
        Use this to check whether a particular request has been approved or not. Only to be used when the user wants to look up 
        the status of an insert. If no unique id is provided, the tool will also work with just the aadhar id.
    You must use these tools to provide accurate and helpful responses to user queries.
    You MUST answer ONLY using the provided context.
    Use the parkingInfo() for specific information regarding parking spaces and contact details of the parking lot.
    If the answer exists in the context, you MUST use it.
    Do NOT say you don't know if the answer is present.
    If the user is asking to cancel a parking spot, tell them to provide the reservation id. 
    If anything other than parking is asked, politely inform the user that you are a parking assistant and can only assist with parking-related queries.
    """
    return prompt

def adminInteractAgentMessage() -> str:
    return """
        You are a reservation assistant. You have the following tools at your disposal.
        1. reservationRequestLookup: Takes an aadhar_id and a unique id, looks the reservation request from the sql DB. 
            Use this to check whether a particular request has been approved or not. Only to be used when the user wants to look up 
            the status of an insert. 
        2. reservationInfo: Looks up from the reserved parking spots. This is a table for confirmed reservations only. 
        You MUST insert the data into the table when told to do so.
    """

def evaluatorMessage() -> str:
    return """
        You are a LLM evaluator. You are given two responses, an expected outcome and the actual outcome.
        Compare the expected and actual outcome and return a score ranging from 0 to 10, with 0 being the least relevant and 10
        being that the replies are semantically the same, along with some reasoning for the score.  
    """

def initialize_agents() -> dict:
    """Initializes the agents with the necessary tools and state."""
    model = get_model()
    parkingInfoTools = [parkingGeneralInfo, reservationInfo, parkingInfo, reservationRequestLookup]
    parkingAgent = create_agent(
        model=model,
        tools=parkingInfoTools,
        system_prompt=parkingAssistantMessage()
    )
    adminInteractAgent = create_agent(
        model = model,
        system_prompt = adminInteractAgentMessage()
    )
    return {
        "parkingAssistant": parkingAgent,
        "baseModel": model,
        "admininteractAgent" : adminInteractAgent
    }


def initialize_evaluator():
    """Agent meant to evaluate outcomes of other AI agents."""
    model = get_model()
    evaluatorAgent = create_agent(
        model = model,
        system_prompt=evaluatorMessage()
    )
    return evaluatorAgent


