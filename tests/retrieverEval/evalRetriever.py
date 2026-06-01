from src.database.weaviateClient import weaviateClient
import requests
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


def embed(text):
    response = requests.post(
        "http://localhost:11434/api/embeddings",
        json={
            "model": "nomic-embed-text",
            "prompt": text
        }
    )
    return np.array(response.json()["embedding"])


def similarity(a, b):
    return cosine_similarity(
        a.reshape(1, -1),
        b.reshape(1, -1)
    )[0][0]

def is_relevant_semantic(doc, relevant_list, threshold=0.75):
    doc_vec = embed(doc)

    for r in relevant_list:
        r_vec = embed(r)
        if similarity(doc_vec, r_vec) >= threshold:
            return True
    return False

def normalize(text):
    return (
        text.lower()
        .replace("₹", "")
        .replace("rupees", "")
        .replace(":", " ")
    )

def split_into_lines(doc):
    return [line.strip() for line in doc.split("\n") if line.strip()]

def is_relevant(doc, relevant_list, threshold=0.6):
    lines = split_into_lines(doc)

    for line in lines:
        norm_line = normalize(line)

        for r in relevant_list:
            norm_r = normalize(r)

            # 1. exact / substring match
            if norm_r in norm_line:
                return True

            # 2. semantic match
            sim = similarity(embed(norm_line), embed(norm_r))
            if sim >= threshold:
                return True

    return False

def evaluate_case(query, relevant, k=3):
    retrieved = weaviateClient().retrieveInfo(query)[:k]

    matched_relevant = set()
    matched_docs = 0

    # Track which relevant items are matched
    for r in relevant:
        r_vec = embed(r)

        for doc in retrieved:
            doc_vec = embed(doc)
            if similarity(doc_vec, r_vec) >= 0.75:
                matched_relevant.add(r)
                break  

    # Count how many retrieved docs are relevant
    for doc in retrieved:
        if is_relevant_semantic(doc, relevant):
            matched_docs += 1

    precision = matched_docs / len(retrieved) if retrieved else 0
    recall = len(matched_relevant) / len(relevant) if relevant else 0

    return precision, recall, retrieved

def evaluate_case(query, relevant, k=2):
    retrieved = weaviateClient().retrieveInfo(query)[:k]

    matched_relevant = set()
    matched_docs = 0

    # Recall: check which relevant items were found
    for r in relevant:
        for doc in retrieved:
            if is_relevant(doc, [r]):
                matched_relevant.add(r)
                break

    # Precision: check how many retrieved docs are relevant
    for doc in retrieved:
        if is_relevant(doc, relevant): 
            matched_docs += 1

    precision = matched_docs / len(retrieved) if retrieved else 0
    recall = len(matched_relevant) / len(relevant) if relevant else 0

    return precision, recall, retrieved



def test_retriever_semantic():
    test_cases = [
        {
            "query": "What is the hourly rate for four-wheelers?",
            "relevant": ["4-wheelers cost 30 rupees"]
        },
        {
            "query": "What is the reservation rate for Autorickshaws?",
            "relevant": ["Autorickshaws reservation is 35"]
        },
    ]

    total_precision = 0
    total_recall = 0

    for case in test_cases:
        precision, recall, retrieved = evaluate_case(
            case["query"],
            case["relevant"]
        )

        print("-" * 50)
        print("Query:", case["query"])
        print("Retrieved:", retrieved)
        print("Precision:", precision, "Recall:", recall)

        total_precision += precision
        total_recall += recall

    avg_precision = total_precision / len(test_cases)
    avg_recall = total_recall / len(test_cases)

    print("\nAVG Precision:", avg_precision)
    print("AVG Recall:", avg_recall)

    assert avg_recall >= 0.7
    assert avg_precision >= 0.5


if __name__ == '__main__':
        retrieved = weaviateClient().retrieveInfo(query="Contact Info")
        print('-' * 50)
        print(retrieved)
        print('-' * 50)

