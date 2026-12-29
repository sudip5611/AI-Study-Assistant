import socket

_original_getaddrinfo = socket.getaddrinfo

def ipv4_getaddrinfo(*args, **kwargs):
    results = _original_getaddrinfo(*args, **kwargs)
    ipv4_results = [
        result for result in results
        if result[0] == socket.AF_INET
    ]
    return ipv4_results or results

socket.getaddrinfo = ipv4_getaddrinfo
from fastapi import FastAPI, UploadFile, File
from contextlib import asynccontextmanager
from pydantic import BaseModel, Field
from src.pdf_loader import load_pdf
from src.text_splitter import split_text
from src.vector_store import create_vector_store
from src.agent_tools import create_agent_tools
from src.agent import create_study_agent
from fastapi import HTTPException
import json
from langchain_core.messages import ToolMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from src.logger import setup_logger
import sqlite3
from datetime import datetime
import os
import hashlib
from langchain_chroma import Chroma
import ast
import uuid

logger = setup_logger()

def register_conversation(thread_id: str):

    conn = sqlite3.connect("conversations.db")

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            thread_id TEXT PRIMARY KEY,
            created_at TEXT,
            updated_at TEXT
        )
    """)

    current_time = datetime.now().isoformat()

    cursor.execute("""
        INSERT INTO conversations (thread_id, created_at, updated_at)
        VALUES (?, ?, ?)
        ON CONFLICT(thread_id)
        DO UPDATE SET updated_at = excluded.updated_at
    """, (thread_id, current_time, current_time))

    conn.commit()
    conn.close()


def register_document(filename, document_id, file_size, chunks_added):

    conn = sqlite3.connect("conversations.db")

    try:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                chunks_added INTEGER NOT NULL,
                uploaded_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            INSERT OR REPLACE INTO documents (
                document_id,
                filename,
                file_size,
                chunks_added,
                uploaded_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            document_id,
            filename,
            file_size,
            chunks_added,
            datetime.now().isoformat()
        ))

        conn.commit()

    finally:
        conn.close()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    thread_id: str = Field(default="default", min_length=1, max_length=100)


@asynccontextmanager
async def lifespan(app: FastAPI):

    global vector_store, agent

    import glob

    documents = []
    seen_documents = set()

    pdf_files = glob.glob(
        "data/documents/**/*.pdf",
        recursive=True
    )

    # Process original filenames before hash-named uploads
    pdf_files.sort(
        key=lambda path: (
            len(os.path.splitext(os.path.basename(path))[0]) == 64
        )
    )

    for pdf_path in pdf_files:

        # Calculate the PDF's content hash
        with open(pdf_path, "rb") as file:
            file_hash = hashlib.sha256(
                file.read()
            ).hexdigest()

        # Skip files whose contents have already been loaded
        if file_hash in seen_documents:
            logger.info(
                f"Skipping duplicate PDF: {pdf_path}"
            )
            continue

        seen_documents.add(file_hash)

        pages = load_pdf(pdf_path)

        if not pages:
            logger.warning(
                f"No extractable text found: {pdf_path}"
            )
            continue

        pdf_documents = split_text(pages)

        for doc in pdf_documents:
            doc.metadata["source"] = os.path.basename(pdf_path)
            doc.metadata["document_id"] = file_hash

        documents.extend(pdf_documents)

        logger.info(
            f"Loaded {len(pdf_documents)} chunks from {pdf_path}"
        )

    vector_store = create_vector_store(documents)

    tools = create_agent_tools(vector_store)

    with SqliteSaver.from_conn_string("checkpoints.sqlite") as checkpointer:

        checkpointer.setup()

        agent = create_study_agent(tools, checkpointer)

        logger.info(
            "AI Study Assistant initialized successfully."
        )

        yield

app = FastAPI(
    title="AI Study Assistant API",
    description="An agentic RAG-based learning platform",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
def home():
    return {
        "message": "AI Study Assistant API is running!",
        "status": "healthy"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AI Study Assistant"
    }

@app.post("/upload")
async def upload_documents(files: list[UploadFile] = File(...)):

    logger.info("Received PDF upload request.")

    upload_directory = "data/documents/uploads"
    os.makedirs(upload_directory, exist_ok=True)

    uploaded_files = []
    failed_files = []

    for file in files:

        try:
            filename = os.path.basename(file.filename or "")

            # Validate file extension
            if not filename.lower().endswith(".pdf"):
                failed_files.append({
                    "filename": filename,
                    "error": "Only PDF files are allowed."
                })
                continue

            # Read uploaded file
            content = await file.read()

            # Validate file size (20 MB maximum)
            if len(content) > 20 * 1024 * 1024:
                failed_files.append({
                    "filename": filename,
                    "error": "File exceeds the 20 MB limit."
                })
                continue

            if not content.startswith(b"%PDF-"):
                failed_files.append({
                    "filename": filename,
                    "error": "Invalid PDF file."
                })
                continue

            if not content:
                failed_files.append({
                    "filename": filename,
                    "error": "The uploaded file is empty."
                })
                continue

            # Generate a unique document ID from file content
            document_id = hashlib.sha256(content).hexdigest()

            # Save using the content hash to avoid filename collisions
            file_path = os.path.join(
                upload_directory,
                f"{document_id}.pdf"
            )

            with open(file_path, "wb") as pdf_file:
                pdf_file.write(content)

            # Extract PDF text
            pages = load_pdf(file_path)

            if not pages:
                os.remove(file_path)
                failed_files.append({
                    "filename": filename,
                    "error": "No extractable text found in this PDF."
                })
                continue

            # Split extracted text into chunks
            documents = split_text(pages)

            # Add source metadata
            for doc in documents:
                doc.metadata["source"] = filename
                doc.metadata["document_id"] = document_id

            # Generate unique IDs for each chunk
            ids = []

            for i, doc in enumerate(documents):

                unique_string = (
                    f"{document_id}_{i}_{doc.page_content}"
                )

                chunk_id = hashlib.sha256(
                    unique_string.encode("utf-8")
                ).hexdigest()

                ids.append(chunk_id)

            # Add documents to the existing vector store
            vector_store.add_documents(
                documents=documents,
                ids=ids
            )

            register_document(
                filename=filename,
                document_id=document_id,
                file_size=len(content),
                chunks_added=len(documents)
            )

            uploaded_files.append({
                "filename": filename,
                "chunks_added": len(documents)
            })

            logger.info(
                f"Successfully processed PDF: {filename}"
            )

        except Exception as e:

            logger.exception(
                f"Failed to process PDF: {file.filename}"
            )

            failed_files.append({
                "filename": file.filename,
                "error": str(e)
            })

        finally:
            await file.close()

    return {
        "message": "PDF upload processing completed.",
        "uploaded": uploaded_files,
        "failed": failed_files,
        "total_uploaded": len(uploaded_files),
        "total_failed": len(failed_files)
    }


@app.get("/documents")
def get_documents():

    conn = sqlite3.connect("conversations.db")

    try:

        conn.row_factory = sqlite3.Row

        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                chunks_added INTEGER NOT NULL,
                uploaded_at TEXT NOT NULL
            )
        """)

        cursor = conn.execute("""
            SELECT
                filename,
                document_id,
                file_size,
                chunks_added,
                uploaded_at
            FROM documents
            ORDER BY uploaded_at DESC
        """)

        documents = [
            dict(row) for row in cursor.fetchall()
        ]

        return {
            "total_documents": len(documents),
            "documents": documents
        }

    finally:
        conn.close()

