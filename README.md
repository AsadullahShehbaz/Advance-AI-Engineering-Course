<div align="center">

# Advance AI Engineering Course

**Production-grade Agentic AI engineering for 2027: LangChain · LangGraph · LangSmith · Production AI**

A free, code-first video course series. Every chapter has working code in this repo.

[Website](https://asadullah-ai.vercel.app/) · [Subscribe](https://www.youtube.com/@asadullahai) · [LangChain Course](https://youtu.be/lnarO6wepzU) · [LangGraph Course](https://youtu.be/gHnkiJaKGsw) · [Production AI Course](https://youtu.be/3dUU8t_HcWU)

</div>

---

## Courses in This Repo

| Part 1: LangChain | Part 2: LangGraph | Part 3: Production AI |
|:---:|:---:|:---:|
| [![LangChain Course](https://img.youtube.com/vi/lnarO6wepzU/maxresdefault.jpg)](https://youtu.be/lnarO6wepzU) | [![LangGraph Course](https://img.youtube.com/vi/gHnkiJaKGsw/maxresdefault.jpg)](https://youtu.be/gHnkiJaKGsw) | [![Production AI Course](https://img.youtube.com/vi/3dUU8t_HcWU/maxresdefault.jpg)](https://youtu.be/3dUU8t_HcWU) |
| **Build Production AI Agents with LangChain** | **Agentic AI Full Course: LangGraph & Multi-Agent Systems** | **Production AI Engineering: Secure, Test & Scale AI Agents** |
| 5.5 hours · 14 chapters | 6 hours · 20 chapters | 5+ hours · 14 chapters |
| Agents, RAG, middleware, guardrails, memory, MCP | State, workflows, Agentic RAG, multi-agent systems, production reliability | LangSmith, AI security, testing, retries, fallbacks, cost control, monitoring |
| Code in [`/langchain`](./langchain) | Code in [`/langgraph`](./langgraph) | Code in [`/production`](./production) |
| [▶ Watch](https://youtu.be/lnarO6wepzU) | [▶ Watch](https://youtu.be/gHnkiJaKGsw) | [▶ Watch](https://youtu.be/3dUU8t_HcWU) |

**Recommended order:** start with LangChain, then LangGraph, then Production AI. LangChain covers tools, RAG, middleware, guardrails, memory and MCP. LangGraph goes deeper into state, workflows and multi-agent systems. Production AI takes those agents from prototype to production: observability, security, testing, reliability, cost control and monitoring.

## Learning Path

```text
Part 1: LangChain  →  Part 2: LangGraph  →  Part 3: Production AI  →  Coming next: Advanced MCP · Deployment
```

## Repository Structure

```text
Advance-AI-Engineering-Course/
├── langchain/                        # Part 1: code for the LangChain course
├── langgraph/                        # Part 2: code for the LangGraph course
├── production/                       # Part 3: code for the Production AI course
│   ├── 01-langsmith/                 # Observability & tracing
│   ├── 02-security-patters/          # Prompt injection, PII, LLM guards
│   ├── 03-testing/                   # Unit, integration, regression, LLM-as-a-Judge
│   ├── 04-error-handling-and-retry/  # Retries, circuit breaker, fallback chains
│   ├── 05-cost-optimization/         # Model routing, semantic caching, token budgeting
│   ├── 06-logging/                   # Structured logging
│   └── 07-monitoring/                # Latency, errors, token usage
├── .env.example                      # Template for your API keys
├── requirements.txt                  # Python dependencies
└── README.md
```

## Getting Started

**1. Clone the repo**

```bash
git clone https://github.com/AsadullahShehbaz/Advance-AI-Engineering-Course.git
cd Advance-AI-Engineering-Course
```

**2. Create a virtual environment**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Add your API keys**

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and fill in the keys listed there (the Production course also needs a LangSmith API key). Never commit your real `.env` file.

**5. Follow along**

Open the video, pick a chapter, and run the matching code from `langchain/`, `langgraph/` or `production/`. Stuck on an error? Leave a comment on the video with your code and the error message.

---

## Part 1: LangChain

Build tool-using agents with `create_agent()`, implement a complete RAG pipeline, control agents with middleware, human-in-the-loop approval and guardrails, add short-term and long-term memory with Postgres and Supabase, and connect agents to external services through MCP.

[▶ Watch the full course](https://youtu.be/lnarO6wepzU)

<details>
<summary><b>View all LangChain chapters</b></summary>

<br>

| # | Stage | Chapter | Watch |
|---|-------|---------|-------|
| 1 | Foundations | Introduction to Course | [00:00:00](https://youtu.be/lnarO6wepzU?t=0) |
| 2 | Foundations | What is Agentic AI? | [00:03:07](https://youtu.be/lnarO6wepzU?t=187) |
| 3 | Foundations | Getting Started with LangChain | [00:34:55](https://youtu.be/lnarO6wepzU?t=2095) |
| 4 | Build with LLMs | Tools in LangChain | [01:20:22](https://youtu.be/lnarO6wepzU?t=4822) |
| 5 | Knowledge (RAG) | What is RAG? | [01:32:22](https://youtu.be/lnarO6wepzU?t=5542) |
| 6 | Knowledge (RAG) | RAG Implementation | [01:44:32](https://youtu.be/lnarO6wepzU?t=6272) |
| 7 | Production Agents | Agents in LangChain | [02:43:56](https://youtu.be/lnarO6wepzU?t=9836) |
| 8 | Production Agents | Middleware in LangChain | [03:15:23](https://youtu.be/lnarO6wepzU?t=11723) |
| 9 | Production Agents | Human-in-the-Loop (HITL) | [03:30:15](https://youtu.be/lnarO6wepzU?t=12615) |
| 10 | Production Agents | Guardrails in LangChain | [03:38:09](https://youtu.be/lnarO6wepzU?t=13089) |
| 11 | Context & Integrations | Short-Term & Long-Term Memory (Postgres + Supabase) | [04:12:33](https://youtu.be/lnarO6wepzU?t=15153) |
| 12 | Context & Integrations | Runtime in LangChain | [04:42:20](https://youtu.be/lnarO6wepzU?t=16940) |
| 13 | Context & Integrations | Context Engineering | [04:54:23](https://youtu.be/lnarO6wepzU?t=17663) |
| 14 | Context & Integrations | Model Context Protocol (MCP) with LangChain | [05:09:10](https://youtu.be/lnarO6wepzU?t=18550) |

</details>

---

## Part 2: LangGraph

Start with LangGraph fundamentals and progress to advanced agent architectures, memory, parallel execution, human-in-the-loop workflows, Agentic RAG with ChromaDB, a multi-agent customer support system, and reliable production agents with guardrails, retries and fallbacks.

[▶ Watch the full course](https://youtu.be/gHnkiJaKGsw)

<details>
<summary><b>View all LangGraph chapters</b></summary>

<br>

| # | Stage | Chapter | Watch |
|---|-------|---------|-------|
| 1 | Foundations | Introduction to Course | [00:00:00](https://youtu.be/gHnkiJaKGsw?t=0) |
| 2 | Foundations | Getting Started with LangGraph | [00:01:00](https://youtu.be/gHnkiJaKGsw?t=60) |
| 3 | Foundations | MessageState & StateReducer | [00:24:18](https://youtu.be/gHnkiJaKGsw?t=1458) |
| 4 | Foundations | Tool Calling & ToolNode | [00:47:24](https://youtu.be/gHnkiJaKGsw?t=2844) |
| 5 | Advanced Workflows | Branching & Parallel Workflows | [01:08:00](https://youtu.be/gHnkiJaKGsw?t=4080) |
| 6 | State & Memory | Short-Term Memory | [01:12:30](https://youtu.be/gHnkiJaKGsw?t=4350) |
| 7 | State & Memory | Long-Term Memory | [01:30:38](https://youtu.be/gHnkiJaKGsw?t=5438) |
| 8 | State & Memory | Human-in-the-Loop, Interrupt & Resume | [01:57:09](https://youtu.be/gHnkiJaKGsw?t=7029) |
| 9 | State & Memory | Time Travel & State Inspection | [02:13:36](https://youtu.be/gHnkiJaKGsw?t=8016) |
| 10 | Advanced Workflows | Streaming in LangGraph | [02:32:55](https://youtu.be/gHnkiJaKGsw?t=9175) |
| 11 | Advanced Workflows | Subgraphs | [02:47:25](https://youtu.be/gHnkiJaKGsw?t=10045) |
| 12 | Advanced Workflows | Send API (Map-Reduce) & Dynamic Routing | [03:11:20](https://youtu.be/gHnkiJaKGsw?t=11480) |
| 13 | Agentic RAG | Agentic RAG Using ChromaDB | [03:32:40](https://youtu.be/gHnkiJaKGsw?t=12760) |
| 14 | Agent Architectures | Build ReAct Agent in LangGraph | [03:51:17](https://youtu.be/gHnkiJaKGsw?t=13877) |
| 15 | Agent Architectures | Build Planner-Executor Agent (Research Agent) | [03:58:16](https://youtu.be/gHnkiJaKGsw?t=14296) |
| 16 | Multi-Agent Systems | Build Multi-Agent Customer Support System | [04:24:22](https://youtu.be/gHnkiJaKGsw?t=15862) |
| 17 | Production Agents | Reflection & Evaluator-Optimizer Architecture | [05:00:09](https://youtu.be/gHnkiJaKGsw?t=18009) |
| 18 | Multi-Agent Systems | Agent Handoffs in LangGraph | [05:27:43](https://youtu.be/gHnkiJaKGsw?t=19663) |
| 19 | Production Agents | Safe Agent Execution & Guardrails | [05:37:55](https://youtu.be/gHnkiJaKGsw?t=20275) |
| 20 | Production Agents | Retries, Error Handling & Fallback in LangGraph | [05:58:25](https://youtu.be/gHnkiJaKGsw?t=21505) |

</details>

---

## Part 3: Production AI Engineering

Your AI agent works in the demo. Will it survive production? Learn to secure, test and scale production AI agents with LangGraph, LangSmith and ChromaDB: trace and debug LLM apps, defend against prompt injection and PII leaks, test with LLM-as-a-Judge and evaluation datasets, build reliable agents with retries, circuit breakers and fallback chains, control cost with model routing, semantic caching and token budgets, and monitor requests, errors, latency and token usage.

[▶ Watch the full course](https://youtu.be/3dUU8t_HcWU)

<details>
<summary><b>View all Production AI chapters</b></summary>

<br>

| # | Stage | Chapter | Watch |
|---|-------|---------|-------|
| 1 | Observability | Introduction | [00:00:00](https://youtu.be/3dUU8t_HcWU?t=0) |
| 2 | Observability | What is Observability | [00:01:48](https://youtu.be/3dUU8t_HcWU?t=108) |
| 3 | Observability | Setup LangSmith | [00:20:19](https://youtu.be/3dUU8t_HcWU?t=1219) |
| 4 | AI Security | Prompt Injection & PII | [00:30:35](https://youtu.be/3dUU8t_HcWU?t=1835) |
| 5 | AI Security | Defense in Depth: Input Sanitization, PII Detection & LLM Guard | [00:34:01](https://youtu.be/3dUU8t_HcWU?t=2041) |
| 6 | AI Security | Production Considerations for LLM Security | [01:18:14](https://youtu.be/3dUU8t_HcWU?t=4694) |
| 7 | Testing | Testing LLM Apps: Unit, Integration, Regression & LLM-as-a-Judge | [01:22:13](https://youtu.be/3dUU8t_HcWU?t=4933) |
| 8 | Reliability | Error Handling & Retry Mechanisms | [02:05:17](https://youtu.be/3dUU8t_HcWU?t=7517) |
| 9 | Reliability | Circuit Breaker Pattern | [02:28:07](https://youtu.be/3dUU8t_HcWU?t=8887) |
| 10 | Reliability | Fallback Chain for LLMs | [02:41:24](https://youtu.be/3dUU8t_HcWU?t=9684) |
| 11 | Cost Control | Cost Optimization: Model Routing | [03:05:07](https://youtu.be/3dUU8t_HcWU?t=11107) |
| 12 | Cost Control | Semantic Caching with ChromaDB | [03:15:51](https://youtu.be/3dUU8t_HcWU?t=11751) |
| 13 | Cost Control | Token Budgeting | [03:54:34](https://youtu.be/3dUU8t_HcWU?t=14074) |
| 14 | Monitoring | Monitoring & Logging | [04:07:11](https://youtu.be/3dUU8t_HcWU?t=14831) |

</details>

---

## Who This Is For

Developers with Python basics who want to move from simple LLM apps to production-grade agents: aspiring AI Engineers, Python developers, Machine Learning Engineers, Generative AI developers, and anyone preparing for AI engineering roles.

## Coming Next

- Advanced MCP (Model Context Protocol)
- Deployment

Subscribe to get notified when new parts are released.

## Instructor

**Asadullah Shehbaz**: AI Engineer & Educator | Ex-Kaggle Grandmaster

[Website](https://asadullah-ai.vercel.app/) · [LinkedIn](https://linkedin.com/in/asadullahai) · [X](https://x.com/asadullahgenai) · [GitHub](https://github.com/AsadullahShehbaz) · [Instagram](https://www.instagram.com/asad_ullahshehbaz/)

---

<div align="center">

If this course helps you, **star the repo ⭐, like the videos, and subscribe** for more free, practical AI Engineering, Agentic AI, and MLOps tutorials.

`#LangChain` `#LangGraph` `#LangSmith` `#AgenticAI` `#AIAgents` `#AIEngineering` `#LLMOps`

</div>