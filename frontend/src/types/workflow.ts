export interface GeneratedFile {
    path: string
    content: string
}

export interface PendingInterrupt {
    type: string
    question?: string
    supervisor_summary?: string
    missing_dependencies?: unknown
    identity_assessments?: unknown
}
export interface WorkflowSummary {
    thread_id: string
    user_request: string
    created_at: string
    execution_status: string
    workflow_status: string
    delivery_status: string
}

export interface WorkflowResponse {
    thread_id: string
    execution_status: string
    workflow_status: string
    delivery_status: string

    user_request: string
    clarified_request: string

    implementation_plan: string
    design_edge_cases: string[]

    development_explanation: string
    generated_files: GeneratedFile[]

    development_output_valid: boolean
    validation_feedback: string

    review_approved: boolean
    review_feedback: string

    tests_passed: boolean
    test_feedback: string

    retry_count: number
    project_version: number

    supervisor_summary: string
    ready_for_delivery: boolean
    human_approved: boolean

    dependency_status: string

    pending_interrupt: PendingInterrupt | null
    pending_nodes: string[]
}

export interface HealthResponse {
    service_status: string
    version: string
}

export type MetricsResponse = Record<string, unknown>