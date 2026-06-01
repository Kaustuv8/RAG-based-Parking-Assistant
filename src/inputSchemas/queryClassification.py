from typing_extensions import TypedDict 
from typing import Literal

class QueryClassification(TypedDict):
    intent: Literal["other", "reservation", "cancellation"]
