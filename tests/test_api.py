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


def test_load_repository_endpoint(monkeypatch, tmp_path):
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

    monkeypatch.setattr(
        "src.api.main.ALLOWED_REPOSITORY_ROOT",
        tmp_path,
    )

    response = client.post(
        "/repository/load",
        json={"repository_path": str(tmp_path)},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["message"] == "Repository loaded successfully."
    assert "repository" in response.json()["data"]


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
    assert response.json()["message"] == "Request completed successfully."
    assert "result" in response.json()["data"]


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
    assert response.json()["message"] == "Request completed successfully."
    assert "result" in response.json()["data"]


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
    assert response.json()["message"] == "Request completed successfully."
    assert "result" in response.json()["data"]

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
        assert response.json()["status"] == "error"
        assert response.json()["message"] == "Request validation failed."
        assert response.json()["data"] is None

def test_load_repository_rejects_path_outside_allowed_root(
    monkeypatch,
    tmp_path,
):
    allowed_root = tmp_path / "allowed"
    outside_root = tmp_path / "outside"

    allowed_root.mkdir()
    outside_root.mkdir()

    monkeypatch.setattr(
        "src.api.main.ALLOWED_REPOSITORY_ROOT",
        allowed_root,
    )

    def mock_load_repository(repository_path):
        raise AssertionError("Workflow should not be called.")

    monkeypatch.setattr(
        workflow,
        "load_repository",
        mock_load_repository,
    )

    response = client.post(
        "/repository/load",
        json={"repository_path": str(outside_root)},
    )

    assert response.status_code == 400
    assert response.json()["status"] == "error"
    assert "inside the allowed repository directory" in response.json()["message"]
    assert response.json()["data"] is None

def test_ask_repository_handles_unexpected_errors(monkeypatch):
    def mock_ask_question(question, top_k):
        raise RuntimeError("Sensitive internal error")

    monkeypatch.setattr(workflow, "ask_question", mock_ask_question)

    response = client.post(
        "/repository/ask",
        json={"question": "Explain the project"},
    )

    assert response.status_code == 500
    assert response.json()["status"] == "error"
    assert response.json()["message"] == "An unexpected server error occurred."
    assert response.json()["data"] is None
    assert "Sensitive internal error" not in response.text

def test_review_code_handles_unexpected_errors(monkeypatch):
    def mock_review_code(source_code, file_path):
        raise RuntimeError("Sensitive internal error")

    monkeypatch.setattr(workflow, "review_code", mock_review_code)

    response = client.post(
        "/code/review",
        json={"source_code": "def add(a, b): return a + b"},
    )

    assert response.status_code == 500
    assert response.json()["status"] == "error"
    assert response.json()["message"] == "An unexpected server error occurred."
    assert response.json()["data"] is None
    assert "Sensitive internal error" not in response.text

def test_generate_tests_handles_unexpected_errors(monkeypatch):
    def mock_generate_tests(source_code, file_path):
        raise RuntimeError("Sensitive internal error")

    monkeypatch.setattr(workflow, "generate_tests", mock_generate_tests)

    response = client.post(
        "/code/generate-tests",
        json={"source_code": "def add(a, b): return a + b"},
    )

    assert response.status_code == 500
    assert response.json()["status"] == "error"
    assert response.json()["message"] == "An unexpected server error occurred."
    assert response.json()["data"] is None
    assert "Sensitive internal error" not in response.text

def test_load_repository_handles_unexpected_errors(monkeypatch, tmp_path):
    def mock_load_repository(repository_path):
        raise RuntimeError("Sensitive internal error")

    monkeypatch.setattr("src.api.main.ALLOWED_REPOSITORY_ROOT", tmp_path)
    monkeypatch.setattr(workflow, "load_repository", mock_load_repository)

    response = client.post(
        "/repository/load",
        json={"repository_path": str(tmp_path)},
    )

    assert response.status_code == 500
    assert response.json()["status"] == "error"
    assert response.json()["message"] == "An unexpected server error occurred."
    assert response.json()["data"] is None
    assert "Sensitive internal error" not in response.text

def test_api_request_logging(caplog):
    with caplog.at_level("INFO", logger="src.api.main"):
        response = client.get("/health")

    assert response.status_code == 200
    assert "X-Request-ID" in response.headers
    assert response.headers["X-Request-ID"]

    log_record = next(
        record
        for record in caplog.records
        if record.getMessage() == "HTTP request completed successfully"
    )

    assert log_record.method == "GET"
    assert log_record.path == "/health"
    assert log_record.status_code == 200
    assert log_record.duration_ms >= 0
    assert log_record.request_id == response.headers["X-Request-ID"]

def test_api_error_request_logging(caplog):
    with caplog.at_level("WARNING", logger="src.api.main"):
        response = client.get("/invalid-endpoint")

    assert response.status_code == 404

    log_record = next(
        record
        for record in caplog.records
        if record.getMessage() == "HTTP request completed with an error"
    )

    assert log_record.method == "GET"
    assert log_record.path == "/invalid-endpoint"
    assert log_record.status_code == 404
    assert log_record.duration_ms >= 0