import { useState } from 'react'

import {
    ShieldCheck,
    MessageSquare,
    AlertTriangle,
    CheckCircle2,
    XCircle,
    LoaderCircle,
} from 'lucide-react'

import type {
    PendingInterrupt,
} from '../types/workflow'

interface HumanDecisionProps {
    interrupt: PendingInterrupt
    busy: boolean

    onResume: (response: boolean | string) => void
}

export default function HumanDecision({
    interrupt,
    busy,
    onResume,
}: HumanDecisionProps) {

    const [answer, setAnswer] = useState('')

    return (
        <section className="bg-amber-50 border border-amber-200 rounded-2xl p-6">

            <div className="flex items-center gap-3">

                <div className="bg-amber-100 text-amber-700 rounded-xl p-3">

                    <ShieldCheck size={25} />

                </div>

                <div>

                    <h3 className="font-semibold text-lg text-amber-900">
                        Human input required
                    </h3>

                    <p className="text-sm text-amber-700">
                        The AI team is waiting for your decision.
                    </p>

                </div>

            </div>

            {interrupt.question && (

                <p className="mt-5 text-amber-900">

                    {interrupt.question}

                </p>

            )}

            {interrupt.type === 'delivery_approval' && (

                <>

                    <p className="text-sm text-amber-800 mt-3 whitespace-pre-wrap">

                        {interrupt.supervisor_summary}

                    </p>

                    <div className="flex flex-wrap gap-3 mt-5">

                        <button
                            disabled={busy}
                            onClick={() => onResume(true)}
                            className="flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl px-5 py-3 font-medium disabled:opacity-50"
                        >

                            <CheckCircle2 size={19} />

                            Approve Delivery

                        </button>

                        <button
                            disabled={busy}
                            onClick={() => {
                                if (window.confirm(
                                    'Reject this software delivery?'
                                )) {
                                    onResume(false)
                                }
                            }}
                            className="flex items-center gap-2 bg-white border border-red-200 text-red-700 hover:bg-red-50 rounded-xl px-5 py-3 font-medium disabled:opacity-50"
                        >

                            <XCircle size={19} />

                            Reject Delivery

                        </button>

                    </div>

                </>

            )}

            {interrupt.type === 'requirement_clarification' && (

                <form
                    className="mt-5"
                    onSubmit={(event) => {
                        event.preventDefault()

                        if (!busy && answer.trim()) {
                            onResume(answer.trim())
                        }
                    }}
                >

                    <textarea
                        value={answer}
                        disabled={busy}
                        maxLength={5000}
                        rows={4}
                        onChange={(event) =>
                            setAnswer(event.target.value)
                        }
                        placeholder="Provide the additional requirement details..."
                        className="bg-white border border-amber-200 rounded-xl p-4 w-full focus:outline-none focus:ring-2 focus:ring-indigo-400"
                    />

                    <button
                        type="submit"
                        disabled={busy || !answer.trim()}
                        className="mt-3 flex items-center gap-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl px-5 py-3 font-medium disabled:opacity-50"
                    >

                        <MessageSquare size={18} />

                        Submit Clarification

                    </button>

                </form>

            )}

            {interrupt.type === 'dependency_decision' && (

                <div className="mt-5">

                    <p className="text-sm text-amber-800">

                        This workflow requires a dependency decision.
                        Host-side package installation is not
                        permitted through this interface.

                    </p>

                    {Boolean(interrupt.missing_dependencies) && (

                        <pre className="mt-3 bg-white rounded-lg p-3 text-xs overflow-auto">

                            {JSON.stringify(
                                interrupt.missing_dependencies,
                                null,
                                2
                            )}

                        </pre>

                    )}

                    <button
                        disabled={busy}
                        onClick={() => onResume('CANCEL')}
                        className="flex items-center gap-2 bg-red-600 text-white rounded-xl px-5 py-3 mt-4 disabled:opacity-50"
                    >

                        <AlertTriangle size={18} />

                        Cancel Dependency Resolution

                    </button>

                </div>

            )}

            {![
                'delivery_approval',
                'requirement_clarification',
                'dependency_decision',
            ].includes(interrupt.type) && (

                <p className="text-sm text-red-700 mt-4">
                    Unsupported interrupt type.
                    This decision cannot be submitted through the UI.
                </p>

            )}

            {busy && (

                <div className="flex items-center gap-2 text-sm text-amber-700 mt-4">

                    <LoaderCircle
                        className="animate-spin"
                        size={17}
                    />

                    Processing your response...

                </div>

            )}

        </section>
    )
}