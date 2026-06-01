from langchain.tools import tool
from src.database.weaviateClient import weaviateClient

weaviateClient = weaviateClient()

@tool
def parkingGeneralInfo(query: str) -> str:
    """Fetches general parking information. Use for when asked general question about the parking lot."""
    docs =  weaviateClient.retrieveInfo(query)
    result = "\n\n".join(docs)
    return result

if __name__ == '__main__':
    doc = weaviateClient.retrieveInfo("Booking process")  
    print(doc)