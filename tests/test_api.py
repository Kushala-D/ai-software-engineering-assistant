from fastapi.testclient import TestClient

from src.api.main import app, workflow


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_load_repository_endpoint(monkeypatch):
    def mock_load_repository(repository_path):
        return {
            "indexed_chunks": 5,
            "summary": {"file_count": 2},
        }

    monkeypatch.setattr(
        workflow,
        "load_repository",
        mock_load_repository,
    )

    response = client.post(
        "/repository/load",
        json={"repository_path": "sample_project"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_ask_repository_endpoint(monkeypatch):
    def mock_ask_question(question, top_k):
        return {"answer": "This is a test answer."}

    monkeypatch.setattr(
        workflow,
        "ask_question",
        mock_ask_question,
    )

    response = client.post(
        "/repository/ask",
        json={"question": "Explain the project"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_review_code_endpoint(monkeypatch):
    def mock_review_code(source_code, file_path):
        return {"review": "No issues found."}

    monkeypatch.setattr(
        workflow,
        "review_code",
        mock_review_code,
    )

    response = client.post(
        "/code/review",
        json={"source_code": "def add(a, b): return a + b"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_generate_tests_endpoint(monkeypatch):
    def mock_generate_tests(source_code, file_path):
        return {"test_code": "def test_add(): assert 1 + 1 == 2"}

    monkeypatch.setattr(
        workflow,
        "generate_tests",
        mock_generate_tests,
    )

    response = client.post(
        "/code/generate-tests",
        json={"source_code": "def add(a, b): return a + b"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"

def test_api_rejects_invalid_inputs():
    invalid_requests = [
        ("/repository/load", {"repository_path": ""}),
        ("/repository/ask", {"question": ""}),
        ("/repository/ask", {"question": "Explain code", "top_k": 0}),
        ("/repository/ask", {"question": "Explain code", "top_k": 21}),
        ("/code/review", {"source_code": ""}),
        ("/code/generate-tests", {"source_code": ""}),
    ]

    for endpoint, payload in invalid_requests:
        response = client.post(endpoint, json=payload)

        assert response.status_code == 422