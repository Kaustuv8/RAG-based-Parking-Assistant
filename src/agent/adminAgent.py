# admin_agent.py

from langgraph.graph import StateGraph
from src.node.adminEscalation.adminApproval import adminApprovalNode


builder = StateGraph(dict)

builder.add_node("approval", adminApprovalNode)

builder.set_entry_point("approval")

admin_graph = builder.compile()