import { useState } from 'react'

import {
    FileCode,
    Copy,
    Download,
    Check,
} from 'lucide-react'

import {
    Prism as SyntaxHighlighter,
} from 'react-syntax-highlighter'

import {
    vscDarkPlus,
} from 'react-syntax-highlighter/dist/esm/styles/prism'

import type {
    GeneratedFile,
} from '../types/workflow'

interface CodeViewerProps {
    files: GeneratedFile[]
}

function getLanguage(path: string): string {

    const extension = path.split('.').pop()?.toLowerCase()

    const languages: Record<string, string> = {
        py: 'python',
        js: 'javascript',
        ts: 'typescript',
        tsx: 'tsx',
        jsx: 'jsx',
        json: 'json',
        html: 'html',
        css: 'css',
        md: 'markdown',
        yaml: 'yaml',
        yml: 'yaml',
        sh: 'bash',
        sql: 'sql',
    }

    return languages[extension || ''] || 'text'
}

export default function CodeViewer({
    files,
}: CodeViewerProps) {

    const [selectedPath, setSelectedPath] = useState('')
    const [copied, setCopied] = useState(false)
    const [message, setMessage] = useState('')

    const selectedFile =
        files.find((file) => file.path === selectedPath)
        || files[0]

    async function copyCode() {

        if (!selectedFile) return

        try {

            await navigator.clipboard.writeText(
                selectedFile.content
            )

            setCopied(true)
            setMessage('Code copied successfully.')

        } catch {

            setMessage('Unable to copy code.')

        }
    }

    function downloadCode() {

        if (!selectedFile) return

        const blob = new Blob(
            [selectedFile.content],
            { type: 'application/octet-stream' }
        )

        const url = URL.createObjectURL(blob)

        const link = document.createElement('a')

        link.href = url

        link.download =
            selectedFile.path
                .split(/[\\/]/)
                .pop() || 'generated_file.txt'

        document.body.appendChild(link)

        link.click()
        link.remove()

        window.setTimeout(() => {
            URL.revokeObjectURL(url)
        }, 1000)

        setMessage('File download requested.')
    }

    if (!selectedFile) {

        return (
            <div className="bg-white border border-slate-200 rounded-2xl p-8 text-center">

                <FileCode
                    className="mx-auto text-slate-400 mb-3"
                    size={36}
                />

                <p className="font-medium">
                    No generated files available
                </p>

                <p className="text-sm text-slate-500 mt-2">
                    Valid generated code will appear here.
                </p>

            </div>
        )
    }

    return (
        <section className="bg-slate-950 rounded-2xl overflow-hidden shadow-sm">

            <div className="grid grid-cols-1 lg:grid-cols-[230px_minmax(0,1fr)]">

                <aside className="bg-slate-900 p-4 border-r border-slate-800">

                    <p className="text-xs tracking-widest text-slate-400 mb-4">
                        PROJECT FILES
                    </p>

                    <div className="space-y-2">

                        {files.map((file) => (

                            <button
                                key={file.path}
                                onClick={() => {
                                    setSelectedPath(file.path)
                                    setCopied(false)
                                    setMessage('')
                                }}
                                className={`flex items-start gap-2 w-full text-left rounded-lg p-3 text-sm break-all ${
                                    selectedFile.path === file.path
                                        ? 'bg-indigo-600/20 text-indigo-300'
                                        : 'text-slate-300 hover:bg-slate-800'
                                }`}
                            >

                                <FileCode
                                    size={17}
                                    className="shrink-0"
                                />

                                {file.path}

                            </button>

                        ))}

                    </div>

                </aside>

                <div className="min-w-0">

                    <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900 border-b border-slate-800 p-4">

                        <span className="text-sm text-slate-200 break-all">

                            {selectedFile.path}

                        </span>

                        <div className="flex items-center gap-2">

                            <button
                                onClick={copyCode}
                                className="flex items-center gap-2 text-xs text-slate-300 hover:bg-slate-800 rounded-lg px-3 py-2"
                            >

                                {copied
                                    ? <Check size={15} />
                                    : <Copy size={15} />}

                                {copied ? 'Copied' : 'Copy'}

                            </button>

                            <button
                                onClick={downloadCode}
                                className="flex items-center gap-2 text-xs text-slate-300 hover:bg-slate-800 rounded-lg px-3 py-2"
                            >

                                <Download size={15} />

                                Download

                            </button>

                        </div>

                    </div>

                    <SyntaxHighlighter
                        language={getLanguage(selectedFile.path)}
                        style={vscDarkPlus}
                        showLineNumbers
                        customStyle={{
                            margin: 0,
                            padding: '20px',
                            background: '#020617',
                            fontSize: '13px',
                            minHeight: '280px',
                            maxHeight: '600px',
                        }}
                    >

                        {selectedFile.content}

                    </SyntaxHighlighter>

                    {message && (

                        <p
                            role="status"
                            className="text-xs text-slate-300 p-3"
                        >

                            {message}

                        </p>

                    )}

                </div>

            </div>

        </section>
    )
}