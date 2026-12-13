import time
from dotenv import load_dotenv
from google import genai
from engine import explain_drop

load_dotenv()

MODEL = "gemini-3.7-flash"
client = genai.Client()


def ask_llm(prompt):
    for attempt in range(4):
        try:
            response = client.models.generate_content(model=MODEL, contents=prompt)
            return response.text.strip()
        except Exception as e:
            if attempt == 3:
                raise
            print("Server busy, trying again...")
            time.sleep(5)


def answer(question):
    # Job 1: the LLM understands the question
    prompt = f"""The database has monthly sales data from 2026-01 to 2026-06.
Question: {question}
Which month is the user asking about, and which month comes just before it?
Reply with only two values in this format: 2026-03,2026-02"""
    reply = ask_llm(prompt)
    month, prev_month = [x.strip() for x in reply.split(",")]

    # Your engine finds the facts from the database
    facts = explain_drop(month, prev_month)

    # Job 2: the LLM explains the facts
    prompt2 = f"""You are a business analyst. Using ONLY the facts below,
explain in 3-4 simple sentences for a business manager.
Do not invent any numbers.
Write customer ids as "Customer 1 and Customer 2" instead of a list.
Start with the main cause, and use short, clear sentences.
Question: {question}
Facts:
{facts}"""
    return ask_llm(prompt2)


if __name__ == "__main__":
    question = input("Ask a business question: ")
    print(answer(question))