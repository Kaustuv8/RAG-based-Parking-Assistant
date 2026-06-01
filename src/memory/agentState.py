from langgraph.graph import MessagesState
from typing_extensions import TypedDict, Annotated
from typing import Literal, Optional
class AgentState(MessagesState):
    """State for the agent.

    Extend MessagesState to include additional fields as needed.
    """
    # Information
    aadhar: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    vehicle: Optional[str] = None
    request_status: Literal["pending", "rejected", "approved", None] = None
    request_id: Optional[str] = None
    vehicle_number: Optional[str] = None
    # Validation
    errors: dict = {}

    # Control flow
    awaiting_field: list[str] = None #Can be: aadhar, date, time, vehicle, vehicle_number

    # Approval Pending
    is_pending: bool = False