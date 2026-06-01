from langchain_text_splitters import RecursiveCharacterTextSplitter
from weaviate.classes.config import Configure
from src.database.weaviateClient import weaviateClient

def ingest_data():
    client = weaviateClient().get_client()

    if client.collections.exists("ParkingData"):
        parkingData = client.collections.get("ParkingData")
    else:
        parkingData = client.collections.create(
            name="ParkingData",
            vector_config=Configure.Vectors.text2vec_ollama(  
                api_endpoint="http://host.docker.internal:11434",
                model="nomic-embed-text",  
            ),   
        )

    if len(parkingData) > 0:
        print("ParkingData collection already has data. Skipping ingestion.")
    else:
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)

        with open("src/database/parkingInfo.txt", "r") as file:
            text = file.read()
            chunks = text_splitter.split_text(text)
            parkingData = client.collections.use("ParkingData")
            with parkingData.batch.fixed_size(batch_size=10) as batch:
                for obj in chunks:
                    batch.add_object(
                        properties={
                            "text": obj,
                            "source" : "parkingInfo.txt",
                            "section": "pricing",
                        }
                    )
            print("Data has been ingested")
    client.close()

def removeData():
    client = weaviateClient().get_client()
    if client.collections.exists("ParkingData"):
        client.collections.delete("ParkingData")
        print("ParkingData collection has been removed.")
    else:
        print("ParkingData collection does not exist. No action taken.")
    client.close()

if __name__ == "__main__":
    removeData()
    ingest_data()

