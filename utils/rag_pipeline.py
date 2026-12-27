import requests
import streamlit as st
OLLAMA_URL = "https://ollama.com/api/generate"
MODEL_NAME = "gemma4:cloud"

def generate_answer(question, context):

    prompt = f"""
You are an AI College Assistant.

Answer the student's question using ONLY the information
provided in the document context.

Do not make up information.

If the answer is not present in the document, say:

"I could not find this information in the uploaded document."

DOCUMENT CONTEXT:
{context}

STUDENT QUESTION:
{question}

ANSWER:
"""

    data = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(
        OLLAMA_URL,
        headers={{""authorization : ""Bearer }+st.secrets [OLLAMA_API_KEY]},
        json=data,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    return result["response"]
