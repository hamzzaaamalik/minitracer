'use client'

import { useState } from 'react'

export default function InvestigationResult({ data }: { data: any }) {
  const [activeTab, setActiveTab] = useState<'summary' | 'hypotheses' | 'evidence' | 'trace' | 'json'>('summary')

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.7) return 'text-green-600'
    if (confidence >= 0.4) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getVerdictBadge = (verdict: string) => {
    const colors = {
      supported: 'bg-green-100 text-green-800',
      rejected: 'bg-red-100 text-red-800',
      inconclusive: 'bg-gray-100 text-gray-800',
    }
    return colors[verdict as keyof typeof colors] || 'bg-gray-100 text-gray-800'
  }

  return (
    <div className="bg-white rounded-lg shadow">
      {/* Header */}
      <div className="border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-gray-900">
            Investigation Result
          </h2>
          <span className="text-xs text-gray-500">
            ID: {data.investigation_id}
          </span>
        </div>
        <div className="mt-2 flex items-center gap-4 text-sm">
          <span className={`font-semibold ${getConfidenceColor(data.confidence)}`}>
            Confidence: {(data.confidence * 100).toFixed(0)}%
          </span>
          <span className="text-gray-500">
            Duration: {data.duration_ms}ms
          </span>
          <span className={`px-2 py-1 rounded text-xs font-medium ${
            data.status === 'completed' ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
          }`}>
            {data.status}
          </span>
        </div>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200 px-6">
        <nav className="flex gap-6">
          {['summary', 'hypotheses', 'evidence', 'trace', 'json'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab as any)}
              className={`py-3 border-b-2 font-medium text-sm capitalize ${
                activeTab === tab
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              {tab}
            </button>
          ))}
        </nav>
      </div>

      {/* Content */}
      <div className="p-6 max-h-96 overflow-y-auto">
        {activeTab === 'summary' && (
          <div className="space-y-4">
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">Root Cause</h3>
              <p className="text-sm text-gray-700 bg-gray-50 p-3 rounded">
                {data.root_cause}
              </p>
            </div>

            {data.recommended_fixes?.length > 0 && (
              <div>
                <h3 className="font-semibold text-gray-900 mb-2">Recommended Fixes</h3>
                <ul className="space-y-2">
                  {data.recommended_fixes.map((fix: string, i: number) => (
                    <li key={i} className="flex items-start text-sm">
                      <span className="text-blue-600 mr-2">→</span>
                      <span className="text-gray-700">{fix}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {data.warnings?.length > 0 && (
              <div className="bg-yellow-50 border border-yellow-200 rounded p-3">
                <h3 className="font-semibold text-yellow-800 mb-1">Warnings</h3>
                <ul className="space-y-1">
                  {data.warnings.map((warning: string, i: number) => (
                    <li key={i} className="text-sm text-yellow-700">
                      • {warning}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {activeTab === 'hypotheses' && (
          <div className="space-y-3">
            {data.hypotheses?.map((hyp: any, i: number) => (
              <div key={i} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-start justify-between mb-2">
                  <h4 className="font-medium text-gray-900">{hyp.title}</h4>
                  <span className={`px-2 py-1 rounded text-xs font-medium ${getVerdictBadge(hyp.verdict)}`}>
                    {hyp.verdict}
                  </span>
                </div>
                <p className="text-sm text-gray-600 mb-2">{hyp.reasoning}</p>
                <div className="flex items-center gap-4 text-xs text-gray-500">
                  <span>Confidence: {(hyp.confidence * 100).toFixed(0)}%</span>
                  <span>Score: {hyp.score?.toFixed(2)}</span>
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTab === 'evidence' && (
          <div className="space-y-3">
            {data.evidence?.map((ev: any, i: number) => (
              <div key={i} className="border-l-4 border-blue-500 bg-blue-50 p-3 rounded">
                <div className="flex items-start justify-between mb-1">
                  <span className="text-xs font-mono text-blue-600">{ev.artifact_id}</span>
                  <span className="text-xs text-gray-500">{ev.type}</span>
                </div>
                <p className="text-sm text-gray-700">{ev.summary}</p>
                {ev.relevance && (
                  <p className="text-xs text-gray-500 mt-1">{ev.relevance}</p>
                )}
              </div>
            ))}
          </div>
        )}

        {activeTab === 'trace' && (
          <div className="space-y-2">
            {data.trace?.map((step: any, i: number) => (
              <div key={i} className="flex items-center gap-3 text-sm py-2 border-b border-gray-100">
                <span className="text-gray-400">{i + 1}</span>
                <span className="font-medium text-gray-900">{step.step}</span>
                <span className="text-xs text-gray-500">{step.duration_ms}ms</span>
                <span className={`ml-auto px-2 py-1 rounded text-xs ${
                  step.status === 'success' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                }`}>
                  {step.status}
                </span>
              </div>
            ))}
          </div>
        )}

        {activeTab === 'json' && (
          <pre className="text-xs bg-gray-50 p-4 rounded overflow-auto">
            {JSON.stringify(data, null, 2)}
          </pre>
        )}
      </div>
    </div>
  )
}
