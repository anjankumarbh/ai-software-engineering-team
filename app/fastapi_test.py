from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


app = FastAPI(
    title="AI Team - API Learning",
    version="1.0.0"
)


class CalculationRequest(BaseModel):

    a: int
    b: int


class CalculationResponse(BaseModel):

    result: int


class WorkflowRequest(BaseModel):

    requirement: str = Field(
        min_length=10,
        max_length=5000
    )


@app.get("/")
def home():

    return {
        "message": "Welcome to AI Software Engineering Team"
    }


@app.get("/health")
def health():

    return {
        "service_status": "healthy",
        "version": "1.0"
    }


@app.get("/add")
def add(a: int, b: int):

    return {
        "result": a + b
    }


@app.get("/square/{number}")
def square(number: int):

    return {
        "number": number,
        "result": number * number
    }


@app.post(
    "/multiply",
    response_model=CalculationResponse
)
def multiply(request: CalculationRequest):

    return {
        "result": request.a * request.b
    }


@app.post("/divide")
def divide(request: CalculationRequest):

    if request.b == 0:

        raise HTTPException(
            status_code=400,
            detail="Division by zero is not allowed."
        )

    return {
        "result": request.a / request.b
    }


@app.post("/workflows")
def create_workflow(request: WorkflowRequest):

    return {
        "requirement": request.requirement,
        "status": "VALIDATED"
    }