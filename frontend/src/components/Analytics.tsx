import {
    BarChart3,
    Activity,
    RefreshCw,
    TrendingUp,
} from 'lucide-react'

import type {
    MetricsResponse,
} from '../types/workflow'

interface AnalyticsProps {
    metrics: MetricsResponse | null
    busy: boolean

    onRefresh: () => void
}

function formatLabel(key: string): string {

    return key
        .replaceAll('_', ' ')
        .replace(/\b\w/g, (letter) =>
            letter.toUpperCase()
        )
}

function formatValue(value: unknown): string {

    if (typeof value === 'number') {

        return Number.isInteger(value)
            ? String(value)
            : value.toFixed(2)
    }

    if (typeof value === 'boolean') {

        return value ? 'Yes' : 'No'
    }

    if (value === null || value === undefined) {

        return '—'
    }

    return String(value)
}

export default function Analytics({
    metrics,
    busy,
    onRefresh,
}: AnalyticsProps) {

    const entries = Object.entries(metrics || {})

    const scalarMetrics = entries.filter(
        ([, value]) =>
            typeof value === 'number' ||
            typeof value === 'string' ||
            typeof value === 'boolean' ||
            value === null
    )

    return (
        <div className="space-y-6">

            <section className="flex flex-wrap items-center justify-between gap-3">

                <div>

                    <p className="text-indigo-600 text-xs tracking-widest font-semibold">
                        PERFORMANCE INSIGHTS
                    </p>

                    <h2 className="text-3xl font-bold mt-2">
                        Evaluation Analytics
                    </h2>

                    <p className="text-sm text-slate-500 mt-2">

                        Understand how your AI team performs
                        across recorded workflow evaluations.

                    </p>

                </div>

                <button
                    disabled={busy}
                    onClick={onRefresh}
                    className="bg-white flex items-center gap-2 border border-slate-200 px-4 py-3 rounded-xl text-sm disabled:opacity-50"
                >

                    <RefreshCw
                        size={18}
                        className={busy ? 'animate-spin' : ''}
                    />

                    Refresh Metrics

                </button>

            </section>

            {!metrics && (

                <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center">

                    <BarChart3
                        size={40}
                        className="mx-auto text-slate-400 mb-3"
                    />

                    <p className="text-slate-600">

                        Evaluation metrics have not been loaded.

                    </p>

                </div>

            )}

            {metrics && (

                <>

                    <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">

                        {scalarMetrics.map(([key, value]) => (

                            <div
                                key={key}
                                className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm"
                            >

                                <div className="bg-indigo-50 text-indigo-600 rounded-xl p-3 w-fit">

                                    <Activity size={22} />

                                </div>

                                <p className="text-sm text-slate-500 mt-4">

                                    {formatLabel(key)}

                                </p>

                                <p className="text-2xl font-bold mt-2 break-all">

                                    {formatValue(value)}

                                </p>

                            </div>

                        ))}

                    </section>

                    <section className="bg-white border border-slate-200 rounded-2xl p-6">

                        <div className="flex items-center gap-2 mb-4">

                            <TrendingUp
                                size={20}
                                className="text-indigo-600"
                            />

                            <h3 className="font-semibold">
                                Backend Evaluation Data
                            </h3>

                        </div>

                        <pre className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-xs whitespace-pre-wrap break-all overflow-auto">

                            {JSON.stringify(metrics, null, 2)}

                        </pre>

                    </section>

                    <p className="text-xs text-slate-500">

                        Metrics are based on recorded workflow
                        evaluations, not an independent benchmark.

                    </p>

                </>

            )}

        </div>
    )
}