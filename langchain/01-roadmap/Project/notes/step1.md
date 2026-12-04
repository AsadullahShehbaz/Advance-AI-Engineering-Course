# **Build a Context-Aware Outreach Agent with LangChain**

In this tutorial, we'll build an outreach agent that uses **Runtime Context, Dynamic Prompts, Summarization Middleware, PostgreSQL Checkpointing, and Long-Term Storage**.

### **1. Install Dependencies**

```
pip install -U langchain langchain-groq langgraph langgraph-checkpoint-postgres langgraph-store-postgres psycopg[binary,pool] python-dotenv
```

### **2. Configure Environment Variables**

Create a `.env` file:

```
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=postgresql://user:password@localhost:5432/outreach
```

### **3. Initialize Model and Database**

Load environment variables and initialize the LLM.

```
import osfrom dotenv import load_dotenvfrom langchain_groq import ChatGroqload_dotenv()DB_URI = os.getenv("DATABASE_URL")model = ChatGroq(model="openai/gpt-oss-120b")
```

### **4. Define Runtime Context**

Runtime Context provides user-specific information to the agent without putting it directly into the conversation.

```
from dataclasses import dataclass@dataclassclass WorkspaceContext:    workspace_id: str    sender_name: str    sender_email: str
```

### **5. Create a Dynamic Prompt**

Dynamic prompts allow us to customize the system instructions at runtime using context values.

```
from langchain.agents.middleware import dynamic_prompt, ModelRequest@dynamic_promptdef outreach_prompt(request: ModelRequest) -> str:    ctx = request.runtime.context    return (        f"You are a cold outreach assistant working for {ctx.sender_name}. "        f"Sender email: {ctx.sender_email}. "        "Write short, personalized emails. "        "Never invent facts about a lead."    )
```

### **6. Create a Context-Aware Tool**

Tools can also access Runtime Context through `ToolRuntime`.

```
from langchain.tools import tool, ToolRuntime@tooldef get_sender_info(runtime: ToolRuntime[WorkspaceContext]) -> str:    """Get the sender's workspace and email information."""    ctx = runtime.context    return (        f"Workspace: {ctx.workspace_id}, "        f"Name: {ctx.sender_name}, "        f"Email: {ctx.sender_email}"    )
```

### **7. Add PostgreSQL Memory**

We'll use two PostgreSQL components:

- **PostgresSaver:** Saves conversation checkpoints for individual threads.
- **PostgresStore:** Stores long-term information across conversations.

```
from langgraph.checkpoint.postgres import PostgresSaverfrom langgraph.store.postgres import PostgresStorewith (    PostgresSaver.from_conn_string(DB_URI) as checkpointer,    PostgresStore.from_conn_string(DB_URI) as store,):    checkpointer.setup()    store.setup()
```

### **8. Add Summarization Middleware**

SummarizationMiddleware automatically summarizes older conversation messages when the token limit is reached.

```
from langchain.agents.middleware import SummarizationMiddlewaresummarization = SummarizationMiddleware(    model=model,    trigger={"max_tokens": 1000},    keep={"max_tokens": 500},)
```

### **9. Build the Agent**

Now combine the model, tools, middleware, context schema, and PostgreSQL storage.

```
from langchain.agents import create_agentwith (    PostgresSaver.from_conn_string(DB_URI) as checkpointer,    PostgresStore.from_conn_string(DB_URI) as store,):    checkpointer.setup()    store.setup()    agent = create_agent(        model=model,        tools=[get_sender_info],        middleware=[            outreach_prompt,            summarization,        ],        context_schema=WorkspaceContext,        checkpointer=checkpointer,        store=store,    )
```

### **10. Invoke the Agent**

Pass workspace information through `context` and a unique conversation ID through `config`.

```
    response = agent.invoke(        {            "messages": [                {                    "role": "user",                    "content": "Which email address will my outreach be sent from?"                }            ]        },        config={            "configurable": {                "thread_id": "workspace_1_test"            }        },        context=WorkspaceContext(            workspace_id="ws_001",            sender_name="Asadullah",            sender_email="you@yourdomain.com",        ),    )    print(response["messages"][-1].content)
```

## **Final Architecture**

**User Input**

**LangChain Agent**

Dynamic Prompt + Summarization Middleware

**Runtime Context**

Workspace identity

**Tools**

Access context

**PostgresSaver**

Conversation checkpoints

**PostgresStore**

Long-term storage

**Final Response**

## **What You Learned**

| Component       | Purpose                            |
| --------------- | ---------------------------------- |
| Runtime Context | Pass workspace-specific data       |
| Dynamic Prompt  | Customize instructions dynamically |
| ToolRuntime     | Access context inside tools        |
| Summarization   | Manage long conversations          |
| PostgresSaver   | Persist conversation state         |
| PostgresStore   | Enable long-term storage           |

**Important:** This example demonstrates PostgreSQL checkpointing and store initialization. It does not yet implement actual long-term memory retrieval or writing; that requires additional store operations. Also, `thread_id` identifies a conversation, while `workspace_id` identifies the workspace. Keep them separate.