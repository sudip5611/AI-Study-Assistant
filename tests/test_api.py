from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from src.api import app


def test_home_endpoint():
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "AI Study Assistant API is running!",
        "status": "healthy"
    }

def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "AI Study Assistant"
    }

def test_chat_empty_message():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={
                "message": "",
                "thread_id": "test-validation"
            }
        )

    assert response.status_code == 422

def test_chat_empty_thread_id():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={
                "message": "Explain supervised learning",
                "thread_id": ""
            }
        )

    assert response.status_code == 422

def test_quiz_empty_topic():
    with TestClient(app) as client:
        response = client.post(
            "/quiz",
            json={
                "topic": "",
                "thread_id": "quiz-validation"
            }
        )

    assert response.status_code == 422

def test_flashcards_empty_topic():
    with TestClient(app) as client:
        response = client.post(
            "/flashcards",
            json={
                "topic": "",
                "thread_id": "flashcard-validation"
            }
        )

    assert response.status_code == 422

def test_study_plan_invalid_days():
    with TestClient(app) as client:
        response = client.post(
            "/study-plan",
            json={
                "topic": "Python",
                "days": 0,
                "thread_id": "study-plan-validation"
            }
        )

    assert response.status_code == 422

def test_mistake_empty_question():
    with TestClient(app) as client:
        response = client.post(
            "/mistake",
            json={
                "question": "",
                "student_answer": "Unlabelled data",
                "thread_id": "mistake-validation"
            }
        )
    assert response.status_code == 422

def test_mistake_empty_student_answer():
    with TestClient(app) as client:
        response = client.post(
            "/mistake",
            json={
                "question": "What is supervised learning?",
                "student_answer": "",
                "thread_id": "mistake-validation"
            }
        )
    assert response.status_code == 422

def test_explain_empty_topic():
    with TestClient(app) as client:
        response = client.post(
            "/explain",
            json={
                "topic": "",
                "thread_id": "explain-validation"
            }
        )
    assert response.status_code == 422

def test_study_plan_empty_topic():
    with TestClient(app) as client:
        response = client.post(
            "/study-plan",
            json={
                "topic": "",
                "days": 3,
                "thread_id": "study-plan-validation"
            }
        )
    assert response.status_code == 422

def test_quiz_empty_thread_id():
    with TestClient(app) as client:
        response = client.post(
            "/quiz",
            json={
                "topic": "Python",
                "thread_id": ""
            }
        )
    assert response.status_code == 422

def test_flashcards_empty_thread_id():
    with TestClient(app) as client:
        response = client.post(
            "/flashcards",
            json={
                "topic": "Python",
                "thread_id": ""
            }
        )
    assert response.status_code == 422

def test_explain_empty_thread_id():
    with TestClient(app) as client:
        response = client.post(
            "/explain",
            json={
                "topic": "Python",
                "thread_id": ""
            }
        )
    assert response.status_code == 422

def test_chat_success():
    mock_response = {
        "messages": [
            MagicMock(content="Supervised learning uses labelled data.")
        ]
    }

    with TestClient(app) as client:
        with patch("src.api.agent") as mock_agent:
            mock_agent.invoke.return_value = mock_response

            response = client.post(
                "/chat",
                json={
                    "message": "Explain supervised learning",
                    "thread_id": "test-success"
                }
            )

    assert response.status_code == 200
    assert "Supervised learning" in response.json()["answer"]

def test_conversations_endpoint():

    mock_conversations = [
        {
            "thread_id": "thread-1",
            "created_at": "2026-12-28T03:00:00",
            "updated_at": "2026-12-28T03:10:00"
        },
        {
            "thread_id": "thread-2",
            "created_at": "2026-12-28T03:15:00",
            "updated_at": "2026-12-28T03:20:00"
        }
    ]

    with TestClient(app) as client:

        with patch("src.api.sqlite3.connect") as mock_connect:

            mock_conn = MagicMock()
            mock_cursor = MagicMock()

            mock_connect.return_value = mock_conn
            mock_conn.cursor.return_value = mock_cursor
            mock_cursor.fetchall.return_value = mock_conversations

            response = client.get("/conversations")

    assert response.status_code == 200
    assert len(response.json()["conversations"]) == 2

def test_chat_history_endpoint():

    mock_messages = [
        MagicMock(type="human", content="Explain supervised learning"),
        MagicMock(type="tool", content="Supervised learning uses labelled data.")
    ]

    mock_state = MagicMock()
    mock_state.values = {"messages": mock_messages}

    with TestClient(app) as client:

        with patch("src.api.agent") as mock_agent:

            mock_agent.get_state.return_value = mock_state

            response = client.get("/history/test-thread")

    assert response.status_code == 200

    history = response.json()["history"]

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"
    assert "labelled data" in history[1]["content"]