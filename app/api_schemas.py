from pydantic import BaseModel, Field, StrictBool


class WorkflowCreateRequest(BaseModel):

    requirement: str = Field(
        min_length=10,
        max_length=5000
    )


class WorkflowResumeRequest(BaseModel):

    response: StrictBool | str


class GeneratedFileResponse(BaseModel):

    path: str
    content: str


class WorkflowResponse(BaseModel):

    thread_id: str

    execution_status: str

    workflow_status: str

    delivery_status: str

    user_request: str

    clarified_request: str = ""

    implementation_plan: str = ""

    design_edge_cases: list[str] = Field(
        default_factory=list
    )

    development_explanation: str = ""

    generated_files: list[GeneratedFileResponse] = Field(
        default_factory=list
    )

    development_output_valid: bool = False

    validation_feedback: str = ""

    review_approved: bool = False

    review_feedback: str = ""

    tests_passed: bool = False

    test_feedback: str = ""

    retry_count: int = 0

    project_version: int = 0

    supervisor_summary: str = ""

    ready_for_delivery: bool = False

    human_approved: bool = False

    dependency_status: str = ""

    pending_interrupt: dict | None = None

    pending_nodes: list[str] = Field(
        default_factory=list
    )