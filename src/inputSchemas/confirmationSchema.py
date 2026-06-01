from typing_extensions import TypedDict 
from typing import Literal

class confirmationSchema(TypedDict):
    result: Literal["successful", "error"]
