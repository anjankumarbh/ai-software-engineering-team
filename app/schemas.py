from pydantic import BaseModel
from typing import Literal

class FileReport(BaseModel):
    file_name: str
    exists: bool
    size_bytes: int | None
    contents: str | None

class DirectoryReport(BaseModel):
    directory_path: str
    files: list[str]
    file_count: int

class ReviewResult(BaseModel):
    approved: bool
    feedback: str

class DependencySpec(BaseModel):
    package_name: str
    import_name: str
    purpose: str

class ProjectFile(BaseModel):
    path: str
    content: str

class DevelopmentResult(BaseModel):
    files: list[ProjectFile]
    explanation: str
    dependencies: list[DependencySpec]
    test_framework: Literal["unittest", "pytest"]

class TestResult(BaseModel):
    tests_passed: bool
    feedback: str

class SupervisorResult(BaseModel):
    summary: str
    ready_for_delivery: bool

class RequirementResult(BaseModel):
    clarified_requirement: str
    needs_clarification: bool
    clarification_question: str | None

class DesignResult(BaseModel):
    implementation_plan: str
    edge_cases: list[str]

class MemoryResult(BaseModel):
    should_remember: bool
    memories: list[str]

    

