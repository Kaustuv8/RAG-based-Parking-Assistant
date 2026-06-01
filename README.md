## Changes made from stage 2
### Database changes 

- Reservation table changed to have an auto incremented ID as a primary key, instead of the aadahr. This is to facilitate mulitple reservations by the same aadhar.
- Car plate number has been added to the sqlDB. Respective changes have been made. 
- validationNode has been updated to validate whether the plate is according to Indian license plate number. 
- sqlDB class has been updated so that every method forms its own connection and cursor, and the corresponding connection is closed. This is done to ensure that
  connection does not leak. 
- New method has been added that picks an empty parking lot and sends it to the reservationResultNode.

### Admin changes

- Admin server, upon successful submission of data, now inserts the data into the reservations table. 

### Cancellation Functionality 

- Users can now cancel a reservation by providing matching aaddhar and reservation id. 

- Chatbot now ensures that the id of the reservation is returned to the user for future use. 

- cancellationNode has been added to the graph to facilitate this functionality.
## Introduction

The given project uses langgraph, langchain and langsmith in order to create RAG-based architecture that access two types of data: One from a sqlite database and one from a text file. The former contains dynamic data regarding reservation and parking lot while the latter contains static data. The static data consists of generic information such as price, contact information, parking space and so on. 

The project uses the following techstack:

- Langchain
- Langgraph
- Langsmith
- Sqlite for dynamic data
- Weaviate for static data
- FastAPI

## Setup 

0. Download the files and insert them into a folder. 

1. Make a .env file in the project root and insert the following values:

- GROQ_API_KEY

- WEAVIATE_URL

- WEAVIATE_API_KEY

- LANGSMITH_API_KEY

- LANGSMITH_TRACING

2. Run a docker instance on your local setup.

3. In the terminal, in the project root folder, type ```docker-compose up```

4. In a seperate terminal tab, create a virtual environment: 
  - In the cmd, type ```source venv/bin/activate```
  - Install the required packages: ```pip install -r requirements.txt```

5. Enter the command ```langgraph dev```

6. In a seperate terminal tab, activate the virtual environment as shown in the previous step. 

7. Run the command: ```uvicorn src.admin.adminServer:app --reload --port 8001```

8. Make a reservation in the chat menu. 

9. Upon receiving a message, in the running adminServer, write yes/or or approve/reject for the newly received request. 

10. The changes will be refelcted accordingly in the chat menu.



## Project Strucuture

project_root/

│

├── src/

│   │
│   ├── admin/
│   │   ├── __pycache__/

│   │   └── adminServer.py

│   ├── agent/

│   │   ├── __pycache__/

│   │   └── graph.py

│   │   └── adminAgent.py

│   │
│   ├── database/

│   │   ├── __pycache__/

│   │   ├── dataInitializer/

│   │   │   └── staticDataIngestion.py

│   │   ├── parkingInfo.txt

│   │   ├── sqlDB.py

│   │   └── weaviateClient.py

│   │
│   ├── initializeAgents/

│   │   ├── __pycache__/

│   │   └── initializeAgent.py

│   │
│   ├── inputSchemas/

│   │   ├── __pycache__/

│   │   ├── confirmationSchema.py

│   │   ├── queryClassification.py

│   │   └── reservationSchema.py

│   │
│   ├── memory/

│   │   ├── __pycache__/

│   │   └── agentState.py

│   │
│   ├── model/

│   │   ├── __pycache__/

│   │   └── model.py
│   │
│   ├── node/

│   │   ├── __pycache__/
│   │   ├── reservationSubNodes/

│   │   │   └── humanEscalation.py

│   │   │   └── wait.py

│   │   ├── reservationSubNodes/

│   │   │   └── checkForPendingRequest.py

│   │   │   └── infoExtractor.py

│   │   │   └── reservationResultNode.py

│   │   │   └── validateNode.py

│   │   ├── parkingQuery.py

│   │   └── routerNode.py

│   │
│   └── tools/

│       ├── __pycache__/

│       ├── parkingInfoTool.py

│       └── reservationInfoTool.py
│
├── static/

│
├── tests/

│   │
│   ├── __pycache__/

│   │
│   ├── integration_tests/

│   │   ├── __pycache__/

│   │   ├── modelTesting/

│   │   ├── __init__.py

│   │   └── test_graph.py
│   │
│   ├── retrieverEval/

│   │   ├── __pycache__/

│   │   └── evalRetriever.py
│   │
│   ├── unit_tests/

│   │   ├── __pycache__/

│   │   ├── __init__.py

│   │   ├── sqlDBtest.py

│   │   └── weaviateTest.py

│   │
│   └── conftest.py

│
└── requirements.txt

## Langgraph Flowchart

!["langgraph Flow Chat"](screenshots/langgraphFlowChart.png)

## Database

### Static data

The static data consists of a parkingInfo.txt text file. 
This data is loaded to the weaviate client. 
Embedding is done via the nomic-embed-text model.

Langchain's RecursiveTextSplitter is used to enable chunking. 

!['Running weaviate client'](screenshots/dockerImage.png)

### Dynamic Data

