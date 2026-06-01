from langchain.messages import SystemMessage, ToolMessage, AIMessage
from langgraph.graph import MessagesState, END
from langgraph.types import Command
from langgraph.graph import MessagesState
# from src.agent.modelToolProvider.modelDict import model_by_designation
# from src.agent.modelToolProvider.toolDict import tools_by_name
from src.initializeAgents.initializeAgent import initialize_agents
from src.tools.reservationInfoTool import reservationInfo, parkingInfo
from src.memory.agentState import AgentState


from langchain.messages import AIMessage

def parkingNode(state: AgentState):
    model = initialize_agents()["parkingAssistant"]

    response = model.invoke({
        "messages": state["messages"]
    })

    return response   