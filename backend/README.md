# AI-First CRM Healthcare Professional (HCP) Interaction System (Backend)

This is the production-ready backend for the AI-First CRM HCP Interaction Logging System. It provides structured REST API endpoints and an advanced autonomous LangGraph workflow orchestrator driven by the Groq `gemma2-9b-it` model to automate pharmaceutical field reporting.

---

## 🏗️ Architectural Overview

The application is built using a clean, layered architecture designed for asynchronous execution, decoupling data persistence from artificial intelligence workflows.

```text
                     ┌──────────────────────────────┐
                     │     React / Redux Client     │
                     └──────────────┬───────────────┘
                                    │ HTTP Requests
                                    ▼
                     ┌──────────────────────────────┐
                     │      FastAPI App Layer       │
                     └──────────────┬───────────────┘
                                    │
            ┌───────────────────────┴───────────────────────┐
            ▼                                               ▼
┌───────────────────────┐                       ┌───────────────────────┐
│     CRUD Engine       │                       │  LangGraph Orchestrator│
├───────────────────────┤                       ├───────────────────────┤
│ Asynchronous queries  │                       │ State machine routing │
│ via SQLAlchemy 2.0    │                       │ with gemma2-9b-it     │
└───────────┬───────────┘                       └───────────┬───────────┘
            │                                               │
            │                                               │ Invokes Analytical Tools
            │                                               ▼
            │                                   ┌───────────────────────┐
            │                                   │   Agent Toolsets      │
            │                                   ├───────────────────────┤
            │                                   │ • Sentiment Analysis  │
            │                                   │ • Entity Extraction   │
            │                                   │ • Follow-up Engine    │
            └───────────────────────┬───────────┴───────────────────────┘
                                    │
                                    ▼
                       ┌─────────────────────────┐
                       │  PostgreSQL Data Store  │
                       └─────────────────────────┘