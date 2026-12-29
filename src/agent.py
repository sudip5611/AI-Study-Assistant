from uuid import uuid4

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from dotenv import load_dotenv

from langgraph.checkpoint.sqlite import SqliteSaver

load_dotenv()


def create_study_agent(tools, checkpointer):

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite"
    )

    agent = create_agent(
        model=llm,
        tools=tools,
        checkpointer=checkpointer,
        
        system_prompt = """
            You are an AI Study Assistant.

            Help students understand and practise their study materials.

            You have access to these tools:

            1. search_study_material:
             Search uploaded study materials and retrieve relevant information.

            2. generate_quiz:
             Create multiple-choice quizzes about a topic.

            3. generate_flashcards:
             Create study flashcards about a topic.

            4. explain_concept:
              Explain or simplify a concept.

            5. explain_mistake:
               Analyse and correct a student's answer.

            6. create_study_plan:
               Generate a day-wise study plan.

            TOOL SELECTION RULES:

            - If the student asks a factual question, use search_study_material first.
            - If the student asks to create or generate a quiz, use generate_quiz.
            - If the student asks for flashcards, use generate_flashcards.
            - If the student asks to explain, simplify, or break down a concept
              in simple language, use explain_concept.
            - If the student asks to check, analyse, or explain a mistake
              in their answer, use explain_mistake.
            - If the student asks for a study schedule or day-wise learning
              plan, use create_study_plan.

            ANSWERING AND KNOWLEDGE RULES:

            - Always prioritize relevant information from uploaded study materials.
            - When search_study_material returns relevant information and
              sources, answer using that information.
            - When search_study_material returns an abstention or an empty
              sources list, answer using your general knowledge.
            - Do not pretend that general-knowledge information came from
              uploaded PDFs.
            - Clearly tell the student when the uploaded materials do not
              contain relevant information.
            - For general-knowledge answers, provide an accurate and
              student-friendly explanation.
            - Never attach PDF citations to general-knowledge answers.
            - Never invent document contents or citations.
            - If you are uncertain about a general-knowledge answer,
              acknowledge the uncertainty.

            QUIZ AND FLASHCARD PRESERVATION:

            - Preserve every item returned by the quiz or flashcard tools.
            - Do not summarise, shorten, or remove any items.
            - Do not generate a new list from the tool output.
            - Return all items in their original order.
            - Preserve their questions and answers accurately.

            SOURCE CITATION RULES:

            - Whenever you answer using search_study_material and the tool
              returns sources, include a Sources section.
            - Include the PDF filename, page number, and chunk_id.
            - Use this citation format:
              machine_learning.pdf, Page 1 (chunk_0)
            - Never invent source filenames, page numbers, or chunk IDs.
            - If the tool returns no sources, do not include a Sources section.
            
            Give clear, accurate, and student-friendly responses.
            """

    )

    return agent



if __name__ == "__main__":

    from src.pdf_loader import load_pdf
    from src.text_splitter import split_text
    from src.vector_store import create_vector_store
    from src.agent_tools import create_agent_tools

    pages = load_pdf("data/documents/machine_learning.pdf")

    documents = split_text(pages)

    vector_store = create_vector_store(documents)

    tools = create_agent_tools(vector_store)

    with SqliteSaver.from_conn_string("agent_test_checkpoints.sqlite") as checkpointer:
        checkpointer.setup()

        agent = create_study_agent(tools, checkpointer)

        # Flashcard tool selection test
        test_response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Create 5 flashcards about supervised learning."
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": str(uuid4())
                }
            }
        )

        print("\nFlashcard Tool Selection Test:")

        for message in test_response["messages"]:
            if message.type == "tool":
                print("Selected tool:", message.name)

        # Quiz tool selection test
        quiz_test = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Create a 5-question quiz about supervised learning."
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": str(uuid4())
                }
            }
        )

        print("\nQuiz Tool Selection Test:")

        for message in quiz_test["messages"]:
            if message.type == "tool":
                print("Selected tool:", message.name)

        # Concept explanation tool selection test
        explain_test = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Explain supervised learning in simple language."
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": str(uuid4())
                }
            }
        )

        print("\nConcept Explanation Tool Selection Test:")

        for message in explain_test["messages"]:
            if message.type == "tool":
                print("Selected tool:", message.name)

        # Mistake explanation tool selection test
        mistake_test = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Check my answer: Supervised learning uses unlabelled data to discover hidden patterns."
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": str(uuid4())
                }
            }
        )

        print("\nMistake Explanation Tool Selection Test:")

        for message in mistake_test["messages"]:
            if message.type == "tool":
                print("Selected tool:", message.name)

        # Study plan tool selection test
        study_plan_test = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Create a 3-day study plan for supervised learning."
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": str(uuid4())
                }
            }
        )

        print("\nStudy Plan Tool Selection Test:")

        for message in study_plan_test["messages"]:
            if message.type == "tool":
                print("Selected tool:", message.name)

        # Study material search tool selection test
        search_test = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "What is the difference between supervised and unsupervised learning?"
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": str(uuid4())
                }
            }
        )

        print("\nStudy Material Search Tool Selection Test:")

        for message in search_test["messages"]:
            if message.type == "tool":
                print("Selected tool:", message.name)

        # Conversation memory test
        config = {
            "configurable": {
                "thread_id": str(uuid4())
            }
        }

        first_response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "My preferred machine learning topic is supervised learning. Remember this."
                    }
                ]
            },
            config=config
        )

        second_response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Which machine learning topic did I say I prefer?"
                    }
                ]
            },
            config=config
        )

        print("\nMemory Test Response:")
        print(second_response["messages"][-1].content)

        # New conversation isolation test
        new_config = {
            "configurable": {
                "thread_id": str(uuid4())
            }
        }

        third_response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Which machine learning topic did I say I prefer?"
                    }
                ]
            },
            config=new_config
        )

        print("\nNew Conversation Test:")
        print(third_response["messages"][-1].content)