Data is stored in parking.db via sqlite.
Consists of two tables with the following schema:


- parking_spots (
                id INTEGER PRIMARY KEY,
                location TEXT NOT NULL,
                is_reserved BOOLEAN NOT NULL
              )

- reservations (
                id INT PRIMARY KEY AUTOINCREMENT,
                aadhar_id BIGINT,
                spot_id INTEGER NOT NULL,
                reservation_time TEXT NOT NULL,
                approval_time TEXT,
                vehicle_type TEXT,
                vehicle_number TEXT,
                FOREIGN KEY (spot_id) REFERENCES parking_spots (id)
            )

- approvals (
                request_id INTEGER PRIMARY KEY,
                aadhar_id BIGINT,
                request_time TEXT,
                vehicle_type TEXT,
                vehicle_number TEXT,
                status TEXT,
                approval_time TEXT
            )

## Model

The given project uses Groq's AI Model. Specifically, the qwen3-32b model is used. 

## Memory

The schema provided by the MessagesState by langgraph is further extended by the project. During the langgraph execution, the state is handled by the AgentState module defined in memory.agentState file. 

```
from langgraph.graph import MessagesState
from typing_extensions import TypedDict, Annotated
from typing import Literal, Optional
class AgentState(MessagesState):
    """State for the agent.

    Extend MessagesState to include additional fields as needed.
    """
    aadhar: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    vehicle: Optional[str] = None
    # Validation
    errors: dict = {}

    # Control flow
    awaiting_field: list[str] = None
    started: bool = False
```

Messages are appended to the messages key provided by the MessagesState base schema. 

The awaiting_field tracks the number of fields that the chatbot is looking out for. If there are any awaiting fields, the chatbot will ask for the same. 
Aadhar, date, time, vehicle and request_status keeps track of the current request. Upon a failed reservation attempt due to erroneous data, the state will maintain the data that has been entered. 


## Agent and Tool

In the initializeAgents.intializeAgent.py file, the intialize_agent method is defined. This method returns a dictionary consisting of two keys:
  - parkingAssistant: Returns an agent binded with two tools described further in the document. 
  - baseMode: A Base LLM which provides structured output for the routerNode.

The parkingAssistant is equpped with the following tools as defined in the tools folder:
- parkingInfoTool.py: Has parkingGeneralInfo Tool:      Fetches general parking information. Use for when asked general question about the parking lot.

- reservationInfoTool.py: Consists of the following tools
  - parkingInfo: Fetches parking information from the SQL database. Covers the number of free parking spaces, and whether they are reserved or not. Good for if user specifically asks about the free or reserved parking lot.
  - reservationInfo: Fetches reservation information from the SQL database.


## Nodes

### routerNode 

Uses a base model to classifies the intent of the user prompt. 
If there is an awaiting field, it routes the flow to infoExtraction Node. If not, if the intent is for reservation, then the contorl is routed to __end__. The next execution goes to infoExtractionNode. If the intent is anything else, the request is handled by parkignNode.

### parkingNode

Consists of the LLM agent with a RAG based architecture to inform the user's request. 

### infoExtractor

This node assumes that the user prompt consists of the following: aadhar id, date and time of reservation and the vehicle type. Extracts the information in a structured form, and routes the data to the validator. 

### validatorNode

Validates the given user data. Upon any erorrs, asks the user to input the required data again, along with the error. 

### humanEscalationNode

Escalates the request to the human admin. This is done via posting the information with the help of requests to the locally run admin server.

### waitNode

Puts the execution to sleep until the particular request is accepted by the admin.

### checkForEmptyParkingLot

This node checks whether empty parking lots are available in the table. If no parking spot is available to be booked, it responds accordingly. 

### reservationResultNode

Inserts the reservation request to the approval table along with all the data stored in the state thus far.

### cancellationNode

Invokes base Groq model to extract the following information:
 - reservation id
 - aadhar number

Upon receiving null, the node sends the appropriate message back. 
If the results are valid, the database is called and the reservation is removed. 

## Sample working of the application.

Running langgraph server

![running Langgraph server](screenshots/runningServer.png)

Standard Greeting:
![Greeting the user](screenshots/responseToHello.png)

When asked about parking:
![](screenshots/replyWhenAskedAboutParking.png)

When asked irrelevant questions:
![](screenshots/irrelevant.png)
Asking for a reservation:
![](screenshots/reservationRequest.png)
Successful reservation:
![](screenshots/successfulReservation\.png)
Failed Reservation (if the aadhar already has pending requests)
![](screenshots/pendingRequest.png)
Invalid data error:
![](screenshots/wrongData.png)

Execution awaiting admin approval:
![](screenshots/executionAwaitsAdmin.png)

Admin Server Running:

![](screenshots/adminServerRunning.png)

New request in the admin server:

![](screenshots/adminConsole.png)

Posting admin approval:

![](screenshots/postingAdminApproval.png)

Successful Request:

![](screenshots/successful_reservation.png)

Rejected Request: 

![](screenshots/rejectedRequests.png)

removal of Reservation:

![](screenshots/removalOfReservation.png)

