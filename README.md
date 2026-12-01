# AI Code Explainer

> An AI-powered application that helps developers understand source code by generating clear, structured explanations.

## Live Demo

- **Frontend:** https://ai-code-explainer-beryl.vercel.app
- **Backend API Documentation (Swagger):** https://ai-code-explainer-api-626750116083.asia-south1.run.app/docs
- **Backend Health Check:** https://ai-code-explainer-api-626750116083.asia-south1.run.app/health

---

## Overview

AI Code Explainer accepts source code and uses an LLM-powered workflow to produce understandable explanations. It is built with a React frontend and a Python FastAPI backend, with LangGraph used to orchestrate the AI workflow. The frontend and backend are deployed as separate services.

## Features

- Submit source code for AI-powered explanation.
- Receive structured explanations, including execution flow and key points.
- View complexity analysis when provided by the AI workflow.
- Interact with the backend through REST APIs.
- Swagger API documentation.
- Conversation/session functionality supported by the backend.

## System Architecture

```mermaid
flowchart TD
    U[User / Browser] --> FE[React + Vite Frontend]
    FE -->|HTTPS REST API| BE[FastAPI Backend]
    BE --> WF[LangGraph Workflow]
    WF --> LLM[OpenAI API]
    LLM --> WF
    WF --> BE
    BE --> FE
    FE --> U
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| React + Vite | User interface, code input, and rendering AI responses |
| FastAPI | API layer, request validation, and backend orchestration |
| LangGraph | Orchestrates the AI-processing workflow |
| OpenAI API | Analyses code and generates natural-language explanations |
| Vercel | Hosts the frontend |
| Google Cloud Run | Hosts the backend service |
| Google Cloud Secret Manager | Securely stores the backend OpenAI API credential |

## Functional Flow

### 1. Code Explanation Flow

```mermaid
flowchart TD
    A[User enters source code] --> B[Submit code]
    B --> C[Frontend sends API request]
    C --> D[FastAPI receives and validates request]
    D --> E[LangGraph workflow processes request]
    E --> F[OpenAI analyses the code]
    F --> G[Workflow produces explanation]
    G --> H[Backend returns API response]
    H --> I[Frontend renders explanation]
    I --> J[User reads explanation]
```

### 2. Conversation / Session Flow

```mermaid
flowchart TD
    A[User opens application] --> B{Start new or continue session?}
    B -->|New| C[Create/start session]
    B -->|Continue| D[Load or use existing session context]
    C --> E[Submit code or follow-up]
    D --> E
    E --> F[Backend processes request]
    F --> G[AI workflow generates response]
    G --> H[Response returned to frontend]
    H --> I[Display response]
    I --> J{Continue?}
    J -->|Yes| E
    J -->|No| K[End interaction]
