import {
    FolderOpen,
    CheckCircle2,
    Clock3,
    Sparkles,
    ArrowRight,
    LoaderCircle,
} from 'lucide-react'

import type {
    WorkflowSummary,
} from '../types/workflow'

interface DashboardProps {
    workflows: WorkflowSummary[]
    requirement: string
    connected: boolean
    busy: boolean

    onRequirementChange: (value: string) => void
    onStart: () => void
}

export default function Dashboard({
    workflows,
    requirement,
    connected,
    busy,
    onRequirementChange,
    onStart,
}: DashboardProps) {

    const delivered = workflows.filter(
        (item) => item.delivery_status === 'DELIVERED'
    ).length

    const pending = workflows.filter(
        (item) =>
            item.execution_status === 'WAITING_FOR_HUMAN' ||
            item.execution_status === 'RECOVERY_REQUIRED'
    ).length

    const stats = [
        {
            label: 'Total Projects',
            value: workflows.length,
            icon: FolderOpen,
            color: 'text-indigo-600 bg-indigo-50',
        },
        {
            label: 'Delivered',
            value: delivered,
            icon: CheckCircle2,
            color: 'text-emerald-600 bg-emerald-50',
        },
        {
            label: 'Pending Projects',
            value: pending,
            icon: Clock3,
            color: 'text-amber-600 bg-amber-50',
        },
    ]

    return (
        <div className="space-y-7">

            <section>

                <p className="text-indigo-600 text-xs tracking-widest font-semibold mb-2">
                    YOUR AI ENGINEERING WORKSPACE
                </p>

                <h2 className="text-3xl font-bold text-slate-900">
                    Build something intelligent.
                </h2>

                <p className="text-slate-500 mt-2">
                    Turn your requirements into reviewed
                    and tested software with your AI team.
                </p>

            </section>

            <section className="grid grid-cols-1 sm:grid-cols-3 gap-4">

                {stats.map((stat) => (

                    <div
                        key={stat.label}
                        className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm"
                    >

                        <div className={`w-11 h-11 rounded-xl flex items-center justify-center mb-4 ${stat.color}`}>

                            <stat.icon size={22} />

                        </div>

                        <p className="text-sm text-slate-500">
                            {stat.label}
                        </p>

                        <p className="text-3xl font-bold text-slate-900 mt-1">

                            {connected ? stat.value : '—'}

                        </p>

                    </div>

                ))}

            </section>

            <section className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">

                <div className="flex items-center gap-3">

                    <div className="bg-indigo-50 text-indigo-600 p-3 rounded-xl">
                        <Sparkles size={24} />
                    </div>

                    <div>

                        <h3 className="text-xl font-semibold">
                            Create a new project
                        </h3>

                        <p className="text-sm text-slate-500 mt-1">
                            Describe what you want your AI team to build.
                        </p>

                    </div>

                </div>

                <form
                    className="mt-6"
                    onSubmit={(event) => {
                        event.preventDefault()

                        if (
                            connected &&
                            !busy &&
                            requirement.trim().length >= 10
                        ) {
                            onStart()
                        }
                    }}
                >

                    <textarea
                        value={requirement}
                        disabled={busy}
                        onChange={(event) =>
                            onRequirementChange(
                                event.target.value
                            )
                        }
                        maxLength={5000}
                        rows={6}
                        placeholder="For example: Create a Python REST API calculator with input validation and automated tests..."
                        className="w-full rounded-xl border border-slate-200 bg-slate-50 p-4 text-slate-800 resize-y focus:outline-none focus:ring-2 focus:ring-indigo-400"
                    />

                    <div className="flex flex-wrap items-center justify-between gap-3 mt-4">

                        <span className="text-xs text-slate-500">
                            {requirement.length}/5000 characters
                        </span>

                        <button
                            type="submit"
                            disabled={
                                !connected ||
                                busy ||
                                requirement.trim().length < 10
                            }
                            className="bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl px-6 py-3 flex items-center gap-3 font-medium disabled:opacity-50 disabled:cursor-not-allowed transition"
                        >

                            {busy ? (

                                <>
                                    <LoaderCircle
                                        className="animate-spin"
                                        size={19}
                                    />
                                    Processing...
                                </>

                            ) : (

                                <>
                                    Start AI Team
                                    <ArrowRight size={19} />
                                </>

                            )}

                        </button>

                    </div>

                </form>

                {!connected && (

                    <p className="text-sm text-amber-700 bg-amber-50 rounded-lg p-3 mt-4">
                        Connect to the backend using Settings
                        before creating a project.
                    </p>

                )}

            </section>

            <section className="bg-slate-900 rounded-2xl p-6 text-white">

                <h3 className="font-semibold text-lg">
                    Your AI engineering team
                </h3>

                <p className="text-sm text-slate-400 mt-2">
                    Specialized agents collaborate throughout
                    the software development lifecycle.
                </p>

                <div className="flex flex-wrap gap-2 mt-5">

                    {[
                        'Requirement',
                        'Design',
                        'Developer',
                        'Reviewer',
                        'Tester',
                        'Supervisor',
                        'Memory',
                    ].map((agent) => (

                        <span
                            key={agent}
                            className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-300"
                        >
                            {agent}
                        </span>

                    ))}

                </div>

            </section>

        </div>
    )
}