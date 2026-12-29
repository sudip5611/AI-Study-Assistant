import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.memory import InMemorySaver
from src.agent import create_study_agent
import pytest
from src.agent_tools import create_agent_tools
from unittest.mock import patch


def test_agent_creation():

    checkpointer = InMemorySaver()
    agent = create_study_agent([], checkpointer)

    assert agent is not None
    assert callable(agent.invoke)


def test_agent_creation_with_tools():

    tools = create_agent_tools(None)
    checkpointer = InMemorySaver()

    agent = create_study_agent(tools, checkpointer)

    assert agent is not None
    assert callable(agent.invoke)


def test_agent_receives_tools():

    tools = create_agent_tools(None)
    checkpointer = object()

    with patch("src.agent.ChatGoogleGenerativeAI"), \
         patch("src.agent.create_agent") as mock_create_agent:

        mock_create_agent.return_value = "fake_agent"

        agent = create_study_agent(tools, checkpointer)

        assert agent == "fake_agent"

        passed_tools = mock_create_agent.call_args.kwargs["tools"]

        assert passed_tools == tools


def test_agent_uses_checkpointer():

    checkpointer = object()

    with patch("src.agent.ChatGoogleGenerativeAI"), \
         patch("src.agent.create_agent") as mock_create_agent:

        mock_create_agent.return_value = "fake_agent"

        create_study_agent([], checkpointer)

        passed_checkpointer = mock_create_agent.call_args.kwargs["checkpointer"]

        assert passed_checkpointer is checkpointer


def test_agent_receives_system_prompt():

    checkpointer = object()

    with patch("src.agent.ChatGoogleGenerativeAI"), \
         patch("src.agent.create_agent") as mock_create_agent:

        mock_create_agent.return_value = "fake_agent"

        create_study_agent([], checkpointer)

        system_prompt = mock_create_agent.call_args.kwargs["system_prompt"]

        assert system_prompt is not None
        assert "AI Study Assistant" in system_prompt
        assert "generate_quiz" in system_prompt
        assert "generate_flashcards" in system_prompt


def test_agent_registers_all_six_tools():

    tools = create_agent_tools(None)

    assert len(tools) == 6


def test_agent_creation_failure():

    checkpointer = object()

    with patch("src.agent.ChatGoogleGenerativeAI"), \
         patch("src.agent.create_agent", side_effect=ValueError("Agent creation failed")):

        with pytest.raises(ValueError, match="Agent creation failed"):
            create_study_agent([], checkpointer)


def test_different_checkpointers_are_passed_to_agents():

    first_checkpointer = object()
    second_checkpointer = object()

    with patch("src.agent.ChatGoogleGenerativeAI"), \
         patch("src.agent.create_agent") as mock_create_agent:

        mock_create_agent.return_value = "fake_agent"

        create_study_agent([], first_checkpointer)
        passed_first = mock_create_agent.call_args.kwargs["checkpointer"]

        create_study_agent([], second_checkpointer)
        passed_second = mock_create_agent.call_args.kwargs["checkpointer"]

        assert passed_first is first_checkpointer
        assert passed_second is second_checkpointer
        assert passed_first is not passed_second


def test_agent_system_prompt_is_not_empty():

    checkpointer = object()

    with patch("src.agent.ChatGoogleGenerativeAI"), \
         patch("src.agent.create_agent") as mock_create_agent:

        mock_create_agent.return_value = "fake_agent"

        create_study_agent([], checkpointer)

        system_prompt = mock_create_agent.call_args.kwargs["system_prompt"]

        assert isinstance(system_prompt, str)
        assert len(system_prompt.strip()) > 0

def test_sqlite_checkpoint_persistence(tmp_path):

    db_path = str(tmp_path / "test_checkpoints.sqlite")

    with SqliteSaver.from_conn_string(db_path) as checkpointer:

        checkpointer.setup()

        agent = create_study_agent([], checkpointer)

        config = {
            "configurable": {
                "thread_id": "persistence_test"
            }
        }

        agent.invoke(
            {"messages": [{"role": "user", "content": "My name is Alex."}]},
            config=config
        )

    with SqliteSaver.from_conn_string(db_path) as checkpointer:

        checkpointer.setup()

        agent = create_study_agent([], checkpointer)

        config = {
            "configurable": {
                "thread_id": "persistence_test"
            }
        }

        state = agent.get_state(config)

        messages = state.values["messages"]

        assert any("Alex" in str(message.content) for message in messages)
