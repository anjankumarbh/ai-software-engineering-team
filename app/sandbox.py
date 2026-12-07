import subprocess

from pathlib import Path
from uuid import uuid4

from app.observability import logger


SANDBOX_IMAGE = "ai-team-sandbox:v1"

SANDBOX_TIMEOUT = 30

SANDBOX_MEMORY = "512m"

SANDBOX_CPUS = "1"

SANDBOX_PID_LIMIT = "64"


def is_docker_available() -> bool:

    try:

        result = subprocess.run(
            ["docker", "info"],
            capture_output=True,
            text=True,
            timeout=10
        )

        return result.returncode == 0

    except (
        FileNotFoundError,
        subprocess.TimeoutExpired
    ):

        return False


def remove_container(container_name: str):

    try:

        subprocess.run(
            [
                "docker",
                "rm",
                "-f",
                container_name
            ],
            capture_output=True,
            text=True,
            timeout=10
        )

    except (OSError, subprocess.TimeoutExpired):

        logger.warning(
            "Sandbox cleanup could not be completed: %s",
            container_name
        )


def run_in_sandbox(
    workspace: Path,
    command: list[str],
    timeout: int = SANDBOX_TIMEOUT
) -> dict:

    if not is_docker_available():

        return {
            "passed": False,
            "stdout": "",
            "stderr": "Docker Engine is unavailable."
        }

    workspace = workspace.resolve()

    if not workspace.is_dir():

        return {
            "passed": False,
            "stdout": "",
            "stderr": "Sandbox workspace does not exist."
        }

    container_name = (
        f"ai-sandbox-{uuid4().hex[:12]}"
    )

    docker_command = [

        "docker",
        "run",

        "--rm",

        "--pull", "never",

        "--name", container_name,

        "--network", "none",

        "--memory", SANDBOX_MEMORY,

        "--memory-swap", SANDBOX_MEMORY,

        "--cpus", SANDBOX_CPUS,

        "--pids-limit", SANDBOX_PID_LIMIT,

        "--read-only",

        "--cap-drop", "ALL",

        "--security-opt",
        "no-new-privileges=true",

        "--user", "1000:1000",

        "--tmpfs",
        "/tmp:rw,noexec,nosuid,size=64m",

        "--mount",
        (
            f"type=bind,source={workspace},"
            "target=/workspace,readonly"
        ),

        "--workdir", "/workspace",

        SANDBOX_IMAGE,

        *command
    ]

    logger.info(
        "Docker sandbox started | container=%s",
        container_name
    )

    try:

        result = subprocess.run(
            docker_command,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=timeout
        )

        logger.info(
            "Docker sandbox completed | exit_code=%s",
            result.returncode
        )

        return {
            "passed": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr
        }

    except subprocess.TimeoutExpired:

        logger.warning(
            "Docker sandbox timed out | container=%s",
            container_name
        )

        return {
            "passed": False,
            "stdout": "",
            "stderr": "Sandbox execution timed out."
        }

    except OSError as error:

        return {
            "passed": False,
            "stdout": "",
            "stderr": f"Sandbox execution failed: {error}"
        }

    finally:

        remove_container(container_name)