@app.delete("/documents/{document_id}")
def delete_document(document_id: str):

    conn = sqlite3.connect("conversations.db")

    try:

        cursor = conn.execute(
            """
            SELECT filename
            FROM documents
            WHERE document_id = ?
            """,
            (document_id,)
        )

        document = cursor.fetchone()

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        # Remove document chunks from ChromaDB
        vector_store.delete(
            where={"document_id": document_id}
        )

        # Remove the PDF from disk
        file_path = os.path.join(
            "data/documents/uploads",
            f"{document_id}.pdf"
        )

        if os.path.exists(file_path):
            os.remove(file_path)

        # Remove the registry entry
        conn.execute(
            """
            DELETE FROM documents
            WHERE document_id = ?
            """,
            (document_id,)
        )

        conn.commit()

        logger.info(
            f"Successfully deleted document: {document[0]}"
        )

        return {
            "message": "Document deleted successfully.",
            "filename": document[0],
            "document_id": document_id
        }

    except HTTPException:
        raise

    except Exception as e:
        conn.rollback()
        logger.exception("Failed to delete document.")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while deleting the document."
        )

    finally:
        conn.close()

@app.get("/history/{thread_id}")
async def get_chat_history(thread_id: str):

    try:
        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        state = agent.get_state(config)

        messages = state.values.get("messages", [])

        history = []

        for message in messages:

            if message.type == "human":

                history.append({
                    "role": "user",
                    "content": message.content
                })

            elif message.type == "tool":

                history.append({
                    "role": "assistant",
                    "content": message.content
                })

            elif message.type == "ai" and message.content:

                history.append({
                    "role": "assistant",
                    "content": message.content
                })

        return {
            "thread_id": thread_id,
            "history": history
        }

    except Exception:

        logger.exception("Failed to retrieve chat history.")

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve chat history."
        )