```

## Technology Stack

| Area | Technology |
|---|---|
| Frontend | React |
| Frontend tooling | Vite |
| Backend | Python, FastAPI |
| API validation | Pydantic |
| AI orchestration | LangGraph |
| LLM | OpenAI API |
| Frontend hosting | Vercel |
| Backend hosting | Google Cloud Run |
| Secret management | Google Cloud Secret Manager |
| API protocol | HTTPS REST |

## Technical Decisions

### React + Vite
React was chosen for component-based UI development. Vite provides a fast development server and streamlined production builds.

### FastAPI
FastAPI was selected for straightforward REST API development, request/response validation with Pydantic, async support, automatic OpenAPI/Swagger documentation, and integration with Python AI libraries.

### LangGraph
LangGraph orchestrates the AI-processing workflow instead of putting all processing logic into one monolithic function. It provides a foundation for structured workflow steps, state management, and future extensions such as conditional paths or additional processing nodes.

### OpenAI API
The OpenAI API was selected for its code-understanding and natural-language generation capabilities. It enables code analysis and explanation without the operational overhead of hosting a model locally.

### Vercel and Google Cloud Run
- **Vercel** provides convenient hosting and deployment for the Vite frontend.
- **Google Cloud Run** runs the backend as a managed container service without requiring direct server management.

### Google Cloud Secret Manager
The OpenAI API credential is stored in Google Cloud Secret Manager and supplied to the backend at runtime, rather than being hardcoded or exposed through the frontend.

## AI Tools Selected

### OpenAI API
**Role:** Code analysis and explanation generation.

**Why selected:**
- Strong code comprehension and reasoning capabilities.
- Works with source code from different programming languages.
- Generates natural-language explanations for developers.
- Integrates with the Python backend.
- Avoids the operational overhead of hosting an LLM locally.

### LangGraph
**Role:** AI workflow orchestration.

**Why selected:**
- Helps structure AI processing into a workflow.
- Provides state and workflow-management capabilities.
- Makes AI logic easier to extend and maintain.
- Provides a foundation for future conditional routing and additional processing stages.

## Deployment Architecture

```mermaid
flowchart LR
    U[User Browser] --> V[Vercel<br/>React Frontend]
    V -->|HTTPS| C[Google Cloud Run<br/>FastAPI Backend]
    C --> L[LangGraph Workflow]
    L --> O[OpenAI API]
    O --> L
    L --> C
    C --> V
```

| Service | Deployment | URL |
|---|---|---|
| Frontend | Vercel | https://ai-code-explainer-beryl.vercel.app |
| Backend | Google Cloud Run | https://ai-code-explainer-api-626750116083.asia-south1.run.app |
| Swagger API docs | FastAPI | https://ai-code-explainer-api-626750116083.asia-south1.run.app/docs |
| Health endpoint | FastAPI | https://ai-code-explainer-api-626750116083.asia-south1.run.app/health |

### Deployment and Security Notes

- Frontend-to-backend communication uses HTTPS.
- CORS is configured for the production frontend origin.
- The OpenAI API key is stored in Google Cloud Secret Manager.
- The OpenAI credential is not included in the frontend bundle.
- Frontend and backend can be deployed independently.

## Running Locally

### Prerequisites

- Python
- Node.js and npm
- An OpenAI API key

### Backend

1. Navigate to the backend directory:

   ```bash
   cd backend
   ```

2. Create and activate a virtual environment (Windows PowerShell example):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Configure the backend environment variables according to the project's settings. Supply your OpenAI API key through local environment configuration; do not commit secrets.

5. Start the API server (assuming the entry point is `app.main:app`):

   ```bash
   uvicorn app.main:app --reload
   ```

6. Open local API documentation:

   ```text
   http://localhost:8000/docs
   ```

### Frontend

1. Navigate to the frontend directory:

   ```bash
   cd frontend
   ```

2. Install dependencies:

   ```bash
   npm install
   ```

3. Create a local `.env` file:

   ```env
   VITE_API_BASE_URL=http://localhost:8000
   ```

4. Start the development server:

   ```bash
   npm run dev
   ```

5. Open the local URL shown by Vite.

## API

The backend exposes REST endpoints for code explanation and conversation/session functionality.

- **Swagger/OpenAPI:** https://ai-code-explainer-api-626750116083.asia-south1.run.app/docs
- **Health check:** `GET /health`
- **Code explanation:** `POST /api/v1/explain`

Use Swagger UI to inspect request schemas, response schemas, and other available endpoints.

## Future Improvements

- Expand automated tests for API endpoints and AI workflow behavior.
- Add AI evaluation and regression testing to measure explanation quality.
- Add rate limiting and abuse protection.
- Improve retry handling and resilience for external LLM API failures.
- Add observability for latency, errors, token usage, and workflow execution.
- Consider managed persistent storage for session/checkpoint data as deployment requirements grow.
- Support additional explanation formats and programming languages.

## Project Goal

The goal of AI Code Explainer is to make source code easier to understand by combining a user-friendly interface with an orchestrated LLM workflow, while keeping the application modular, deployable, and extensible.
