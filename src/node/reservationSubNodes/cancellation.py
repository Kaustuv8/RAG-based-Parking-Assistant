from src.memory.agentState import AgentState
from src.initializeAgents.initializeAgent import initialize_agents
from src.inputSchemas.cancellationReservationId import reservationIdSchema
from langchain.messages import SystemMessage
from src.database.sqlDB import db
from langgraph.types import Command
from langgraph.graph import END
from langchain.messages import AIMessage

def cancellationNode(state: AgentState):
    baseModel = initialize_agents()["baseModel"]
    baseModel = baseModel.with_structured_output(reservationIdSchema)
    response = baseModel.invoke([
        SystemMessage(content="""
            Extract:
            - reservation id
            - aadhar number

            If either is missing or invalid, return null.
            """),
        state["messages"][-1]
    ])
    print(response)
    spot = response.reservation_id
    aadhar = response.aadhar
    AIMssg = "Reservation not found. Please try with a different reservation id or aadhar."
    if spot is not None and aadhar is not None:        
        try:
            result = db.removeReservation(spot, aadhar)
            AIMssg = "Removal successful." if result == 1 else "Reservation not found. Please try with a valid reservation id."
        except Exception as e:
            print(e.__traceback__)
            AIMssg = f"Removal failed due to the following error : {e}. Please try again later."
    return Command(
        update={
            "messages": [AIMessage(AIMssg)]
        },
        goto=END
    )
