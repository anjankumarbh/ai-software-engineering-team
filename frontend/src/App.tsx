import { useState } from 'react'

import {
    KeyRound,
    RefreshCw,
    AlertCircle,
    LoaderCircle,
    ShieldCheck,
} from 'lucide-react'

import Sidebar from './components/Sidebar'
import Dashboard from './components/Dashboard'
import WorkflowResult from './components/WorkflowResult'

import { api } from './services/api'

import type {
    WorkflowSummary,
    WorkflowResponse,
    MetricsResponse,
} from './types/workflow'
import Analytics from './components/Analytics'

function App() {

    const [apiKey, setApiKey] = useState('')
    const [draftKey, setDraftKey] = useState('')

    const [connected, setConnected] = useState(false)
    const [busy, setBusy] = useState(false)
    const [error, setError] = useState('')

    const [page, setPage] = useState<
        'dashboard' | 'settings' | 'workflow' | 'analytics'
    >('settings')

    const [requirement, setRequirement] = useState('')

    const [workflows, setWorkflows] =
        useState<WorkflowSummary[]>([])

    const [selectedWorkflow, setSelectedWorkflow] =
        useState<WorkflowResponse | null>(null)

    const [history, setHistory] =
        useState<unknown>(null)

    const [historyLoaded, setHistoryLoaded] =
        useState(false)

    const [metrics, setMetrics] =
        useState<MetricsResponse | null>(null)

    function getErrorMessage(value: unknown): string {

        return value instanceof Error
            ? value.message
            : 'An unexpected error occurred.'
    }

    async function connectBackend() {

        const key = draftKey.trim()

        if (!key || busy) return

        setBusy(true)
        setError('')
        setConnected(false)
        setApiKey('')
        setWorkflows([])
        setSelectedWorkflow(null)
        setHistory(null)
        setHistoryLoaded(false)
        setMetrics(null)

        try {

            await api.health(key)

            const sessions = await api.listWorkflows(key)

            setWorkflows(sessions)
            setApiKey(key)
            setDraftKey('')
            setConnected(true)
            setPage('dashboard')

        } catch (err) {

            setError(getErrorMessage(err))

        } finally {

            setBusy(false)

        }
    }

    async function refreshWorkflows() {

        if (!connected || busy) return

        setBusy(true)
        setError('')

        try {

            const sessions = await api.listWorkflows(apiKey)

            setWorkflows(sessions)

            if (selectedWorkflow) {

                const result = await api.getWorkflow(
                    apiKey,
                    selectedWorkflow.thread_id
                )

                setSelectedWorkflow(result)
            }

        } catch (err) {

            setError(getErrorMessage(err))

        } finally {

            setBusy(false)

        }
    }

    async function startWorkflow() {

        if (
            !connected ||
            busy ||
            requirement.trim().length < 10
        ) return

        setBusy(true)
        setError('')

        try {

            const result = await api.startWorkflow(
                apiKey,
                requirement.trim()
            )

            setSelectedWorkflow(result)
            setHistory(null)
            setHistoryLoaded(false)
            setPage('workflow')
            setRequirement('')

            const sessions = await api.listWorkflows(apiKey)

            setWorkflows(sessions)

        } catch (err) {

            const originalError = getErrorMessage(err)

            try {

                const sessions = await api.listWorkflows(
                    apiKey
                )

                setWorkflows(sessions)

                setError(
                    originalError +
                    ' Project history has been refreshed. ' +
                    'Check for an existing workflow before retrying.'
                )

            } catch {

                setError(
                    originalError +
                    ' Unable to refresh project history.'
                )

            }

        }finally {

            setBusy(false)

        }
    }

    async function selectWorkflow(threadId: string) {

        if (!connected || busy) return

        setBusy(true)
        setError('')

        try {

            const result = await api.getWorkflow(
                apiKey,
                threadId
            )

            setSelectedWorkflow(result)
            setHistory(null)
            setHistoryLoaded(false)
            setPage('workflow')

        } catch (err) {

            setError(getErrorMessage(err))

        } finally {

            setBusy(false)

        }
    }

    function newProject() {

        setSelectedWorkflow(null)
        setHistory(null)
        setHistoryLoaded(false)
        setRequirement('')
        setError('')
        setPage('dashboard')
    }

    function disconnectBackend() {

        setConnected(false)
        setApiKey('')
        setDraftKey('')
        setWorkflows([])
        setSelectedWorkflow(null)
        setRequirement('')
        setError('')
        setPage('settings')
        setHistory(null)
        setHistoryLoaded(false)
        setMetrics(null)
    }

  async function loadProjectHistory() {

      if (!connected || !selectedWorkflow || busy) return

      setBusy(true)
      setError('')

      try {

          const result = await api.getHistory(
              apiKey,
              selectedWorkflow.thread_id
          )

          setHistory(result)
          setHistoryLoaded(true)

      } catch (err) {

          setError(getErrorMessage(err))

      } finally {

          setBusy(false)

      }
  }


  async function loadAnalytics() {

      if (!connected || busy) return

      setBusy(true)
      setError('')
      setPage('analytics')

      try {

          const result = await api.getMetrics(apiKey)

          setMetrics(result)

      } catch (err) {

          setError(getErrorMessage(err))

      } finally {

          setBusy(false)

      }
  }


  async function executeWorkflowAction(
    action: () => Promise<WorkflowResponse>
) {

    if (!connected || busy || !selectedWorkflow) return

    const threadId = selectedWorkflow.thread_id

    setBusy(true)
    setError('')

    try {

        const result = await action()

        setSelectedWorkflow(result)
        setHistory(null)
        setHistoryLoaded(false)

        setPage('workflow')

        const sessions = await api.listWorkflows(
            apiKey
        )

        setWorkflows(sessions)

    } catch (err) {

        const originalError = getErrorMessage(err)

        try {

            const latestWorkflow = await api.getWorkflow(
                apiKey,
                threadId
            )

            setSelectedWorkflow(latestWorkflow)

            setHistory(null)
            setHistoryLoaded(false)

            setPage('workflow')

            const sessions = await api.listWorkflows(
                apiKey
            )

            setWorkflows(sessions)

            setError(
                originalError +
                ' The latest workflow state has been refreshed.'
            )

        } catch {

            setError(
                originalError +
                ' Unable to refresh the workflow state. ' +
                'Please reconnect or refresh manually.'
            )

        }

    } finally {

        setBusy(false)

    }
}


  async function resumeWorkflow(
      response: boolean | string
  ) {

      if (!selectedWorkflow) return

      await executeWorkflowAction(() =>
          api.resumeWorkflow(
              apiKey,
              selectedWorkflow.thread_id,
              response
          )
      )
  }


  async function cancelWorkflow() {

      if (!selectedWorkflow) return

      await executeWorkflowAction(() =>
          api.cancelWorkflow(
              apiKey,
              selectedWorkflow.thread_id
          )
      )
  }


  async function recoverWorkflow() {

      if (!selectedWorkflow) return

      await executeWorkflowAction(() =>
          api.recoverWorkflow(
              apiKey,
              selectedWorkflow.thread_id
          )
      )
  }

    return (
        <div className="min-h-screen bg-[#f5f7fb] flex flex-col md:flex-row text-slate-800">

            <Sidebar
                workflows={workflows}
                connected={connected}
                busy={busy}
                selectedId={
                    selectedWorkflow?.thread_id || null
                }
                onDashboard={() => {
                    setSelectedWorkflow(null)
                    setPage('dashboard')
                }}
                onAnalytics={() => {
                    void loadAnalytics()
                }}
                onNewProject={newProject}
                onSettings={() => setPage('settings')}
                onSelectWorkflow={selectWorkflow}
            />

            <main className="flex-1 min-w-0">

                <header className="bg-white border-b border-slate-200 px-5 md:px-8 py-5 flex items-center justify-between gap-3">

                    <div>

                        <p className="text-xs font-medium text-indigo-600">
                            AI STUDIO
                        </p>

                        <h1 className="font-semibold text-lg">
                            AI Software Engineering Team
                        </h1>

                    </div>

                    <button
                        disabled={!connected || busy}
                        onClick={refreshWorkflows}
                        className="flex items-center gap-2 border border-slate-200 rounded-xl px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-50"
                    >

                        <RefreshCw
                            size={17}
                            className={busy ? 'animate-spin' : ''}
                        />

                        Refresh

                    </button>

                </header>

                <div className="max-w-6xl mx-auto p-5 md:p-8 space-y-6">

                    {error && (

                        <div
                            role="alert"
                            className="bg-red-50 border border-red-200 rounded-xl p-4 flex items-start gap-3 text-red-700"
                        >

                            <AlertCircle size={21} />

                            <div>

                                <p className="text-sm">
                                    {error}
                                </p>

                                <p className="text-xs mt-2">
                                    If a workflow request failed,
                                    refresh project history before
                                    submitting it again.
                                </p>

                            </div>

                        </div>

                    )}

                    {busy && (

                        <div
                            role="status"
                            className="bg-indigo-50 border border-indigo-100 rounded-xl p-4 flex items-center gap-3 text-indigo-700"
                        >

                            <LoaderCircle
                                className="animate-spin"
                                size={20}
                            />

                            <p className="text-sm">
                                Communicating with the backend.
                                Please keep this page open.
                            </p>

                        </div>

                    )}

                    {page === 'settings' && (

                        <section className="max-w-xl bg-white border border-slate-200 rounded-2xl p-7 shadow-sm">

                            <div className="bg-indigo-50 text-indigo-600 rounded-xl p-3 w-fit">

                                <KeyRound size={26} />

                            </div>

                            <h2 className="text-2xl font-bold mt-5">
                                Connect to your backend
                            </h2>

                            <p className="text-slate-500 mt-2 text-sm">
                                Enter your backend API key
                                to access your AI engineering workspace.
                            </p>

                            <form
                                onSubmit={(event) => {
                                    event.preventDefault()
                                    void connectBackend()
                                }}
                            >

                                <label
                                    htmlFor="backend-key"
                                    className="block text-sm font-medium mt-6 mb-2"
                                >
                                    Backend API Key
                                </label>

                                <input
                                    id="backend-key"
                                    type="password"
                                    autoComplete="off"
                                    value={draftKey}
                                    disabled={busy}
                                    onChange={(event) =>
                                        setDraftKey(event.target.value)
                                    }
                                    placeholder="Enter your backend API key"
                                    className="w-full rounded-xl border border-slate-200 px-4 py-3 focus:outline-none focus:ring-2 focus:ring-indigo-400"
                                />

                                <button
                                    type="submit"
                                    disabled={!draftKey.trim() || busy}
                                    className="w-full bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl py-3 font-medium mt-4 disabled:opacity-50"
                                >

                                    Connect Backend

                                </button>

                            </form>

                            {connected && (

                                <button
                                    onClick={disconnectBackend}
                                    disabled={busy}
                                    className="w-full rounded-xl border border-slate-200 py-3 mt-3 text-sm"
                                >

                                    Disconnect Backend

                                </button>

                            )}

                            <div className="flex items-start gap-2 text-xs text-slate-500 mt-5">

                                <ShieldCheck
                                    size={18}
                                    className="shrink-0"
                                />

                                Your key is retained only in
                                the current application memory.
                                It is not stored in local storage.

                            </div>

                        </section>

                    )}

                    {page === 'dashboard' && (

                        <Dashboard
                            workflows={workflows}
                            requirement={requirement}
                            connected={connected}
                            busy={busy}
                            onRequirementChange={setRequirement}
                            onStart={startWorkflow}
                        />

                    )}

                    {page === 'workflow' && selectedWorkflow && (

                          <WorkflowResult
                              key={selectedWorkflow.thread_id}
                              workflow={selectedWorkflow}
                              busy={busy}
                              history={history}
                              historyLoaded={historyLoaded}

                              onLoadHistory={() => {
                                  void loadProjectHistory()
                              }}

                              onResume={(response) => {
                                  void resumeWorkflow(response)
                              }}

                              onCancel={() => {
                                  void cancelWorkflow()
                              }}

                              onRecover={() => {
                                  void recoverWorkflow()
                              }}
                          />

                      )}
                      {page === 'analytics' && (

                            <Analytics
                                metrics={metrics}
                                busy={busy}
                                onRefresh={() => {
                                    void loadAnalytics()
                                }}
                            />

                        )}

                </div>

            </main>

        </div>
    )
}

export default App