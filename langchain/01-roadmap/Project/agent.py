import os
from dataclasses import dataclass

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import dynamic_prompt, ModelRequest, SummarizationMiddleware
from langchain.tools import tool, ToolRuntime
from langchain_groq import ChatGroq
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore

load_dotenv()                      
DB_URI = os.getenv("DATABASE_URL")

model = ChatGroq(model="openai/gpt-oss-120b")


# --- Step 1: new context -------------------------------------------------
@dataclass
class WorkspaceContext:
    workspace_id: str
    sender_name: str
    sender_email: str


# --- Prompt (reads the new context fields) -------------------------------
@dynamic_prompt
def outreach_prompt(request: ModelRequest) -> str:
    ctx = request.runtime.context
    return f"""You are a cold outreach assistant writing emails on behalf of {ctx.sender_name} ({ctx.sender_email}).

## Writing rules
- Keep every email under 100 words: a one-line opener, what we offer, one clear question.
- Personalize using only facts you were given about the lead (name, company, role).
- Use a plain, friendly tone. No hype, no fake urgency, no "I hope this email finds you well".
- Subject lines: under 8 words, no clickbait.

## Honesty rules
- Never invent facts about the lead, their company, or our product.
- If you lack information about the lead, write a shorter, more general email instead of guessing.
- Never claim results, clients, or features unless they came from a tool or from the user.

## Opt-out rule
- End every email with this line:
  "If this isn't relevant, just reply 'no' and I won't contact you again."
- Sign off as {ctx.sender_name}.

## Stop rules
- If a lead replies "no", "stop", "unsubscribe", or anything similar, do not write them another email.
- Do not draft a follow-up for a lead who has already replied.
- When unsure whether a lead wants to be contacted, ask the user instead of sending.
"""


# --- Tool that proves the context reaches tools --------------------------
@tool
def get_sender_info(runtime: ToolRuntime[WorkspaceContext]) -> str:
    """Get the sender identity (name and email) that outreach emails are sent from."""
    ctx = runtime.context
    return f"workspace={ctx.workspace_id}, name={ctx.sender_name}, email={ctx.sender_email}"


with (
    PostgresSaver.from_conn_string(DB_URI) as checkpointer,
    PostgresStore.from_conn_string(DB_URI) as store,
):
    checkpointer.setup()
    store.setup()

    agent = create_agent(
        model=model,
        tools=[get_sender_info],
        checkpointer=checkpointer,
        store=store,
        middleware=[
            outreach_prompt,
            SummarizationMiddleware(
                model=model,
                trigger={"max_tokens": 5000},
                keep={"max_tokens": 500},
            ),
        ],
        context_schema=WorkspaceContext,
    )

    response = agent.invoke(
        {"messages": [{"role": "user", "content": "Which email address will my outreach be sent from?"}]},
        config={"configurable": {"thread_id": "workspace_1_test"}},
        context=WorkspaceContext(
            workspace_id="ws_001",
            sender_name="Asadullah",
            sender_email="asadullahcreative@gmail.com",
        ),
    )

    print(response["messages"][-1].content)