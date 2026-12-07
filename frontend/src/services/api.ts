import type {
    WorkflowResponse,
    WorkflowSummary,
    HealthResponse,
    MetricsResponse,
} from '../types/workflow'

const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL ||
    'http://127.0.0.1:8000'

async function request<T>(
    path: string,
    apiKey: string,
    options: RequestInit = {}
): Promise<T> {

    let response: Response

    try {
        response = await fetch(`${API_BASE_URL}${path}`, {
            ...options,

            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': apiKey,
            },
        })
    } catch {
        throw new Error(
            'Unable to connect to the backend. ' +
            'Make sure FastAPI is running.'
        )
    }

    if (!response.ok) {

        const error = await response.json().catch(() => null)

        const message =
            typeof error?.message === 'string'
                ? error.message
                : typeof error?.detail === 'string'
                    ? error.detail
                    : `Request failed: HTTP ${response.status}`

        throw new Error(message)
    }

    return response.json() as Promise<T>
}

export const api = {

    health(apiKey: string) {
        return request<HealthResponse>(
            '/health',
            apiKey
        )
    },

    listWorkflows(apiKey: string) {
        return request<WorkflowSummary[]>(
            '/workflows',
            apiKey
        )
    },

    getWorkflow(apiKey: string, threadId: string) {
        return request<WorkflowResponse>(
            `/workflows/${encodeURIComponent(threadId)}`,
            apiKey
        )
    },

    startWorkflow(apiKey: string, requirement: string) {
        return request<WorkflowResponse>(
            '/workflows',
            apiKey,
            {
                method: 'POST',
                body: JSON.stringify({
                    requirement,
                }),
            }
        )
    },

    resumeWorkflow(
        apiKey: string,
        threadId: string,
        response: boolean | string
    ) {
        return request<WorkflowResponse>(
            `/workflows/${encodeURIComponent(threadId)}/resume`,
            apiKey,
            {
                method: 'POST',
                body: JSON.stringify({
                    response,
                }),
            }
        )
    },

    cancelWorkflow(apiKey: string, threadId: string) {
        return request<WorkflowResponse>(
            `/workflows/${encodeURIComponent(threadId)}/cancel`,
            apiKey,
            {
                method: 'POST',
            }
        )
    },

    recoverWorkflow(apiKey: string, threadId: string) {
        return request<WorkflowResponse>(
            `/workflows/${encodeURIComponent(threadId)}/recover`,
            apiKey,
            {
                method: 'POST',
            }
        )
    },

    getHistory(apiKey: string, threadId: string) {
        return request<unknown>(
            `/workflows/${encodeURIComponent(threadId)}/history`,
            apiKey
        )
    },

    getMetrics(apiKey: string) {
        return request<MetricsResponse>(
            '/metrics',
            apiKey
        )
    },
}