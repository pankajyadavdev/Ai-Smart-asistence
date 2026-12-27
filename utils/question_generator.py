import re
import json
import requests
import streamlit as st
OLLAMA_URL = "https://ollama.com/api/generate"
MODEL_NAME = "gemma4:cloud"


def generate_questions(
    context,
    num_questions=5,
    difficulty="Medium",
    question_type="MCQ",
):

    if not context or not context.strip():
        raise ValueError(
            "No study material was provided."
        )

    prompt = f"""
You are a college exam question generator.

Create exactly {num_questions} questions.

Difficulty: {difficulty}
Question type: {question_type}

Use ONLY the study material below.

Do not invent information.

Return ONLY a JSON array.
Do not use markdown.
Do not write anything before or after the JSON.

For MCQ, use this format:

[
  {{
    "question": "Question text",
    "options": [
      "Option A",
      "Option B",
      "Option C",
      "Option D"
    ],
    "answer": "Option A",
    "explanation": "Short explanation"
  }}
]

For non-MCQ questions, use:

[
  {{
    "question": "Question text",
    "answer": "Correct answer",
    "explanation": "Short explanation"
  }}
]

STUDY MATERIAL:

{context}
"""

    try:

        response = requests.post(
            OLLAMA_URL,
            headers={"authorization":" Bearer "+st.secrets["OLLAMA_API_KEY"]},
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
            },
            timeout=180,
        )

        response.raise_for_status()

    except requests.exceptions.ConnectionError:

        raise RuntimeError(
            "Cannot connect to Ollama. "
            "Make sure Ollama is running."
        )

    except requests.exceptions.Timeout:

        raise RuntimeError(
            "Ollama request timed out."
        )

    except requests.exceptions.RequestException as error:

        raise RuntimeError(
            f"Ollama request failed: {error}"
        )

    result = response.json()

    if "error" in result:

        raise RuntimeError(
            f"Ollama error: {result['error']}"
        )

    raw = result.get(
        "response",
        ""
    ).strip()

    if not raw:

        raise ValueError(
            "Ollama returned an empty response."
        )

    questions = parse_questions(raw)

    if not questions:

        raise ValueError(
            "Ollama returned a response, "
            "but it could not be converted "
            "into questions.\n\n"
            f"Raw response:\n{raw}"
        )

    return questions[:num_questions]


def parse_questions(text):

    text = text.strip()

    # Remove markdown fences
    text = re.sub(
        r"```json\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )

    text = re.sub(
        r"```\s*",
        "",
        text,
    )

    text = text.strip()

    # Find JSON array
    start = text.find("[")
    end = text.rfind("]")

    if start == -1 or end == -1:
        return []

    json_text = text[
        start:end + 1
    ]

    try:

        data = json.loads(
            json_text
        )

    except json.JSONDecodeError:

        # Try repairing common trailing commas
        json_text = re.sub(
            r",\s*([}\]])",
            r"\1",
            json_text,
        )

        try:

            data = json.loads(
                json_text
            )

        except json.JSONDecodeError:

            return []

    if not isinstance(data, list):
        return []

    return clean_questions(data)


def clean_questions(data):

    questions = []

    for item in data:

        if not isinstance(
            item,
            dict
        ):
            continue

        question = str(
            item.get(
                "question",
                ""
            )
        ).strip()

        answer = str(
            item.get(
                "answer",
                ""
            )
        ).strip()

        if not question or not answer:
            continue

        options = item.get(
            "options",
            []
        )

        if not isinstance(
            options,
            list
        ):
            options = []

        options = [
            str(option).strip()
            for option in options
            if str(option).strip()
        ]

        # MCQ validation
        if options and len(options) < 2:
            options = []

        questions.append(
            {
                "question": question,
                "options": options,
                "answer": answer,
                "explanation": str(
                    item.get(
                        "explanation",
                        ""
                    )
                ).strip(),
            }
        )

    return questions
