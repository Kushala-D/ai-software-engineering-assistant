import logging
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from src.agents.workflow import SoftwareEngineeringWorkflow
from src.utils.config import ALLOWED_REPOSITORY_ROOT
from src.utils.logging_config import (
    request_id_context,
    setup_logging,
)

setup_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Software Engineering Assistant",
    description="An AI-powered assistant for understanding, reviewing, and testing Python code.",
    version="1.0.0",
)

workflow = SoftwareEngineeringWorkflow()

@app.exception_handler(HTTPException)
async def handle_http_exception(request: Request, error: HTTPException):
    """Return HTTP errors in a consistent response format."""

    if isinstance(error.detail, dict):
        content = error.detail
    else:
        content = error_response(str(error.detail))

    return JSONResponse(
        status_code=error.status_code,
        content=content,
    )

@app.exception_handler(RequestValidationError)
async def handle_validation_exception(
    request: Request,
    error: RequestValidationError,
):
    """Return validation errors in a consistent response format."""

    return JSONResponse(
        status_code=422,
        content=error_response("Request validation failed."),
    )

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()

    request_id = str(uuid.uuid4())
    token = request_id_context.set(request_id)

    request.state.request_id = request_id

    try:
        response = await call_next(request)

        duration_ms = (
            time.perf_counter() - start_time
        ) * 1000

        response.headers["X-Request-ID"] = request_id

        log_data = {
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": round(duration_ms, 2),
        }

        if response.status_code >= 400:
            logger.warning(
                "HTTP request completed with an error",
                extra=log_data,
            )
        else:
            logger.info(
                "HTTP request completed successfully",
                extra=log_data,
            )

        return response

    finally:
        request_id_context.reset(token)

def success_response(data, message="Request completed successfully."):
    """Create a consistent successful API response."""

    return {
        "status": "success",
        "message": message,
        "data": data,
    }

def error_response(message):
    """Create a consistent API error response."""

    return {
        "status": "error",
        "message": message,
        "data": None,
    }

def handle_unexpected_error(error: Exception):
    """Convert unexpected application errors into HTTP 500 responses."""

    logger.exception("Unexpected error while processing API request")

    raise HTTPException(
        status_code=500,
        detail=error_response("An unexpected server error occurred."),
    ) from error

class RepositoryRequest(BaseModel):
    repository_path: str = Field(
        min_length=1,
        description="Absolute path to the Python repository.",
    )

class QuestionRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)

class CodeReviewRequest(BaseModel):
    source_code: str = Field(min_length=1)
    file_path: str = Field(default="Unknown file", min_length=1)

class TestGenerationRequest(BaseModel):
    source_code: str = Field(min_length=1)
    file_path: str = Field(default="Unknown file", min_length=1)

@app.get("/")
def root():
    """Return API information."""

    return {
        "message": "AI Software Engineering Assistant API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    """Check API health."""

    return {
        "status": "healthy",
    }

@app.post(
    "/repository/load",
    responses={
        200: {
            "description": "Repository loaded successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "success",
                        "message": "Repository loaded successfully.",
                        "data": {
                            "repository": {
                                "repository_path": "C:/Users/DELL/Documents/sample-project",
                                "files_scanned": 10,
                            }
                        },
                    }
                }
            },
        },
        400: {
            "description": "Invalid repository path or directory.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "Invalid repository directory.",
                        "data": None,
                    }
                }
            },
        },
        422: {
            "description": "Request validation failed.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "Request validation failed.",
                        "data": None,
                    }
                }
            },
        },
        500: {
            "description": "Unexpected server error.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "An unexpected server error occurred.",
                        "data": None,
                    }       
                }
            },
        },
    },
)

def load_repository(request: RepositoryRequest):
    """Load and index a Python repository."""

    try:
        repository_path = Path(request.repository_path).resolve()

        try:
            repository_path.relative_to(ALLOWED_REPOSITORY_ROOT)
        except ValueError:
            raise ValueError(
                "Repository must be inside the allowed repository directory."
            )

        if not repository_path.is_dir():
            raise ValueError("Invalid repository directory.")
        
        result = workflow.load_repository(
             str(repository_path)
        )

        return success_response(
            data={"repository": result},
            message="Repository loaded successfully.",
        )
    
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )
    
    except Exception as error:  # noqa: BLE001
        handle_unexpected_error(error)

@app.post(
    "/repository/ask",
    responses={
        200: {
            "description": "Question answered successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "success",
                        "message": "Request completed successfully.",
                        "data": {
                            "result": "The repository contains Python source files organized into modules."
                        },
                    }
                }
            },
        },
        400: {
            "description": "Invalid question or repository state.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "Invalid question.",
                        "data": None,
                    }
                }
            },
        },
        422: {
            "description": "Request validation failed.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "Request validation failed.",
                        "data": None,
                    }
                }
            },
        },
        500: {
            "description": "Unexpected server error.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "An unexpected server error occurred.",
                        "data": None,
                    }
                }
            },
        },
    },
)
def ask_repository(request: QuestionRequest):
    """Answer questions about the loaded repository."""

    try:
        result = workflow.ask_question(
            request.question,
            request.top_k,
        )

        return success_response(data={"result": result})

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:  # noqa: BLE001
        handle_unexpected_error(error)

@app.post(
    "/code/review",
    responses={
        200: {
            "description": "Code review completed successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "success",
                        "message": "Request completed successfully.",
                        "data": {
                            "result": "The code review identified potential improvements in error handling and code readability."
                        },
                    }
                }
            },
        },
        400: {
            "description": "Invalid source code or review request.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "Invalid source code.",
                        "data": None,
                    }
                }
            },
        },
        422: {
            "description": "Request validation failed.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "Request validation failed.",
                        "data": None,
                    }
                }
            },
        },
        500: {
            "description": "Unexpected server error.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "An unexpected server error occurred.",
                        "data": None,
                    }
                }
            },
        },
    },
)
def review_code(request: CodeReviewRequest):
    """Review Python source code."""

    try:
        result = workflow.review_code(
            request.source_code,
            request.file_path,
        )

        return success_response(data={"result": result})

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:  # noqa: BLE001
        handle_unexpected_error(error)

@app.post(
    "/code/generate-tests",
    responses={
        200: {
            "description": "Tests generated successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "success",
                        "message": "Request completed successfully.",
                        "data": {
                            "result": "Generated pytest test cases for the supplied Python source code."
                        },
                    }
                }
            },
        },
        400: {
            "description": "Invalid source code or test generation request.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "Invalid source code.",
                        "data": None,
                    }
                }
            },
        },
        422: {
            "description": "Request validation failed.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "Request validation failed.",
                        "data": None,
                    }
                }
            },
        },
        500: {
            "description": "Unexpected server error.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "error",
                        "message": "An unexpected server error occurred.",
                        "data": None,
                    }
                }
            },
        },
    },
)
def generate_tests(request: TestGenerationRequest):
    """Generate pytest unit tests."""

    try:
        result = workflow.generate_tests(
            request.source_code,
            request.file_path,
        )

        return success_response(data={"result": result})

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:  # noqa: BLE001
        handle_unexpected_error(error)