<div align="center">

# Advance AI Engineering Course

**Production-grade Agentic AI and LLMOps for 2027: LangChain · LangGraph · LangSmith · FastAPI · Docker · AWS**

Two free, code-first courses. 24 hours of video, with the code in this repo.

[Website](https://asadullah-ai.vercel.app/) · [Subscribe](https://www.youtube.com/@asadullahai) · [Agentic AI Course](https://youtu.be/pKgWFAaS28U) · [LLMOps Course](https://youtu.be/iMKPY0_y8_Y)

</div>

---

## Courses

| Course 1: Agentic AI | Course 2: LLMOps |
|:---:|:---:|
| [![Agentic AI Full Course](https://img.youtube.com/vi/pKgWFAaS28U/maxresdefault.jpg)](https://youtu.be/pKgWFAaS28U) | [![LLMOps Full Course](https://img.youtube.com/vi/iMKPY0_y8_Y/maxresdefault.jpg)](https://youtu.be/iMKPY0_y8_Y) |
| **Build AI Agents, RAG & Multi-Agent Systems** | **Build, Test, Secure & Deploy AI Agents** |
| 12 hours | 12 hours, including an end-to-end project |
| LangChain, LangGraph, RAG, memory, MCP, multi-agent systems | Security, testing, reliability, cost control, monitoring, deployment |
| Code in [`/langchain`](./langchain) and [`/langgraph`](./langgraph) | Code in [`/production`](./production) |
| [▶ Watch](https://youtu.be/pKgWFAaS28U) | [▶ Watch](https://youtu.be/iMKPY0_y8_Y) |

## Learning Path

```text
Agentic AI  →  LLMOps  →  Coming soon: Advanced RAG · AI Security
```

Start with **Agentic AI** to learn how to build agents. Then take **LLMOps** to make them ready for production.

---

## Course 1: Agentic AI

Go from your first LLM call to multi-agent systems. Basic Python is enough.

**You will build:**
- An Agentic RAG pipeline with ChromaDB
- ReAct and Planner-Executor agents
- A multi-agent customer support system
- Agents with memory, guardrails and human approval

<details>
<summary><b>View course chapters</b></summary>

<br>

| Module | Topics | Watch |
|---|---|---|
| Foundations | What is Agentic AI | [00:02:30](https://youtu.be/pKgWFAaS28U?t=150) |
| LangChain | Models, prompts, tools | [00:30:30](https://youtu.be/pKgWFAaS28U?t=1830) |
| RAG | Concepts and implementation | [01:27:57](https://youtu.be/pKgWFAaS28U?t=5277) |
| LangChain Agents | Agents, middleware, human-in-the-loop, guardrails | [02:39:31](https://youtu.be/pKgWFAaS28U?t=9571) |
| Memory & Context | Postgres, Supabase, runtime, context engineering | [04:08:08](https://youtu.be/pKgWFAaS28U?t=14888) |
| MCP | Model Context Protocol with LangChain | [05:04:45](https://youtu.be/pKgWFAaS28U?t=18285) |
| LangGraph | State, reducers, tool calling, parallel workflows | [05:24:28](https://youtu.be/pKgWFAaS28U?t=19468) |
| State & Memory | Memory, interrupt and resume, time travel | [06:36:58](https://youtu.be/pKgWFAaS28U?t=23818) |
| Advanced Workflows | Streaming, subgraphs, Send API | [07:57:23](https://youtu.be/pKgWFAaS28U?t=28643) |
| Agent Architectures | Agentic RAG, ReAct, Planner-Executor | [08:57:08](https://youtu.be/pKgWFAaS28U?t=32228) |
| Multi-Agent Systems | Customer support, reflection, handoffs | [09:48:50](https://youtu.be/pKgWFAaS28U?t=35330) |
| Observability | LangSmith tracing and debugging | [11:22:46](https://youtu.be/pKgWFAaS28U?t=40966) |

</details>

---

## Course 2: LLMOps

Your agent works in the demo. Will it survive production? Learn each concept, then apply it in an end-to-end production AI API.

**You will build:**
- Defenses against prompt injection and PII leaks
- A test suite with unit, integration and LLM-as-a-Judge tests
- A FastAPI service with async, Redis caching and rate limiting
- A Dockerized app on AWS EC2, monitored with Prometheus and Grafana

<details>
<summary><b>View course chapters</b></summary>

<br>

| Module | Topics | Watch |
|---|---|---|
| AI Security | Prompt injection, PII, guardrails, output validation | [00:01:32](https://youtu.be/iMKPY0_y8_Y?t=92) |
| Testing | Unit, regression, LLM-as-a-Judge | [00:53:12](https://youtu.be/iMKPY0_y8_Y?t=3192) |
| Reliability | Retries, circuit breaker, fallbacks | [01:36:04](https://youtu.be/iMKPY0_y8_Y?t=5764) |
| Cost Control | Model routing, semantic caching, token budgets | [02:36:05](https://youtu.be/iMKPY0_y8_Y?t=9365) |
| Observability | Tracing and monitoring | [03:38:09](https://youtu.be/iMKPY0_y8_Y?t=13089) |
| **Project** | Production AI API and security layer | [04:45:37](https://youtu.be/iMKPY0_y8_Y?t=17137) |
| Data Layer | Redis caching, locks, ChromaDB | [05:35:51](https://youtu.be/iMKPY0_y8_Y?t=20151) |
| Agent & API | LangGraph agent, rate limiting, FastAPI, async | [07:34:49](https://youtu.be/iMKPY0_y8_Y?t=27289) |
| API Testing | Pytest, API and integration tests | [09:50:27](https://youtu.be/iMKPY0_y8_Y?t=35427) |
| Deployment | Docker, Prometheus, Grafana, AWS EC2 | [11:05:45](https://youtu.be/iMKPY0_y8_Y?t=39945) |

</details>

---

## Repository Structure

```text
Advance-AI-Engineering-Course/
├── langchain/          # Agentic AI: LangChain code
├── langgraph/          # Agentic AI: LangGraph code
├── production/         # LLMOps: lesson code
├── project/            # LLMOps: end-to-end production AI API
├── .env.example        # Template for your API keys
├── requirements.txt    # Python dependencies
└── README.md
```

## Getting Started

```bash
git clone https://github.com/AsadullahShehbaz/Advance-AI-Engineering-Course.git
cd Advance-AI-Engineering-Course
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env         # macOS/Linux: cp .env.example .env
```

Add your API keys to `.env` and never commit it. Then open a video and run the matching code. Stuck? Leave a comment on the video with your code and the error.

## Coming Soon

- **Advanced RAG**
- **AI Security** (a deeper, dedicated course)

## Instructor

**Asadullah Shehbaz**: AI Engineer & Educator | Ex-Kaggle Grandmaster

[Website](https://asadullah-ai.vercel.app/) · [LinkedIn](https://linkedin.com/in/asadullahai) · [X](https://x.com/asadullahgenai) · [GitHub](https://github.com/AsadullahShehbaz) · [Instagram](https://www.instagram.com/asad_ullahshehbaz/)

---

<div align="center">

If these courses help you, **star the repo ⭐, like the videos, and subscribe**.

</div>