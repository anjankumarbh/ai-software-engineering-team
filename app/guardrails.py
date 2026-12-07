from pathlib import PurePosixPath,Path
import ast
from packaging.requirements import (
    Requirement,
    InvalidRequirement
)

MIN_REQUIREMENT_LENGTH = 10
MAX_REQUIREMENT_LENGTH = 5000

MAX_GENERATED_FILES = 30
MAX_FILE_CONTENT_LENGTH = 50000

def validate_user_request(user_request: str) -> dict:

    """Validate the user request type, emptiness and length."""

    if not isinstance(user_request, str):
        return {
            "valid": False,
            "cleaned_request": "",
            "error": "User request must be a string."
        }
    
    user_request = user_request.strip()

    if not user_request:
        return {
            "valid": False,
            "cleaned_request": "",
            "error": "User request is empty."
        }

    if len(user_request) < MIN_REQUIREMENT_LENGTH:
        return {
            "valid": False,
            "cleaned_request": "",
            "error": (
                f"User request is too short. "
                f"Minimum length is {MIN_REQUIREMENT_LENGTH} characters."
            )
        }

    if len(user_request) > MAX_REQUIREMENT_LENGTH:
        return {
            "valid": False,
            "cleaned_request": "",
            "error": (
                f"User request is too long. "
                f"Maximum length is {MAX_REQUIREMENT_LENGTH} characters."
            )
        }

    return {
        "valid": True,
        "cleaned_request": user_request,
        "error": ""
    }


def validate_generated_files(files: list[dict]) -> dict:

    """Validate generated file paths, count and content."""

    error_messages = []
    seen_paths = set()

    # Validate outer data type
    if not isinstance(files, list):
        return {
            "valid": False,
            "errors": ["Generated files must be a list."]
        }

    # Validate file count
    if not files:
        error_messages.append("No generated files provided.")

    if len(files) > MAX_GENERATED_FILES:
        error_messages.append(
            f"Too many generated files. "
            f"Maximum allowed is {MAX_GENERATED_FILES}."
        )

    for file in files:

        # Validate dictionary type
        if not isinstance(file, dict):
            error_messages.append(
                "Each generated file must be a dictionary."
            )
            continue

        path = file.get("path")
        content = file.get("content")

        # Validate file path
        if not isinstance(path, str) or not path.strip():
            error_messages.append(
                "File path must be a non-empty string."
            )
            continue

        # Detect duplicate paths
        try:

            normalized_path = validate_generated_path(path)

        except ValueError as error:

            error_messages.append(
                f"Invalid file path: {path} - {error}"
            )

            continue

        if normalized_path in seen_paths:

            error_messages.append(
                f"Duplicate file path: {path}"
            )

        else:

            seen_paths.add(normalized_path)

        # Validate content type
        if not isinstance(content, str):
            error_messages.append(
                f"File content must be a string: {path}"
            )
            continue

        # Validate empty content
        if not content.strip():

            if PurePosixPath(path).name != "__init__.py":
                error_messages.append(
                    f"File content is empty: {path}"
                )

        # Validate maximum content length
        if len(content) > MAX_FILE_CONTENT_LENGTH:
            error_messages.append(
                f"File content is too long: {path}. "
                f"Maximum allowed is "
                f"{MAX_FILE_CONTENT_LENGTH} characters."
            )

    return {
        "valid": not error_messages,
        "errors": error_messages
    }

def validate_python_syntax(files: list[dict]) -> dict:

    """Validate the syntax of generated Python files."""

    error_messages = []

    for file in files:

        path = file["path"]
        content = file["content"]

        # Skip non-Python files
        if not path.endswith(".py"):
            continue

        try:
            tree = ast.parse(
                content,
                filename=path
            )

            compile(
                tree,
                filename=path,
                mode="exec"
            )

        except SyntaxError as error:

            error_messages.append(
                f"{path}: Line {error.lineno} - {error.msg}"
            )

    return {
        "valid": not error_messages,
        "errors": error_messages
    }


def validate_development_output(files: list[dict]) -> dict:

    """Run the generated development output validation pipeline."""

    file_validation = validate_generated_files(files)

    if not file_validation["valid"]:
        return file_validation

    syntax_validation = validate_python_syntax(files)

    if not syntax_validation["valid"]:
        return syntax_validation

    return {
        "valid": True,
        "errors": []
    }

def validate_dependency_requirement(package_name: str) -> dict:

    if not isinstance(package_name, str):

        return {
            "valid": False,
            "error": "Dependency requirement must be a string."
        }

    try:
        requirement = Requirement(package_name)

    except InvalidRequirement:

        return {
            "valid": False,
            "error": "Invalid dependency requirement."
        }

    if requirement.url is not None:

        return {
            "valid": False,
            "error": "Direct URL dependencies are not allowed."
        }

    if requirement.marker is not None:

        return {
            "valid": False,
            "error": "Conditional dependencies are not supported."
        }

    return {
        "valid": True,
        "package_name": requirement.name,
        "install_requirement": str(requirement),
        "extras": sorted(requirement.extras),
        "version_specifier": str(requirement.specifier),
        "error": ""
    }

def validate_generated_path(path: str) -> str:

    """Validate a relative project path and return its normalized form."""

    if not isinstance(path, str) or not path.strip():
        raise ValueError("File path must be a non-empty string.")

    if path != path.strip():
        raise ValueError("Path contains surrounding whitespace.")

    if "\\" in path or ":" in path or "\x00" in path:
        raise ValueError("Path contains unsupported characters.")

    parsed_path = PurePosixPath(path)

    if parsed_path.is_absolute():
        raise ValueError("Absolute paths are not allowed.")

    if ".." in parsed_path.parts:
        raise ValueError("Parent directory traversal is not allowed.")

    if not parsed_path.parts:
        raise ValueError("File path is invalid.")

    return parsed_path.as_posix()

def resolve_safe_workspace_path(
    workspace: Path,
    relative_path: str
) -> Path:

    normalized_path = validate_generated_path(
        relative_path
    )

    workspace = workspace.resolve()

    destination = (
        workspace / normalized_path
    ).resolve()

    if (
        destination == workspace
        or not destination.is_relative_to(workspace)
    ):
        raise ValueError(
            "File path escapes the project workspace."
        )

    return destination
