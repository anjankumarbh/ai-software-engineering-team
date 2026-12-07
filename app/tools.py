import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
import importlib.util
import json
import shutil
import venv
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
from app.sandbox import run_in_sandbox



def read_file(file_path):
    with open(file_path, "r") as file:
        content = file.read()

    return content


def list_files(directory_path):
    files = os.listdir(directory_path)

    return files

def get_file_size(file_path):
    size = os.path.getsize(file_path)
    return size

def run_python_tests(
    code: str,
    test_code: str,
    python_executable: str | None = None
):

    full_code = code + "\n\n" + test_code

    with tempfile.TemporaryDirectory() as temp_dir:

        workspace = Path(temp_dir)

        # Allow the non-root container user to read it.
        workspace.chmod(0o755)

        file_path = workspace / "test_program.py"

        file_path.write_text(
            full_code,
            encoding="utf-8"
        )

        file_path.chmod(0o644)

        return run_in_sandbox(
            workspace=workspace,
            command=[
                "python",
                "test_program.py"
            ],
            timeout=15
        )


WORKSPACE_DIR = Path("generated_workspace").resolve()
MANIFEST_PATH = WORKSPACE_DIR / ".agent_manifest.json"
PROJECT_HISTORY_DIR = Path("project_history").resolve()

def write_project_file(relative_path: str, content: str):
    target_path = (WORKSPACE_DIR / relative_path).resolve()

    if WORKSPACE_DIR not in target_path.parents:
        raise ValueError("File path is outside the allowed workspace.")

    target_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    target_path.write_text(content)

    return {
        "success": True,
        "file_path": str(target_path)
    }

def load_workspace_manifest():

    if not MANIFEST_PATH.exists():
        return []

    try:
        return json.loads(
            MANIFEST_PATH.read_text()
        )

    except (json.JSONDecodeError, OSError):
        return []


def save_workspace_manifest(file_paths: list[str]):

    MANIFEST_PATH.write_text(
        json.dumps(
            file_paths,
            indent=2
        )
    )


def sync_project_files(files: list[dict]):

    previous_files = set(
        load_workspace_manifest()
    )

    current_files = {
        file["path"]
        for file in files
    }

    stale_files = previous_files - current_files

    for relative_path in stale_files:

        target_path = (
            WORKSPACE_DIR / relative_path
        ).resolve()

        if WORKSPACE_DIR not in target_path.parents:
            continue

        if target_path.is_file():
            target_path.unlink()

    saved_paths = []

    for file in files:

        result = write_project_file(
            file["path"],
            file["content"]
        )

        saved_paths.append(
            result["file_path"]
        )

    save_workspace_manifest(
        sorted(current_files)
    )

    return saved_paths

def save_project_version(
    thread_id: str,
    version_number: int,
    files: list[dict],
    review_feedback: str = "",
    test_feedback: str = ""
):

    version_dir = (
        PROJECT_HISTORY_DIR
        / thread_id
        / f"version_{version_number:03d}"
    ).resolve()

    if PROJECT_HISTORY_DIR not in version_dir.parents:
        raise ValueError(
            "Invalid project history path."
        )

    version_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    saved_files = []

    for file in files:

        relative_path = Path(
            file["path"]
        )

        if (
            relative_path.is_absolute()
            or ".." in relative_path.parts
        ):
            raise ValueError(
                "Invalid project file path."
            )

        target_path = (
            version_dir / relative_path
        ).resolve()

        if version_dir not in target_path.parents:
            raise ValueError(
                "File path is outside version directory."
            )

        target_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        target_path.write_text(
            file["content"]
        )

        saved_files.append(
            file["path"]
        )

    metadata = {
        "thread_id": thread_id,
        "version": version_number,
        "files": saved_files,
        "review_feedback": review_feedback,
        "test_feedback": test_feedback
    }

    (
        version_dir / "metadata.json"
    ).write_text(
        json.dumps(
            metadata,
            indent=2
        )
    )

    return str(version_dir)

def check_dependencies(dependencies: list[dict]):
    installed = []
    missing = []

    for dependency in dependencies:

        package_name = dependency["package_name"]
        import_name = dependency["import_name"]

        if importlib.util.find_spec(import_name) is not None:
            installed.append(package_name)
        else:
            missing.append(package_name)

    return {
        "installed": installed,
        "missing": missing
    }

def verify_dependency(package_name: str):

    encoded_name = quote(package_name)

    url = f"https://pypi.org/pypi/{encoded_name}/json"

    request = Request(
        url,
        headers={
            "User-Agent": "ai-software-engineering-team/1.0"
        }
    )

    try:
        with urlopen(request, timeout=5) as response:
            data = json.load(response)

        package_info = data["info"]

        return {
            "requested_name": package_name,
            "exists": True,
            "official_name": package_info["name"],
            "latest_version": package_info["version"],
            "summary": package_info.get("summary", "")
        }

    except HTTPError as error:

        if error.code == 404:
            return {
                "requested_name": package_name,
                "exists": False,
                "official_name": None,
                "latest_version": None,
                "summary": ""
            }

        return {
            "requested_name": package_name,
            "exists": False,
            "error": f"PyPI returned HTTP {error.code}"
        }

    except URLError as error:

        return {
            "requested_name": package_name,
            "exists": False,
            "error": f"Could not reach PyPI: {error.reason}"
        }