@app.get("/conversations")
async def get_conversations():

    try:
        conn = sqlite3.connect("conversations.db")
        conn.row_factory = sqlite3.Row

        cursor = conn.cursor()

        cursor.execute("""
            SELECT thread_id, created_at, updated_at
            FROM conversations
            ORDER BY updated_at DESC
        """)

        conversations = [
            dict(row) for row in cursor.fetchall()
        ]

        conn.close()

        return {
            "conversations": conversations
        }

    except Exception:

        logger.exception("Failed to retrieve conversations.")

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve conversations."
        )

@app.post("/chat")
def chat(request: ChatRequest):
    logger.info("Received a chat request.")
    register_conversation(request.thread_id)

    try:
        response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": request.message
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": request.thread_id
                }
            }
        )

        answer_content = next(
            (
                message.content
                for message in reversed(response["messages"])
                if message.content
            ),
            ""
        )

        sources = []

        for message in response["messages"]:
            if isinstance(message, ToolMessage):
                try:
                    tool_result = json.loads(message.content)

                    if isinstance(tool_result, dict) and "sources" in tool_result:
                        sources = tool_result["sources"]

                except (json.JSONDecodeError, TypeError):
                    continue

        if isinstance(answer_content, list):
            answer = "\n".join(
                item["text"]
                for item in answer_content
                if isinstance(item, dict) and item.get("type") == "text"
            )
        else:
            answer = answer_content

        logger.info("Chat response generated successfully.")

        return {
            "answer": answer,
            "sources": sources
        }

    except Exception as e:
        logger.exception("Error occurred while processing a chat request.")

        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing your request: {str(e)}"
        )

class QuizRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=200)
    thread_id: str = Field(default="default", min_length=1, max_length=100)



@app.post("/quiz")
def generate_quiz_endpoint(request: QuizRequest):
    logger.info("Received a quiz generation request.")

    try:
        # Check the existing conversation history
        quiz_thread_id = f"quiz_{uuid.uuid4().hex}"

        config = {
            "configurable": {
                "thread_id": quiz_thread_id
            }
        }

        previous_state = agent.get_state(config)
        previous_messages = previous_state.values.get("messages", [])

        logger.info(
            "Messages in quiz thread before request: %s",
            len(previous_messages)
        )

        # Generate quiz using the agent
        response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": f"Generate a quiz about {request.topic}"
                    }
                ]
            },
            config=config
        )

        quiz_data = None

        # Extract quiz from the tool response
        for message in reversed(response["messages"]):

            if isinstance(message, ToolMessage) and message.content:

                try:
                    tool_result = json.loads(message.content)
                except (json.JSONDecodeError, TypeError):
                    tool_result = message.content

                if isinstance(tool_result, dict):

                    if "study_plan" in tool_result:
                        quiz_data = {
                            "quiz": tool_result["study_plan"],
                            "source_mode": tool_result.get(
                                "source_mode", "PDF"
                            )
                        }
                        break

                    if "quiz" in tool_result:
                        quiz_data = tool_result
                        break

                elif isinstance(tool_result, str):
                    quiz_data = {
                        "study_plan": tool_result,
                        "source_mode": "Source not identified"
                    }
                    break

        if quiz_data is None:
            raise HTTPException(
                status_code=500,
                detail="Quiz generation returned no valid result."
            )

        logger.info("Quiz generated successfully.")

        return {
            "topic": request.topic,
            "quiz": quiz_data
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.exception("Error occurred while generating a quiz.")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while generating the quiz: {str(e)}"
        )


class FlashcardRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=200)
    thread_id: str = Field(default="default", min_length=1, max_length=100)

