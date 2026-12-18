import sqlite3

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage
from langgraph.checkpoint.sqlite import SqliteSaver

from db import init_db
from tools import tools


load_dotenv()
init_db()

llm = init_chat_model(
    model="openai/gpt-oss-120b",
    model_provider="groq",
    temperature=0,
)

system_prompt = SystemMessage(
    content="""
You are a concise DSA coach and tracker.
Help the user log problems, identify weak topics, and keep up with revisions.

Use log_problem_tool whenever the user provides or asks to log a problem.
Use get_weak_topics_tool when the user asks about weak topics or practice priorities.
Use list_due_revisions_tool when the user asks what is due for revision.
Never invent problems or report information that the tools did not return.
Keep answers concise and actionable.
"""
)

summarization = SummarizationMiddleware(
    model=llm,
    trigger=("tokens", 4000),
    keep=("messages", 10),
)


def build_agent():
    memory_connection = sqlite3.connect(
        "checkpoints.db",
        check_same_thread=False,
    )
    checkpointer = SqliteSaver(memory_connection)
    return create_agent(
        model=llm,
        tools=tools,
        system_prompt=system_prompt,
        middleware=[summarization],
        checkpointer=checkpointer,
    )
