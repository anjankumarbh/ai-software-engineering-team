import { useState } from 'react'

import {
    ClipboardList,
    Network,
    Code2,
    ScanEye,
    FlaskConical,
    ShieldCheck,
    CheckCircle2,
    MinusCircle,
    RotateCcw,
    XCircle,
} from 'lucide-react'

import CodeViewer from './CodeViewer'
import HumanDecision from './HumanDecision'
import ProjectHistory from './ProjectHistory'

import type {
    WorkflowResponse,
} from '../types/workflow'

interface WorkflowResultProps {
    workflow: WorkflowResponse
    busy: boolean

    history: unknown
    historyLoaded: boolean

    onLoadHistory: () => void
    onResume: (response: boolean | string) => void
    onCancel: () => void
    onRecover: () => void
}

type WorkspaceTab =
    | 'agents'
    | 'code'
    | 'history'

export default function WorkflowResult({
    workflow,
    busy,
    history,
    historyLoaded,
    onLoadHistory,
    onResume,
    onCancel,
    onRecover,
}: WorkflowResultProps) {

    const [tab, setTab] =
        useState<WorkspaceTab>('agents')

    const agents = [
        {
            name: 'Requirement Agent',
            icon: ClipboardList,
            content: workflow.clarified_request,
        },
        {
            name: 'Design Agent',
            icon: Network,
            content: workflow.implementation_plan,
        },
        {
            name: 'Developer Agent',
            icon: Code2,
            content: workflow.development_explanation,
        },
        {
            name: 'Reviewer Agent',
            icon: ScanEye,
            content: workflow.review_feedback,
        },
        {
            name: 'Tester Agent',
            icon: FlaskConical,
            content: workflow.test_feedback,
        },
        {
            name: 'Supervisor Agent',
            icon: ShieldCheck,
            content: workflow.supervisor_summary,
        },
    ]

    const qualityChecks = [
        {
            label: 'Code Validation',
            passed: workflow.development_output_valid,
            success: 'Passed',
        },
        {
            label: 'Code Review',
            passed: workflow.review_approved,
            success: 'Approved',
        },
        {
            label: 'Automated Tests',
            passed: workflow.tests_passed,
            success: 'Passed',
        },
    ]

    const cancelled =
        workflow.execution_status === 'CANCELLED'

    const unfinished = [
        'WAITING_FOR_HUMAN',
        'RECOVERY_REQUIRED',
        'NOT_STARTED',
    ].includes(workflow.execution_status)

    const recoverable =
        workflow.execution_status === 'RECOVERY_REQUIRED' &&
        workflow.pending_nodes.length > 0 &&
        workflow.pending_nodes.every((node) =>
            ['requirement_agent', 'design_agent'].includes(node)
        )

    const statusColor =
        cancelled
            ? 'bg-slate-100 text-slate-700'
            : workflow.execution_status === 'WAITING_FOR_HUMAN'
                ? 'bg-amber-100 text-amber-800'
                : workflow.delivery_status === 'DELIVERED'
                    ? 'bg-emerald-100 text-emerald-700'
                    : workflow.execution_status === 'RECOVERY_REQUIRED'
                        ? 'bg-red-100 text-red-700'
                        : 'bg-indigo-100 text-indigo-700'

    return (
        <section className="space-y-6">

            <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">

                <div className="flex flex-wrap justify-between items-start gap-4">

                    <div>

                        <p className="text-indigo-600 text-xs font-semibold tracking-widest">
                            PROJECT WORKSPACE
                        </p>

                        <h2 className="text-2xl font-bold mt-2">
                            Workflow Results
                        </h2>

                        <p className="text-xs text-slate-500 mt-2">

                            {workflow.thread_id}

                        </p>

                    </div>

                    <span className={`rounded-full px-4 py-2 text-xs font-semibold ${statusColor}`}>

                        {workflow.execution_status.replaceAll('_', ' ')}

                    </span>

                </div>

                <p className="mt-5 text-slate-700 whitespace-pre-wrap break-words">

                    {workflow.user_request}

                </p>

                <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mt-5">

                    {[
                        ['Workflow', workflow.workflow_status],
                        ['Delivery', workflow.delivery_status],
                        ['Version', workflow.project_version],
                        ['Retries', workflow.retry_count],
                    ].map(([label, value]) => (

                        <div
                            key={label}
                            className="bg-slate-50 rounded-xl p-4"
                        >

                            <p className="text-xs text-slate-500">

                                {label}

                            </p>

                            <p className="font-semibold text-sm mt-2 break-words">

                                {value}

                            </p>

                        </div>

                    ))}

                </div>

                {cancelled && (

                    <p className="mt-4 text-sm text-slate-500">

                        This session was cancelled.
                        Workflow and delivery values reflect
                        the last saved checkpoint.

                    </p>

                )}

                {unfinished && (

                    <div className="flex flex-wrap gap-3 mt-5">

                        {recoverable && (

                            <button
                                disabled={busy}
                                onClick={onRecover}
                                className="flex items-center gap-2 bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-3 rounded-xl text-sm disabled:opacity-50"
                            >

                                <RotateCcw size={17} />

                                Recover Workflow

                            </button>

                        )}

                        <button
                            disabled={busy}
                            onClick={() => {

                                if (window.confirm(
                                    'Cancel this unfinished workflow? Saved history will be preserved.'
                                )) {

                                    onCancel()

                                }

                            }}
                            className="flex items-center gap-2 border border-red-200 text-red-700 hover:bg-red-50 px-4 py-3 rounded-xl text-sm disabled:opacity-50"
                        >

                            <XCircle size={17} />

                            Cancel Workflow

                        </button>

                    </div>

                )}

                {workflow.execution_status === 'RECOVERY_REQUIRED'
                    && !recoverable && (

                    <p className="text-sm text-amber-700 mt-4">

                        Recovery is not supported from this
                        execution stage. Cancel this workflow
                        and create a new project if necessary.

                    </p>

                )}

            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">

                {qualityChecks.map((check) => (

                    <div
                        key={check.label}
                        className="bg-white border border-slate-200 rounded-2xl p-5"
                    >

                        <p className="text-sm text-slate-500">

                            {check.label}

                        </p>

                        <div className="flex items-center gap-2 mt-3">

                            {check.passed ? (

                                <>

                                    <CheckCircle2
                                        size={22}
                                        className="text-emerald-600"
                                    />

                                    <span className="font-semibold text-emerald-700">

                                        {check.success}

                                    </span>

                                </>

                            ) : (

                                <>

                                    <MinusCircle
                                        size={22}
                                        className="text-slate-400"
                                    />

                                    <span className="text-sm text-slate-500">
                                        Not confirmed
                                    </span>

                                </>

                            )}

                        </div>

                    </div>

                ))}

            </div>

            <div className="flex flex-wrap gap-2 bg-white border border-slate-200 rounded-xl p-2">

                {([
                    ['agents', 'Agent Results'],
                    ['code', 'Generated Code'],
                    ['history', 'Version History'],
                ] as const).map(([id, label]) => (

                    <button
                        key={id}
                        onClick={() => setTab(id)}
                        className={`rounded-lg px-4 py-3 text-sm font-medium ${
                            tab === id
                                ? 'bg-indigo-50 text-indigo-700'
                                : 'text-slate-600 hover:bg-slate-50'
                        }`}
                    >

                        {label}

                    </button>

                ))}

            </div>

            {tab === 'agents' && (

                <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-3">

                    {agents.map((agent) => (

                        <details
                            key={agent.name}
                            className="bg-slate-50 border border-slate-200 rounded-xl"
                        >

                            <summary className="flex items-center gap-3 cursor-pointer p-4">

                                <agent.icon
                                    size={21}
                                    className="text-indigo-600"
                                />

                                <span className="font-medium">

                                    {agent.name}

                                </span>

                                <span className="ml-auto text-xs text-slate-500">

                                    {agent.content
                                        ? 'Result available'
                                        : 'No result'}

                                </span>

                            </summary>

                            <div className="px-4 pb-4 whitespace-pre-wrap break-words text-sm text-slate-700">

                                {agent.content ||
                                    'No result available for this agent.'}

                            </div>

                        </details>

                    ))}

                    {workflow.design_edge_cases.length > 0 && (

                        <details className="bg-slate-50 border border-slate-200 rounded-xl">

                            <summary className="cursor-pointer p-4 font-medium">

                                Design Edge Cases

                            </summary>

                            <ul className="list-disc pl-9 pr-4 pb-4 text-sm text-slate-600 space-y-2">

                                {workflow.design_edge_cases.map(
                                    (edgeCase, index) => (

                                        <li key={index}>

                                            {edgeCase}

                                        </li>

                                    )
                                )}

                            </ul>

                        </details>

                    )}

                    {workflow.validation_feedback && (

                        <div className="rounded-xl bg-amber-50 p-4 text-sm text-amber-800 whitespace-pre-wrap">

                            <strong>Validation feedback:</strong>

                            <p className="mt-2">

                                {workflow.validation_feedback}

                            </p>

                        </div>

                    )}

                    <p className="text-sm text-slate-500">

                        Dependency status: {workflow.dependency_status || 'Not available'}

                    </p>

                </div>

            )}

            {tab === 'code' && (

                <CodeViewer
                    key={`${workflow.thread_id}-${workflow.project_version}`}
                    files={workflow.generated_files}
                />

            )}

            {tab === 'history' && (

                <ProjectHistory
                    history={history}
                    loaded={historyLoaded}
                    busy={busy}
                    onLoad={onLoadHistory}
                />

            )}

            {!cancelled &&
                workflow.execution_status === 'WAITING_FOR_HUMAN' &&
                workflow.pending_interrupt && (

                <HumanDecision
                    key={`${workflow.thread_id}-${workflow.pending_interrupt.type}-${workflow.pending_interrupt.question}`}
                    interrupt={workflow.pending_interrupt}
                    busy={busy}
                    onResume={onResume}
                />

            )}

            {workflow.delivery_status === 'DELIVERED'
                && !cancelled && (

                <div className="flex items-center gap-3 bg-emerald-50 border border-emerald-200 rounded-xl p-5 text-emerald-800">

                    <CheckCircle2 size={25} />

                    <div>

                        <p className="font-semibold">
                            Software successfully delivered
                        </p>

                        <p className="text-sm mt-1">

                            Human approval has been recorded.

                        </p>

                    </div>

                </div>

            )}

        </section>
    )
}