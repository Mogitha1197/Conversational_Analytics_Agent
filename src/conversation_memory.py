#Stores previous interactions so that AI understands follow-up questions.

class ConversationMemory:

    def __init__(self, max_turns=5):
        #Stores upto 5 recent conversations
        self.history = []
        self.max_turns = max_turns

    def add_turn(self, question, sql, explanation):
        turn = {
            "question": question,
            "sql": sql,
            "explanation": explanation
        }

        self.history.append(turn)

        # Keep only the most recent conversations
        self.history = self.history[-self.max_turns:]

    def get_history(self):
        return self.history

    def clear(self):
        self.history = []
