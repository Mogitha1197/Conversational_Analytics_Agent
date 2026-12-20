# Controls the complete analytics workflow that connects all your backend components.

from nl_to_sql import generate_sql
from sql_guardrails import validate_sql
from query_executor import execute_query
from conversation_memory import ConversationMemory


def run_analytics(user_question, memory):

    print("\nGenerating SQL using Groq...")

    # Get previous conversation
    history = memory.get_history()

    # Generate SQL with conversation context
    ai_result = generate_sql(user_question, history)

    generated_sql = ai_result["sql"]

    if not generated_sql.strip():
        return {
            "success": False,
            "message": "This question cannot be answered reliably using the available database and conversation context.",
            "sql": "",
            "explanation": ai_result["explanation"],
            "assumptions": ai_result["assumptions"],
            "columns": [],
            "rows": [],
            "row_count": 0
        }

    print("SQL generated successfully.")

    # Validate SQL
    print("\nValidating SQL...")

    is_valid, message, safe_sql = validate_sql(generated_sql)

    if not is_valid:
        return {
            "success": False,
            "message": f"SQL rejected: {message}",
            "sql": generated_sql,
            "explanation": ai_result["explanation"],
            "assumptions": ai_result["assumptions"],
            "columns": [],
            "rows": [],
            "row_count": 0
        }

    print("SQL passed guardrails.")

    # Execute SQL
    print("\nExecuting SQL...")

    execution_result = execute_query(safe_sql)

    # Store only successful interactions
    if execution_result["success"]:
        memory.add_turn(
            question=user_question,
            sql=safe_sql,
            explanation=ai_result["explanation"]
        )

    return {
        "success": execution_result["success"],
        "message": execution_result["message"],
        "sql": safe_sql,
        "explanation": ai_result["explanation"],
        "assumptions": ai_result["assumptions"],
        "columns": execution_result["columns"],
        "rows": execution_result["rows"],
        "row_count": execution_result.get("row_count", 0)
    }


if __name__ == "__main__":

    # Create conversation memory
    memory = ConversationMemory(max_turns=5)

    print("CONVERSATIONAL ANALYTICS AGENT")
    print("Type 'exit' to stop.")
    print("Type 'clear' to clear conversation history.")

    while True:

        question = input("\nAsk your analytics question: ").strip()

        if question.lower() == "exit":
            print("\nConversation ended.")
            break

        if question.lower() == "clear":
            memory.clear()
            print("\nConversation history cleared.")
            continue

        if not question:
            print("Please enter a question.")
            continue

        try:
            result = run_analytics(question, memory)

            print("\n ANALYTICS RESULT ")

            print("\nStatus:")
            print(result["success"])

            print("\nMessage:")
            print(result["message"])

            print("\nGenerated SQL:")
            print(result["sql"])

            print("\nExplanation:")
            print(result["explanation"])

            print("\nAssumptions:")
            for assumption in result["assumptions"]:
                print("-", assumption)

            print("\nColumns:")
            print(result["columns"])

            print("\nResults:")
            for row in result["rows"]:
                print(row)

            print("\nTotal rows:", result["row_count"])

        except Exception as error:
            print("\nPipeline Error:", error)
