# AI-First CRM for Healthcare Professionals (HCP)

## Overview
AI-First CRM is a healthcare-focused CRM platform built for pharmaceutical field representatives. It combines traditional CRM functionality with AI-powered interaction logging, automated information extraction, sentiment analysis, follow-up recommendations, and analytics.

## Features

### HCP Management
- Create and manage Healthcare Professional (HCP) profiles
- Track specialization, hospital, and location
- Search and browse HCP directory

### AI-Powered Interaction Logging
- Log interactions using natural language
- Extract:
  - HCP Name
  - Interaction Type
  - Products Discussed
  - Sentiment
  - Follow-Up Date
  - Action Items
  - Summary

### LangGraph Agent Workflow
- Intent Detection
- Entity Extraction
- Tool Selection
- CRM Operations
- AI Response Generation

### Analytics Dashboard
- Total HCPs
- Total Interactions
- Sentiment Distribution
- Upcoming Follow-Ups
- Most Discussed Products

## Tech Stack

### Frontend
- React.js
- Redux Toolkit
- Axios
- Vite
- CSS Modules

### Backend
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic

### AI Layer
- Groq LLM
- LangChain
- LangGraph

## Project Structure

```text
backend/
├── app/
│   ├── ai/
│   ├── routes/
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── main.py
└── requirements.txt

frontend/
├── src/
│   ├── api/
│   ├── components/
│   ├── pages/
│   ├── store/
│   ├── styles/
│   ├── App.jsx
│   └── main.jsx
└── package.json
```

## Installation

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env`:

```env
GROQ_API_KEY=your_groq_api_key
```

Run backend:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```
http://localhost:8000
```

Swagger:

```
http://localhost:8000/docs
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

```
http://localhost:5173
```

## Key API Endpoints

### HCP
- GET /hcp
- POST /hcp
- GET /hcp/{id}

### Interactions
- GET /interactions
- POST /interactions
- PUT /interactions/{id}

### AI Agent
- POST /agent/chat
- POST /agent/extract-interaction

## AI Workflow

User Input
→ Intent Detection
→ Information Extraction
→ CRM Tool Execution
→ AI Response
→ Interaction Stored

## Future Enhancements
- PostgreSQL Integration
- Authentication & Authorization
- Role-Based Access Control
- Voice Interaction Logging
- RAG-based Assistant
- Mobile Application

## Author

Moiz Ansari

IT Graduate | Data Science & AI Enthusiast

GitHub: https://github.com/MoizAns

## License

Developed as part of an AI-First CRM assignment for educational and demonstration purposes.
