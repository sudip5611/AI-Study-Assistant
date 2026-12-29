from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)


def evaluate_answer(question, expected_answer, generated_answer):

    prompt = f"""
    You are an evaluator for an AI study assistant.

    Evaluate the generated answer.

    Question: {question}

    Expected Answer: {expected_answer}

    Generated Answer: {generated_answer}

    Check:
    1. Is the answer factually correct?
    2. Does it contain the important information?
    3. Does it introduce any incorrect information?

    Return your evaluation in this exact format:

    VERDICT: PASS or FAIL
    REASON: A short explanation.
    """

    response = llm.invoke(prompt)

    return response.text.strip()