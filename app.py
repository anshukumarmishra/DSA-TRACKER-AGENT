import streamlit as st
from langchain_core.messages import HumanMessage

from agent import build_agent
from db import get_weak_topics, list_due_revisions


@st.cache_resource
def initialize_agent():
    return build_agent()


agent = initialize_agent()

st.set_page_config(page_title="DSA Tracker", page_icon="D")
st.title("DSA Tracker Agent")

if "chat_histories" not in st.session_state:
    st.session_state.chat_histories = {}
if "displayed_user_id" not in st.session_state:
    st.session_state.displayed_user_id = None

with st.sidebar:
    user_id = st.text_input("User ID", value="anshu")

    if st.session_state.displayed_user_id != user_id:
        st.session_state.displayed_user_id = user_id
        st.session_state.chat_histories[user_id] = (
            st.session_state.chat_histories.get(user_id, [])
        )

    st.subheader("Weak Topics")
    weak_topics = get_weak_topics(user_id)
    if weak_topics:
        for row in weak_topics:
            avg_time = row["avg_time_minutes"]
            st.write(
                f"- {row['topic']}: {row['struggle_count']} "
                f"({avg_time if avg_time is not None else 'No'} min avg)"
            )
    else:
        st.write("No weak topics found yet.")

    st.subheader("Due Revisions")
    due_revisions = list_due_revisions(user_id)
    if due_revisions:
        for row in due_revisions:
            st.write(f"- {row['title']} ({row['topic']})")
    else:
        st.write("No problems are currently due for revision.")

config = {"configurable": {"thread_id": user_id}}
history = st.session_state.chat_histories.setdefault(user_id, [])

for message in history:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("Ask your DSA coach...")

if prompt:
    history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    result = agent.invoke(
        {"messages": [HumanMessage(content=prompt)]},
        config=config,
    )
    answer = str(result["messages"][-1].content)

    history.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.write(answer)
