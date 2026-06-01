"""LangGraph single-node graph template.

Returns a predefined response. Replace logic and configuration as needed.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph
from langgraph.runtime import Runtime
from typing_extensions import TypedDict
from src.database.weaviateClient import client
from src.node.parkingInfo import parkingNode
from src.node.routerNode import routerNode
from src.node.reservationSubNodes.infoExtractor import infoExtractor
from src.node.checkForEmptyParking import checkForEmptyParkingNode
from src.node.reservationSubNodes.validateNode import validationNode
from src.memory.agentState import AgentState
from src.node.reservationSubNodes.reservationResultNode import reservationResultNode
from src.node.reservationSubNodes.checkForPendingRequest import checkForPendingRequestNode
from src.node.adminEscalation.humanEscalation import humanEscalationNode
from src.node.adminEscalation.wait import waitNode
from src.node.reservationSubNodes.cancellation import cancellationNode

graph = StateGraph(AgentState)
graph.add_node(routerNode)
graph.add_node(parkingNode)
graph.add_node(reservationResultNode)
graph.add_node(infoExtractor)
graph.add_node(validationNode)
graph.add_node(checkForEmptyParkingNode)
graph.add_node(checkForPendingRequestNode)
graph.add_node(humanEscalationNode)
graph.add_node(waitNode)
graph.add_node(cancellationNode)
graph.add_edge("__start__", "routerNode")

import asyncio
# from src.mcp.client import initialize_mcp

# asyncio.run(initialize_mcp())

memory = MemorySaver()
graph = graph.compile(
    name = "hell",
    # checkpointer=memory,
)