def verify_dependencies(dependencies: list[dict]):

    results = []

    for dependency in dependencies:

        result = verify_dependency(
            dependency["package_name"]
        )

        result["import_name"] = dependency["import_name"]
        result["purpose"] = dependency["purpose"]

        results.append(result)

    return results

def normalize_package_name(name: str):
    return re.sub(r"[-_.]+", "-", name).lower()

def assess_dependency_identities(
    dependencies: list[dict],
    verification_results: list[dict]
):
    assessments = []

    dependency_map = {
        dependency["package_name"]: dependency
        for dependency in dependencies
    }

    for verification in verification_results:

        requested_name = verification["requested_name"]

        dependency = dependency_map[requested_name]

        assessment = {
            "package_name": requested_name,
            "import_name": dependency["import_name"],
            "purpose": dependency["purpose"],
            "status": "",
            "reason": ""
        }

        if "error" in verification:
            assessment["status"] = "VERIFICATION_ERROR"
            assessment["reason"] = verification["error"]

        elif verification["exists"] is False:
            assessment["status"] = "NEEDS_REVIEW"
            assessment["reason"] = "Package was not found on PyPI."

        else:
            official_name = verification["official_name"]

            requested_normalized = normalize_package_name(
                requested_name
            )

            official_normalized = normalize_package_name(
                official_name
            )

            if requested_normalized != official_normalized:
                assessment["status"] = "NEEDS_REVIEW"
                assessment["reason"] = (
                    "Requested package name does not match "
                    "the official PyPI project name."
                )

            elif not dependency["purpose"].strip():
                assessment["status"] = "NEEDS_REVIEW"
                assessment["reason"] = (
                    "No purpose was provided for this dependency."
                )

            else:
                assessment["status"] = "REGISTRY_VERIFIED"
                assessment["reason"] = (
                    "Package exists on PyPI and the project "
                    "name is consistent."
                )

        assessments.append(assessment)

    return assessments

def create_temporary_environment(dependencies: list[str]):

    temp_dir = tempfile.mkdtemp(
        prefix="agent_test_env_"
    )

    environment_path = Path(temp_dir) / ".venv"

    venv.EnvBuilder(
        with_pip=True
    ).create(environment_path)

    if sys.platform == "win32":
        python_executable = (
            environment_path / "Scripts" / "python.exe"
        )
    else:
        python_executable = (
            environment_path / "bin" / "python"
        )

    if dependencies:

        result = subprocess.run(
            [
                str(python_executable),
                "-m",
                "pip",
                "install",
                *dependencies
            ],
            capture_output=True,
            text=True,
            timeout=120
        )

        if result.returncode != 0:

            shutil.rmtree(
                temp_dir,
                ignore_errors=True
            )

            return {
                "success": False,
                "environment_path": "",
                "python_executable": "",
                "error": result.stderr
            }

    return {
        "success": True,
        "environment_path": temp_dir,
        "python_executable": str(python_executable),
        "error": ""
    }

def cleanup_temporary_environment(environment_path: str):

    if environment_path:
        shutil.rmtree(
            environment_path,
            ignore_errors=True
        )

def install_project_dependencies(dependencies: list[str]):

    if not dependencies:
        return {
            "success": True,
            "error": ""
        }

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                *dependencies
            ],
            capture_output=True,
            text=True,
            timeout=180
        )

        if result.returncode != 0:
            return {
                "success": False,
                "error": result.stderr
            }

        return {
            "success": True,
            "error": ""
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Dependency installation timed out."
        }

def run_project_tests(
    test_framework: str,
    python_executable: str | None = None
):

    if test_framework == "pytest":

        command = [
            "python",
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider"
        ]

    elif test_framework == "unittest":

        command = [
            "python",
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests"
        ]

    else:

        return {
            "passed": False,
            "stdout": "",
            "stderr": (
                f"Unsupported test framework: "
                f"{test_framework}"
            )
        }

    return run_in_sandbox(
        workspace=WORKSPACE_DIR,
        command=command,
        timeout=30
    )

def get_project_history(thread_id: str):

    thread_dir = (
        PROJECT_HISTORY_DIR / thread_id
    ).resolve()

    if not thread_dir.exists():
        return []

    history = []

    version_dirs = sorted(
        thread_dir.glob("version_*")
    )

    for version_dir in version_dirs:

        metadata_path = (
            version_dir / "metadata.json"
        )

        if not metadata_path.exists():
            continue

        try:
            metadata = json.loads(
                metadata_path.read_text()
            )

            history.append(metadata)

        except (json.JSONDecodeError, OSError):
            continue

    return history
