from src.database.weaviateClient import weaviateClient
from src.database.dataInitializer.staticDataIngestion import ingest_data



def test_weaviate_connection() -> None:
    client = weaviateClient().get_client()
    assert client.is_connected() is True
    client.close()
    
def test_weaviate_collections() -> None:
    client = weaviateClient.get_client()
    ingest_data()  # Ensure data is ingested before testing
    parkingData = client.collections.get("ParkingData")
    client.close()
    assert len(parkingData) > 0


