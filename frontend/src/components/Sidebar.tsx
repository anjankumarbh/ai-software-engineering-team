import {
    Bot,
    LayoutDashboard,
    Plus,
    Settings,
    FolderOpen,
    Circle,
    BarChart3,

} from 'lucide-react'

import type {
    WorkflowSummary,
} from '../types/workflow'

interface SidebarProps {
    workflows: WorkflowSummary[]
    connected: boolean
    busy: boolean
    selectedId: string | null

    onDashboard: () => void
    onNewProject: () => void
    onSettings: () => void
    onSelectWorkflow: (id: string) => void
    onAnalytics: () => void
}

export default function Sidebar({
    workflows,
    connected,
    busy,
    selectedId,
    onDashboard,
    onNewProject,
    onAnalytics,
    onSettings,
    onSelectWorkflow,
}: SidebarProps) {

    return (
        <aside className="w-full md:w-72 md:sticky md:top-0 md:h-screen bg-[#111827] text-white flex flex-col p-5 shrink-0">

            <div className="flex items-center gap-3 mb-8">

                <div className="bg-indigo-600 rounded-xl p-3">
                    <Bot size={25} />
                </div>

                <div>
                    <h1 className="font-bold text-lg">
                        AI Studio
                    </h1>

                    <p className="text-xs text-slate-400">
                        Software Engineering Team
                    </p>
                </div>

            </div>

            <button
                disabled={busy}
                onClick={onNewProject}
                className="flex items-center justify-center gap-2 bg-indigo-600 hover:bg-indigo-500 rounded-xl py-3 font-medium disabled:opacity-50 transition"
            >
                <Plus size={19} />
                New Project
            </button>

            <nav className="space-y-2 mt-7">

                <button
                    onClick={onDashboard}
                    disabled={busy}
                    className="flex items-center gap-3 w-full rounded-lg px-3 py-3 hover:bg-slate-800"
                >
                    <LayoutDashboard size={19} />
                    Dashboard
                </button>

                <button
                    onClick={onAnalytics}
                    disabled={busy || !connected}
                    className="flex items-center gap-3 w-full rounded-lg px-3 py-3 hover:bg-slate-800 disabled:opacity-50"
                >

                    <BarChart3 size={19} />

                    Analytics

                </button>

                <button
                    onClick={onSettings}
                    disabled={busy}
                    className="flex items-center gap-3 w-full rounded-lg px-3 py-3 hover:bg-slate-800"
                >
                    <Settings size={19} />
                    Settings
                </button>

            </nav>

            <div className="border-t border-slate-700 mt-6 pt-6 flex-1 overflow-y-auto">

                <div className="flex items-center gap-2 text-xs tracking-wider text-slate-400 mb-4">
                    <FolderOpen size={16} />
                    RECENT PROJECTS
                </div>

                {workflows.length === 0 && (
                    <p className="text-sm text-slate-500">
                        No projects available
                    </p>
                )}

                <div className="space-y-2">

                    {[...workflows].reverse().map((workflow) => (

                        <button
                            key={workflow.thread_id}
                            disabled={busy}
                            onClick={() =>
                                onSelectWorkflow(
                                    workflow.thread_id
                                )
                            }
                            className={`w-full rounded-lg p-3 text-left hover:bg-slate-800 ${
                                selectedId === workflow.thread_id
                                    ? 'bg-slate-800 ring-1 ring-indigo-500'
                                    : ''
                            }`}
                        >

                            <p className="text-sm text-slate-200 line-clamp-2">
                                {workflow.user_request}
                            </p>

                            <div className="flex items-center gap-2 mt-2">

                                <Circle
                                    size={9}
                                    className={
                                        workflow.execution_status === 'CANCELLED'
                                            ? 'fill-slate-400 text-slate-400'
                                            : workflow.delivery_status === 'DELIVERED'
                                                ? 'fill-emerald-400 text-emerald-400'
                                                : 'fill-amber-400 text-amber-400'
                                    }
                                />

                                <span className="text-xs text-slate-400">

                                    {workflow.execution_status === 'CANCELLED'
                                        ? 'CANCELLED'
                                        : workflow.delivery_status === 'DELIVERED'
                                            ? 'DELIVERED'
                                            : workflow.execution_status}

                                </span>

                            </div>

                        </button>

                    ))}

                </div>

            </div>

            <div className="border-t border-slate-700 pt-5 mt-5">

                <div className="flex items-center gap-2">

                    <div
                        className={`w-2.5 h-2.5 rounded-full ${
                            connected
                                ? 'bg-emerald-400'
                                : 'bg-slate-500'
                        }`}
                    />

                    <span className="text-sm text-slate-300">

                        {connected
                            ? 'Backend connected'
                            : 'Backend disconnected'}

                    </span>

                </div>

                <p className="text-xs text-slate-500 mt-2">
                    AI Studio · Version 1.0
                </p>

            </div>

        </aside>
    )
}