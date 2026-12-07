from contextlib import contextmanager
from threading import RLock

from langgraph.types import Command
from requests import session

from app.multi_agent_test import (
    create_workflow_graph,
    create_initial_state,
    get_saved_interrupt
)

from app.session_manager import (
    create_session,
    load_sessions
)

from app.guardrails import validate_user_request

from app.tools import get_project_history

from app.evaluation import (
    evaluate_workflow,
    save_evaluation,
    load_evaluations,
    calculate_evaluation_metrics
)

from app.session_manager import (
    create_session,
    load_sessions,
    cancel_session
)

workflow_lock = RLock()


class WorkflowNotFoundError(Exception):
    pass


class WorkflowConflictError(Exception):
    pass


class WorkflowValidationError(Exception):
    pass


@contextmanager
def workflow_graph():

    graph, connection = create_workflow_graph()

    try:

        yield graph

    finally:

        connection.close()


def create_config(thread_id: str):

    return {
        "configurable": {
            "thread_id": thread_id,
            "execution_mode": "API"
        },
        "recursion_limit": 100
    }


def find_session(thread_id: str):

    for session in load_sessions():

        if session["thread_id"] == thread_id:
            return session

    raise WorkflowNotFoundError(
        "Workflow session not found."
    )


def sanitize_interrupt(interrupt_data):

    if interrupt_data is None:
        return None

    public_data = dict(interrupt_data)

    # Do not expose absolute host file paths.
    public_data.pop("file_paths", None)

    return public_data


def build_workflow_response(
    graph,
    thread_id: str
):

    session = find_session(thread_id)

    config = create_config(thread_id)

    snapshot = graph.get_state(config)

    state = snapshot.values

    interrupt_data = get_saved_interrupt(
        graph,
        config
    )

    if session.get("session_status") == "CANCELLED":

        execution_status = "CANCELLED"

        interrupt_data = None

    elif interrupt_data is not None:

        execution_status = "WAITING_FOR_HUMAN"

    elif snapshot.next:

        execution_status = "RECOVERY_REQUIRED"

    elif not state:

        execution_status = "NOT_STARTED"

    else:

        execution_status = "COMPLETED"

    # Do not return previous valid files as if they
    # belonged to the latest failed validation attempt.

    generated_files = []

    if state.get("development_output_valid", False):

        generated_files = state.get(
            "development_files", []
        )

    return {
        "thread_id": thread_id,

        "execution_status": execution_status,

        "workflow_status": state.get(
            "workflow_status", "PENDING"
        ),

        "delivery_status": state.get(
            "delivery_status", "PENDING"
        ),

        "user_request": state.get(
            "user_request", ""
        ),

        "clarified_request": state.get(
            "clarified_request", ""
        ),

        "implementation_plan": state.get(
            "implementation_plan", ""
        ),

        "design_edge_cases": state.get(
            "design_edge_cases", []
        ),

        "development_explanation": state.get(
            "development_explanation", ""
        ),

        "generated_files": generated_files,

        "development_output_valid": state.get(
            "development_output_valid", False
        ),

        "validation_feedback": state.get(
            "validation_feedback", ""
        ),

        "review_approved": state.get(
            "review_approved", False
        ),

        "review_feedback": state.get(
            "review_feedback", ""
        ),

        "tests_passed": state.get(
            "tests_passed", False
        ),

        "test_feedback": state.get(
            "test_feedback", ""
        ),

        "retry_count": state.get(
            "retry_count", 0
        ),

        "project_version": state.get(
            "project_version", 0
        ),

        "supervisor_summary": state.get(
            "supervisor_summary", ""
        ),

        "ready_for_delivery": state.get(
            "ready_for_delivery", False
        ),

        "human_approved": state.get(
            "human_approved", False
        ),

        "dependency_status": state.get(
            "dependency_status", ""
        ),

        "pending_interrupt": sanitize_interrupt(
            interrupt_data
        ),

        "pending_nodes": (
            []
            if execution_status == "CANCELLED"
            else list(snapshot.next)
        )
    }


def ensure_no_unfinished_workflow(
    graph,
    excluded_thread_id=None
):

    for session in load_sessions():

        thread_id = session["thread_id"]

        if thread_id == excluded_thread_id:
            continue

        if session.get(
            "session_status", "ACTIVE"
        ) == "CANCELLED":
            continue

        snapshot = graph.get_state(
            create_config(thread_id)
        )

        if snapshot.next:

            raise WorkflowConflictError(
                f"Workflow {thread_id} is unfinished. "
                "Complete or cancel it before "
                "executing another workflow."
            )


def record_completed_workflow(
    graph,
    thread_id: str
):

    snapshot = graph.get_state(
        create_config(thread_id)
    )

    if snapshot.next or not snapshot.values:
        return

    evaluation = evaluate_workflow(
        thread_id,
        snapshot.values
    )

    save_evaluation(evaluation)


def start_workflow(user_request: str):

    validation = validate_user_request(
        user_request
    )

    if not validation["valid"]:

        raise WorkflowValidationError(
            validation["error"]
        )

    cleaned_request = validation[
        "cleaned_request"
    ]

    with workflow_lock:

        with workflow_graph() as graph:

            ensure_no_unfinished_workflow(graph)

            session = create_session(
                cleaned_request,
                execution_mode="API"
            )

            thread_id = session["thread_id"]

            config = create_config(thread_id)

            initial_state = create_initial_state(
                cleaned_request
            )

            graph.invoke(
                initial_state,
                config=config
            )

            record_completed_workflow(
                graph,
                thread_id
            )

            return build_workflow_response(
                graph,
                thread_id
            )


