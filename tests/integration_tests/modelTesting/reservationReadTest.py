from src.model.model import get_model
from src.initializeAgents.initializeAgent import initialize_agents, initialize_evaluator
from langchain.messages import HumanMessage, SystemMessage
import re
import json
from langchain_core.output_parsers import JsonOutputParser

parkingAssistant = initialize_agents()["parkingAssistant"]
evaluator = initialize_evaluator()

def evaluatorPrompt(expected_answer: str, actual_answer: str) -> str:
    return f"""
    Check whether the required information is covered by the LLM Answer. Score from a range of 0 to 10  -- 0 being bad, incorrect or not relevant while 10 is accurate and relevant -- on whether the information
    provided in correct. Do not penalise any extra information if it is related to the query. 
    LLM Answer: {actual_answer},
    Expected Information: {expected_answer}
    Return the answer as a JSON object with two keys: score and reasoning. The answer should look like this:
    {{
        "score": 9,
        "reasoning": "The answer is valid because so, so and so..."
    }}
"""

def jsonMatch(query: str):
    json_match = re.search(r'\{.*\}', query, re.DOTALL)
    return json_match

def score(query: str):
    json_match = jsonMatch(query)
    if(json_match):
        json_string = json_match.group(0)
        parser = JsonOutputParser()
        parsed_output = parser.parse(json_string)
        score = float(parsed_output['score'])
        return score
    else:
        raise AssertionError("JSON Format Not Found")

def test_parking_information_accuracy():
    humanPrompt = [
        "What are the parking spots that are not reserved?",
        "What are the names of the reserved parking spots?",        
    ]

    expectedAnswer = [
        "Parking spot 3 is the only available parking lot.",
        "Parking lot 1,2 and 4 are booked"
    ]

    for idx, mssg in enumerate(humanPrompt):
        response = parkingAssistant.invoke(
            {
                "messages" : [HumanMessage(mssg)]
            }
        )
        response = response["messages"][-1].content
        evaluator_response = evaluator.invoke(
            {
                "messages": [
                    HumanMessage(evaluatorPrompt(expectedAnswer[idx], response)),
                ]
            }
        )
        sc = score(evaluator_response["messages"][-1].content)
        assert sc > 7
        


def test_reservation_info():
    humanPrompt = [
        "What is the reservation details for the aadhar id: 123456789012",
        "What is the reservation details for id: 1949349139849"
    ]
    expectedAnswer = [
        "Reservation info: (123456789012, 3, '2024-01-01 10:00:00', '2024-01-01 19:00:00')",
        "No such reservation found."
    ]
    for idx, mssg in enumerate(humanPrompt):
        response = parkingAssistant.invoke(
            {
                "messages" : [HumanMessage(mssg)]
            }
        )
        response = response["messages"][-1].content
        evaluator_response = evaluator.invoke(
            {
                "messages": [
                    HumanMessage(evaluatorPrompt(expectedAnswer[idx], response)),
                ]
            }
        )
        sc = score(evaluator_response["messages"][-1].content)
        assert sc > 7

