import weaviate

class weaviateClient():

    def get_client(self):
        """Returns the Weaviate client instance."""
        return weaviate.connect_to_local(
        host="127.0.0.1",  # Use a string to specify the host
        port=8080,
        grpc_port=50051,
    )


    def retrieveInfo(self, query: str) -> str:
        client = self.get_client()
        if not client.collections.exists("ParkingData"):
            return []

        collection = client.collections.get("ParkingData")

        response = collection.query.near_text(
            query=query,
            limit=3
        )
        docs = []
        for obj in response.objects:
            props = obj.properties
            docs.append(props.get("text", ""))
        client.close()
        return docs
    

