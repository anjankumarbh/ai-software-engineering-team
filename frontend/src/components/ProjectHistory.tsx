import {
    History,
    RefreshCw,
    FileCode,
    GitBranch,
} from 'lucide-react'

interface ProjectHistoryProps {
    history: unknown
    loaded: boolean
    busy: boolean

    onLoad: () => void
}

function isRecord(
    value: unknown
): value is Record<string, unknown> {

    return (
        typeof value === 'object' &&
        value !== null &&
        !Array.isArray(value)
    )
}

export default function ProjectHistory({
    history,
    loaded,
    busy,
    onLoad,
}: ProjectHistoryProps) {

    const versions = Array.isArray(history)
        ? history
        : isRecord(history) &&
          Array.isArray(history.versions)
            ? history.versions
            : isRecord(history) &&
              Array.isArray(history.history)
                ? history.history
                : []

    return (
        <section className="bg-white border border-slate-200 rounded-2xl p-6">

            <div className="flex flex-wrap items-center justify-between gap-3">

                <div className="flex items-center gap-3">

                    <div className="bg-indigo-50 text-indigo-600 rounded-xl p-3">

                        <History size={24} />

                    </div>

                    <div>

                        <h3 className="text-lg font-semibold">
                            Project Version History
                        </h3>

                        <p className="text-sm text-slate-500">
                            Review archived development versions.
                        </p>

                    </div>

                </div>

                <button
                    disabled={busy}
                    onClick={onLoad}
                    className="flex items-center gap-2 border border-slate-200 rounded-xl px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-50"
                >

                    <RefreshCw
                        size={17}
                        className={busy ? 'animate-spin' : ''}
                    />

                    {loaded ? 'Refresh History' : 'Load History'}

                </button>

            </div>

            {!loaded && (

                <p className="text-sm text-slate-500 mt-6">
                    Load the saved versions from the backend.
                </p>

            )}

            {loaded && versions.length > 0 && (

                <div className="space-y-4 mt-6">

                    {versions.map((entry, index) => {

                        const version = isRecord(entry)
                            ? entry
                            : {}

                        const files = Array.isArray(version.files)
                            ? version.files
                            : []

                        return (
                            <details
                                key={index}
                                className="rounded-xl border border-slate-200 bg-slate-50"
                            >

                                <summary className="cursor-pointer p-4 flex items-center gap-3">

                                    <GitBranch
                                        size={20}
                                        className="text-indigo-600"
                                    />

                                    <span className="font-semibold">

                                        Version {String(
                                            version.version
                                            ?? version.project_version
                                            ?? index + 1
                                        )}

                                    </span>

                                </summary>

                                <div className="p-4 pt-0 space-y-4">

                                    {files.length > 0 && (

                                        <div>

                                            <p className="text-sm font-medium mb-2">
                                                Archived files
                                            </p>

                                            {files.map((file, fileIndex) => (

                                                <div
                                                    key={fileIndex}
                                                    className="flex items-center gap-2 text-sm text-slate-600 py-1"
                                                >

                                                    <FileCode size={16} />

                                                    <span className="break-all">

                                                        {typeof file === 'string'
                                                            ? file
                                                            : isRecord(file)
                                                                ? String(
                                                                    file.path
                                                                    ?? JSON.stringify(file)
                                                                )
                                                                : String(file)}

                                                    </span>

                                                </div>

                                            ))}

                                        </div>

                                    )}

                                    <pre className="rounded-lg bg-white border border-slate-200 p-3 text-xs whitespace-pre-wrap break-all overflow-auto">

                                        {JSON.stringify(entry, null, 2)}

                                    </pre>

                                </div>

                            </details>
                        )

                    })}

                </div>

            )}

            {loaded && versions.length === 0 && (

                <div className="mt-6">

                    {Array.isArray(history) && history.length === 0 ? (

                        <p className="text-sm text-slate-500">
                            No archived versions found.
                        </p>

                    ) : (

                        <pre className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-xs whitespace-pre-wrap break-all overflow-auto">

                            {JSON.stringify(history, null, 2)}

                        </pre>

                    )}

                </div>

            )}

        </section>
    )
}