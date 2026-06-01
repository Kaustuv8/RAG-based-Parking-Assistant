from src.initializeAgents.initializeAgent import initialize_agents, initialize_evaluator
from langchain.messages import HumanMessage, SystemMessage
import pprint
import requests
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from langchain_core.output_parsers import JsonOutputParser
import re

agents = initialize_agents()
parkingAssistant = agents["parkingAssistant"]


def embed(text):
    response = requests.post(
        "http://localhost:11434/api/embeddings",
        json={
            "model": "nomic-embed-text",
            "prompt": text
        }
    )
    return response.json()["embedding"]

def test_parking_name_semantics():
    
    human_messages = [
        "What is the name of your parking lot?",
    ]

    expected_response = [
        "The name of the parking lot is Generic Parking Lot",
    ]

    for idx,msg in enumerate(human_messages):
        result = parkingAssistant.invoke(
            {"messages" : [
                HumanMessage(content=msg)
            ]}
        )
        agent_response = result["messages"][-1].content
        print(agent_response)
        expected = expected_response[idx]
        vec1 = np.array(embed(expected)).reshape(1,-1)
        vec2 = np.array(embed(agent_response)).reshape(1,-1)
        similarity_score = cosine_similarity(vec1, vec2)[0][0]
        assert similarity_score > 0.7


def test_parking_name_facts():
    human_messages = [
        "What is the name of your parking lot?",
        "What is the hourly rate for four-wheelers?",
        "What is the hourly rate for two-wheelers?",
        "What is the hourly rate for Autorickshaws?",
        "What is the reservation hourly rate for Autorickshaws?",
        "What is the reservation hourly rate for four-wheelers?",
        "What is the reservation hourly rate for two-wheelers?",
    ]

    expected_response = [
        "name: generic parking lot",
        "rate: 30",
        "rate: 20",
        "rate: 25",
        "reservation rate: 35",
        "reservation rate: 40",
        "reservation rate: 30",
    ]
    for idx, msg in enumerate(human_messages):
        result = parkingAssistant.invoke(
            {"messages" : [
                SystemMessage(content="""
                            Reply only in the following format:
                            Name: <parking name>
                            if the name of the parking lot is ABC parking, your reply should be:
                            Name: ABC Parking Lot

                            If asked about price, and the price is related to non-reservation, the answer should be like this
                            Rate: 30

                            if asked about reservation price, the answer should be in the following formart

                            Reservation Rate: 30
                            Nothing more, nothing less. 
                            """),
                HumanMessage(content=msg)
            ]}
        )
        assert expected_response[idx] in result["messages"][-1].content.lower().strip()


def createEvaluatorPrompt(expected_answer: str, actual_answer: str) -> str:
    return f"""
    Evaluate the similarities of these prompts and rate from 0 to 10 with reasoning.
    Expected answer: {expected_answer},
    Actual answer: {actual_answer}    
    Return the answer as JSON object with three keys: index, score and reasoning.
    Example Output: 
        index: 1
        score: 9
        reasoning: "The prompt output matches the text because so so and so..."
"""

def test_with_evaluator_llm():
    pass
    """
    TODO:
        Make an evaluator LLM to check whether the answers match. The LLM should just answer Yes or No. 
    """
    evaluator = initialize_evaluator()

    human_messages = [
        "What is the name of the parking lot?",
        "What is the hourly rate for four-wheelers?",
        "What is the hourly rate for two-wheelers?",
        "What is the hourly rate for Autorickshaws?",
        "What is the reservation hourly rate for Autorickshaws?",
        "What is the reservation hourly rate for four-wheelers?",
        "What is the reservation hourly rate for two-wheelers?",
        "What is the reservation process?"
    ]

    expected_response = [
        "The name of the parking lot is Generic parking lot",
        "Rate for four-wheelers in 30",
        "Rate for two wheelers in 20",
        "Rate for Autorickshaws is 25",
        "Reservation rate for Autorickshaws is 35",
        "Reservation rate for four-wheelers is 40",
        "Reservation rate for two-wheelers is 30",
        """
        Booking Process:

        -> In the chatbot window, tell the chatbot you want a reservation.
        -> Input the date you want to reserve your parking space and the end duration.
        -> If space is available, the bot will ask further information.
        -> Enter your aadhar number, type of vehicle, date and time you want to reserve your spot.
        -> The reservation will be affirmed by an administrator. Please wait for sometime.
        -> After receiving confirmation, the reservation would be confirmed. 
        """
    ]
    for idx, msg in enumerate(human_messages):
        response = parkingAssistant.invoke(
            {"messages" : [HumanMessage(msg)]}
        )
        response = response["messages"][-1].content
        evaluator_response = evaluator.invoke(
            {"messages" : [
                HumanMessage(createEvaluatorPrompt(expected_response[idx], response))
            ]}
        )
        json_match = re.search(r'\{.*\}', evaluator_response["messages"][-1].content, re.DOTALL)
        if json_match:
            json_string = json_match.group(0)
            parser = JsonOutputParser()
            parsed_output = parser.parse(json_string)
            score = float(parsed_output['score'])
            assert score > 7
            print("Parsed JSON Output:\n", parsed_output)
        else:
            raise AssertionError("JSON Object not found.")
    


