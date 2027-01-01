# AI Software Engineering Assistant

An AI-powered software engineering assistant that helps developers understand, review, and test Python repositories using Gemini, FastAPI, and Streamlit.

## Features

- **Repository Analysis:** Load and analyze Python repositories.
- **Ask Questions:** Ask questions about repository code.
- **Code Review:** Identify bugs, potential issues, and code improvements.
- **Test Generation:** Generate unit tests for Python functions.
- **Semantic Search:** Retrieve relevant code context.
- **REST API:** Access functionality through FastAPI endpoints.
- **Interactive UI:** Use a Streamlit frontend.
- **Docker Support:** Run the backend and frontend using Docker Compose.

## Tech Stack

- Python 3.11
- FastAPI
- Streamlit
- Google Gemini API
- Scikit-learn
- Docker
- Docker Compose
- Pytest

## Project Structure

```text
ai-software-engineering-assistant/
├── frontend/
│   └── app.py
├── src/
│   ├── agents/
│   ├── api/
│   ├── tools/
│   └── utils/
├── tests/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .dockerignore
└── README.md
```

## Prerequisites

- Docker Desktop
- Google Gemini API key

## Configuration

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Do not commit your `.env` file or expose your API key.

## Run with Docker

Build the Docker images:

```bash
docker compose build
```

Start the application:

```bash
docker compose up -d
```

Open the applications:

- Streamlit frontend: http://localhost:8502
- FastAPI backend: http://localhost:8001
- Swagger API documentation: http://localhost:8001/docs

Check container status:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs
```

Stop the application:

```bash
docker compose down
```

## Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn src.api.main:app --reload
```

Start the frontend in another terminal:

```bash
streamlit run frontend/app.py
```

## Run Tests

```bash
python -m pytest -q
```

## Security

- API keys are stored in environment variables.
- `.env` is excluded from Docker build context.
- Repository scanning excludes unnecessary directories such as `.git`, `.venv`, and `__pycache__`.