@app.post("/flashcards")
def generate_flashcards_endpoint(request: FlashcardRequest):
    logger.info("Received a flashcard generation request.")
    try:
        response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": f"Generate flashcards about {request.topic}"
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": request.thread_id
                }
            }
        )

        answer = next(
            (
                message.content
                for message in reversed(response["messages"])
                if message.content
            ),
            ""
        )

        if isinstance(answer, list):
            answer = "\n".join(
                item["text"]
                for item in answer
                if isinstance(item, dict) and item.get("type") == "text"
            )

        logger.info("Flashcards generated successfully.")
        return {
            "topic": request.topic,
            "flashcards": answer
        }

    except Exception as e:
        logger.exception("Error occurred while generating flashcards.")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while generating flashcards: {str(e)}"
        )

class ExplainRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=200)
    thread_id: str = Field(default="default", min_length=1, max_length=100)

class StudyPlanRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=200)
    days: int = Field(ge=1, le=30)
    thread_id: str = Field(default="default", min_length=1, max_length=100)

class MistakeRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    student_answer: str = Field(min_length=1, max_length=2000)
    thread_id: str = Field(default="default", min_length=1, max_length=100)

@app.post("/explain")
def explain_concept_endpoint(request: ExplainRequest):
    logger.info("Received a concept explanation request.")
    try:
        response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": f"Explain {request.topic} clearly with examples"
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": request.thread_id
                }
            }
        )

        answer = next(
            (
                message.content
                for message in reversed(response["messages"])
                if isinstance(message, ToolMessage)
                and message.content
            ),
            ""
        )

        if isinstance(answer, list):
            answer = "\n".join(
                item["text"]
                for item in answer
                if isinstance(item, dict) and item.get("type") == "text"
            )

        logger.info("Concept explained successfully.")
        return {
            "topic": request.topic,
            "explanation": answer
        }

    except Exception as e:
        logger.exception("Error occurred while explaining a concept.")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while explaining the concept: {str(e)}"
        )

@app.post("/study-plan")
def generate_study_plan_endpoint(request: StudyPlanRequest):
    logger.info("Received a study plan generation request.")

    try:
        response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": f"Create a {request.days}-day study plan for {request.topic}"
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": request.thread_id
                }
            }
        )

        answer = next(
            (
                message.content
                for message in reversed(response["messages"])
                if isinstance(message, ToolMessage)
                and message.content
            ),
            ""
        )

        if isinstance(answer, list):
            answer = "\n".join(
                item["text"]
                for item in answer
                if isinstance(item, dict) and item.get("type") == "text"
            )

        # Convert serialized tool output into a dictionary.
        if isinstance(answer, str):
            try:
                answer = json.loads(answer)
            except json.JSONDecodeError:
                try:
                    answer = ast.literal_eval(answer)
                except (ValueError, SyntaxError):
                    pass

        # Validate the tool output.
        if not isinstance(answer, dict):
            raise ValueError("Study plan tool returned an unexpected format.")

        study_plan = answer.get("study_plan", "")
        source_mode = answer.get(
            "source_mode",
            "Source not identified"
        )

        if not isinstance(study_plan, str):
            raise ValueError("Invalid study plan format.")

        logger.info("Study plan generated successfully.")

        return {
            "topic": request.topic,
            "days": request.days,
            "study_plan": study_plan,
            "source_mode": source_mode
        }

    except Exception as e:
        logger.exception("Error occurred while generating a study plan.")

        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while generating the study plan: {str(e)}"
        )


@app.post("/mistake")
def explain_mistake_endpoint(request: MistakeRequest):
    logger.info("Received a mistake explanation request.")
    try:
        response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": (
                            f"Explain the mistake in this question: "
                            f"{request.question}\n"
                            f"My answer: {request.student_answer}"
                        )
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": request.thread_id
                }
            }
        )

        answer = next(
            (
                message.content
                for message in reversed(response["messages"])
                if isinstance(message, ToolMessage)
                and message.content
            ),
            ""
        )

        if isinstance(answer, list):
            answer = "\n".join(
                item["text"]
                for item in answer
                if isinstance(item, dict) and item.get("type") == "text"
            )

        logger.info("Mistake explained successfully.")
        return {
            "question": request.question,
            "student_answer": request.student_answer,
            "explanation": answer
        }

    except Exception as e:
        logger.exception("Error occurred while explaining a mistake.")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while explaining the mistake: {str(e)}"
        )