def validate_resume_response(
    interrupt_data: dict,
    response
):

    interrupt_type = interrupt_data["type"]

    if interrupt_type == "delivery_approval":

        if type(response) is not bool:

            raise WorkflowValidationError(
                "Delivery approval requires true or false."
            )

        return response

    elif interrupt_type == "requirement_clarification":

        if not isinstance(response, str):

            raise WorkflowValidationError(
                "Requirement clarification must be text."
            )

        response = response.strip()

        if not response or len(response) > 5000:

            raise WorkflowValidationError(
                "Clarification must contain between "
                "1 and 5000 characters."
            )

        return response

    elif interrupt_type == "dependency_decision":

        # Host-side dependency installation is not
        # enabled through our Version 1 backend.

        if response != "CANCEL":

            raise WorkflowValidationError(
                "Host dependency installation is disabled "
                "through the API. Use CANCEL."
            )

        return response

    raise WorkflowValidationError(
        "Unsupported interrupt type."
    )


def resume_workflow(
    thread_id: str,
    response
):

    with workflow_lock:

        session = find_session(thread_id)

        ensure_api_execution_allowed(session)

        with workflow_graph() as graph:

            ensure_no_unfinished_workflow(
                graph,
                excluded_thread_id=thread_id
            )

            config = create_config(thread_id)

            interrupt_data = get_saved_interrupt(
                graph,
                config
            )

            if interrupt_data is None:

                raise WorkflowConflictError(
                    "Workflow has no pending human interrupt."
                )

            resume_value = validate_resume_response(
                interrupt_data,
                response
            )

            graph.invoke(
                Command(resume=resume_value),
                config=config
            )

            record_completed_workflow(
                graph,
                thread_id
            )

            return build_workflow_response(
                graph,
                thread_id
            )


def get_workflow_status(thread_id: str):

    with workflow_lock:

        find_session(thread_id)

        with workflow_graph() as graph:

            return build_workflow_response(
                graph,
                thread_id
            )


def list_workflows():

    with workflow_lock:

        sessions = load_sessions()

        with workflow_graph() as graph:

            workflows = []

            for session in sessions:

                result = build_workflow_response(
                    graph,
                    session["thread_id"]
                )

                workflows.append({
                    "thread_id": session["thread_id"],
                    "user_request": session["user_request"],
                    "created_at": session["created_at"],
                    "execution_status": result[
                        "execution_status"
                    ],
                    "workflow_status": result[
                        "workflow_status"
                    ],
                    "delivery_status": result[
                        "delivery_status"
                    ]
                })

            return workflows


def get_workflow_history(thread_id: str):

    with workflow_lock:

        find_session(thread_id)

        return get_project_history(thread_id)


def get_metrics():

    with workflow_lock:

        evaluations = load_evaluations()

        return calculate_evaluation_metrics(
            evaluations
        )

def cancel_workflow(thread_id: str):

    with workflow_lock:

        session = find_session(thread_id)

        with workflow_graph() as graph:

            if session.get("session_status") == "CANCELLED":

                return build_workflow_response(
                    graph,
                    thread_id
                )

            snapshot = graph.get_state(
                create_config(thread_id)
            )

            if snapshot.values and not snapshot.next:

                raise WorkflowConflictError(
                    "Completed workflows cannot be cancelled."
                )

            cancel_session(thread_id)

            return build_workflow_response(
                graph,
                thread_id
            )

def ensure_api_execution_allowed(session: dict):

    if session.get("session_status") == "CANCELLED":

        raise WorkflowConflictError(
            "Cancelled workflows cannot be executed."
        )

    if session.get("execution_mode") != "API":

        raise WorkflowConflictError(
            "Execution of legacy or CLI workflows "
            "through the API is not supported. "
            "Create a new API workflow instead."
        )

def recover_workflow(thread_id: str):

    with workflow_lock:

        session = find_session(thread_id)

        ensure_api_execution_allowed(session)

        with workflow_graph() as graph:

            ensure_no_unfinished_workflow(
                graph,
                excluded_thread_id=thread_id
            )

            config = create_config(thread_id)

            snapshot = graph.get_state(config)

            if not snapshot.values:

                raise WorkflowConflictError(
                    "No saved workflow state is available."
                )

            if get_saved_interrupt(graph, config) is not None:

                raise WorkflowConflictError(
                    "Workflow requires human input. "
                    "Use the resume endpoint instead."
                )

            if not snapshot.next:

                raise WorkflowConflictError(
                    "No pending execution is available."
                )

            recoverable_nodes = {
                "requirement_agent",
                "design_agent"
            }

            if not set(snapshot.next).issubset(
                recoverable_nodes
            ):

                raise WorkflowConflictError(
                    "Automatic recovery from this stage "
                    "is not supported. Cancel the workflow "
                    "and create a new one."
                )

            graph.invoke(
                None,
                config=config
            )

            record_completed_workflow(
                graph,
                thread_id
            )

            return build_workflow_response(
                graph,
                thread_id
            )