# AI-First CRM HCP Interaction Logger

## Overview

This project is an AI-powered Healthcare Professional (HCP) CRM Interaction Logger built as part of the Aivoa Technical Assessment.

The application allows medical representatives to log doctor interactions through both a structured form and an AI-powered conversational interface.

---

## Tech Stack

### Frontend
- React
- Material UI
- Google Inter Font

### Backend
- FastAPI
- PostgreSQL
- LangGraph
- Groq LLM

---

## AI Features

- Doctor Information Extraction
- Hospital Extraction
- Meeting Type Detection
- AI Generated Summary
- Follow-up Recommendation
- Missing Information Detection

---

## LangGraph Tools

- Log Interaction
- Edit Interaction
- Search Interaction
- Generate Summary
- Suggest Follow Up

---

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

## Run Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Database

PostgreSQL

## AI Model

Groq LLM
