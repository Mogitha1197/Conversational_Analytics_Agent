#Converts a user's natural-language question into an SQL query using the Groq API.

import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import streamlit as st

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    try:
        GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
    except Exception:
        GROQ_API_KEY = None

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not configured")

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
client = Groq(api_key=GROQ_API_KEY)


# Load database schema
SCHEMA_PATH = BASE_DIR / "database" / "schema.json"

with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
    DATABASE_SCHEMA = json.load(file)


BUSINESS_RULES = """
1. Product revenue = SUM(order_items.price).
2. Revenue including freight = SUM(order_items.price + order_items.freight_value).
3. Total orders = COUNT(DISTINCT orders.order_id).
4. Average order value = total product revenue / number of distinct orders.
5. Average review score = AVG(reviews.review_score).

SQL RULES:
- Generate valid SQLite SQL.
- Generate SELECT queries only.
- Never use SELECT *.
- Use only tables and columns in the supplied schema.
- Use correct JOIN conditions.
- Use LIMIT for detail queries.
- Do not generate INSERT, UPDATE, DELETE, DROP or other modification queries.
- If the question cannot be answered using the database, return an empty SQL string.
"""


def generate_sql(user_question, conversation_history=None):

    if conversation_history is None:
        conversation_history = []

    # Format previous conversations
    history_text = ""

    for index, turn in enumerate(conversation_history, start=1):
        history_text += f"""

Previous interaction {index}:
Question: {turn['question']}
SQL: {turn['sql']}
Explanation: {turn['explanation']}
"""

    if not history_text:
        history_text = "No previous conversation."

    prompt = f"""
You are an expert Text-to-SQL assistant.

DATABASE SCHEMA:
{json.dumps(DATABASE_SCHEMA, indent=2)}

BUSINESS RULES:
{BUSINESS_RULES}

PREVIOUS CONVERSATION:
{history_text}

CURRENT USER QUESTION:
{user_question}

IMPORTANT CONVERSATION RULES:
1. Understand the current question using the previous conversation.
2. If the user asks a follow-up, use the previous question and SQL as context.
3. Modify the previous SQL when the follow-up changes a filter, limit,
   sorting order, grouping or other condition.
4. Do not blindly repeat the previous SQL.
5. If the current question is independent, answer it independently.
6. Never invent tables, columns or business facts.
7. If the follow-up is too ambiguous to answer reliably, return empty SQL.

Return ONLY valid JSON in this format:

{{
    "sql": "SQL query here",
    "explanation": "Short explanation",
    "assumptions": ["Assumption 1"]
}}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a precise Text-to-SQL assistant. Follow the output format exactly."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1,
        max_completion_tokens=2000,
        response_format={"type": "json_object"}
    )

    response_text = response.choices[0].message.content

    result = json.loads(response_text)

    sql = result.get("sql", "")
    explanation = result.get("explanation", "")
    assumptions = result.get("assumptions", [])

    if not isinstance(sql, str):
        sql = ""

    if not isinstance(assumptions, list):
        assumptions = [str(assumptions)]

    assumptions = [
        str(item) for item in assumptions
        if item is not None
    ]

    return {
        "sql": sql.strip(),
        "explanation": str(explanation),
        "assumptions": assumptions
    }


if __name__ == "__main__":

    question = input("Ask your analytics question: ")

    result = generate_sql(question)

    print("\nGenerated SQL:")
    print(result["sql"])

    print("\nExplanation:")
    print(result["explanation"])

    print("\nAssumptions:")
    for item in result["assumptions"]:
        print("-", item)
