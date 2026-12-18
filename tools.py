import json

from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

from db import get_weak_topics, insert_problem, list_due_revisions
from schemas import ProblemLog


@tool
def log_problem_tool(log: ProblemLog, config: RunnableConfig) -> str:
    """Log a solved, attempted, or need-revision DSA problem for the current user."""
    user_id = config["configurable"]["thread_id"]
    row_id = insert_problem(user_id, log)
    return (
        f"Logged '{log.title}' ({log.difficulty}, {log.topic}) "
        f"with status '{log.status}' (ID: {row_id})."
    )


@tool
def get_weak_topics_tool(config: RunnableConfig) -> str:
    """Get the weak DSA topics for the current user."""
    user_id = config["configurable"]["thread_id"]
    rows = get_weak_topics(user_id)
    if not rows:
        return "No weak topics found yet."
    return json.dumps(rows, indent=2)


@tool
def list_due_revisions_tool(config: RunnableConfig) -> str:
    """List DSA problems currently due for revision for the current user."""
    user_id = config["configurable"]["thread_id"]
    rows = list_due_revisions(user_id)
    if not rows:
        return "No problems are currently due for revision."
    return json.dumps(rows, indent=2)


tools = [log_problem_tool, get_weak_topics_tool, list_due_revisions_tool]
