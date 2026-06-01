from langchain_groq import ChatGroq
from src.memory import agentState
from dotenv import load_dotenv
load_dotenv()

model = ChatGroq(model="qwen/qwen3-32b", temperature=0.001)

def get_model():
    """Returns the model instance."""
    return model