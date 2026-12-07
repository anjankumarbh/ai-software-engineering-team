from fastapi import FastAPI, Request

from fastapi.responses import JSONResponse

from app.api_schemas import (
    WorkflowCreateRequest,
    WorkflowResumeRequest,
    WorkflowResponse
)

from app.workflow_service import (
    start_workflow,
    resume_workflow,
    list_workflows,
    get_workflow_status,
    get_workflow_history,
    get_metrics,
    WorkflowNotFoundError,
    WorkflowConflictError,
    WorkflowValidationError,
    cancel_workflow,
    recover_workflow,
)

from app.observability import logger
from fastapi import FastAPI, Request, Depends

from fastapi.middleware.cors import CORSMiddleware

from app.api_config import ALLOWED_ORIGINS

from app.api_security import require_api_key


app = FastAPI(
    title="AI Software Engineering Team",
    description=(
        "Multi-agent software engineering "
        "workflow management API"
    ),
    version="1.0.0",
    dependencies=[
        Depends(require_api_key)
    ]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=[
        "Content-Type",
        "X-API-Key"
    ]
)

@app.exception_handler(WorkflowNotFoundError)
async def workflow_not_found_handler(
    request: Request,
    error: WorkflowNotFoundError
):

    return JSONResponse(
        status_code=404,
        content={
            "error_code": "WORKFLOW_NOT_FOUND",
            "message": str(error)
        }
    )


@app.exception_handler(WorkflowConflictError)
async def workflow_conflict_handler(
    request: Request,
    error: WorkflowConflictError
):

    return JSONResponse(
        status_code=409,
        content={
            "error_code": "WORKFLOW_CONFLICT",
            "message": str(error)
        }
    )


@app.exception_handler(WorkflowValidationError)
async def workflow_validation_handler(
    request: Request,
    error: WorkflowValidationError
):

    return JSONResponse(
        status_code=400,
        content={
            "error_code": "INVALID_WORKFLOW_REQUEST",
            "message": str(error)
        }
    )


@app.exception_handler(Exception)
async def unexpected_error_handler(
    request: Request,
    error: Exception
):

    logger.error(
        "API execution failed | error_type=%s",
        type(error).__name__
    )

    return JSONResponse(
        status_code=500,
        content={
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": "Workflow operation failed."
        }
    )


@app.get("/health")
def health():

    return {
        "service_status": "healthy",
        "version": "1.0"
    }


@app.post(
    "/workflows",
    response_model=WorkflowResponse,
    status_code=201
)
def create_workflow(
    request: WorkflowCreateRequest
):

    return start_workflow(
        request.requirement
    )


@app.get("/workflows")
def workflows():

    return list_workflows()


@app.get(
    "/workflows/{thread_id}",
    response_model=WorkflowResponse
)
def workflow_status(thread_id: str):

    return get_workflow_status(
        thread_id
    )


@app.post(
    "/workflows/{thread_id}/resume",
    response_model=WorkflowResponse
)
def continue_workflow(
    thread_id: str,
    request: WorkflowResumeRequest
):

    return resume_workflow(
        thread_id,
        request.response
    )


@app.get("/workflows/{thread_id}/history")
def workflow_history(thread_id: str):

    return get_workflow_history(
        thread_id
    )


@app.get("/metrics")
def metrics():

    return get_metrics()

@app.post(
    "/workflows/{thread_id}/cancel",
    response_model=WorkflowResponse
)
def cancel_existing_workflow(thread_id: str):

    return cancel_workflow(thread_id)

@app.post(
    "/workflows/{thread_id}/recover",
    response_model=WorkflowResponse
)
def recover_existing_workflow(thread_id: str):

    return recover_workflow(thread_id)