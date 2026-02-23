'use client'

import { useState } from 'react'

const EXAMPLE_ALERTS = {
  error_rate_spike: {
    alert_id: 'alert-2024-001',
    alert_type: 'error_rate_spike',
    title: '5xx error rate above threshold in payment-api',
    service: 'payment-api',
    environment: 'prod',
    severity: 'sev1',
    timestamp: '2024-01-15T14:23:00Z',
    window: {
      start: '2024-01-15T14:00:00Z',
      end: '2024-01-15T14:30:00Z',
    },
    tags: { team: 'payments' },
  },
  pipeline_failure: {
    alert_id: 'alert-2024-002',
    alert_type: 'pipeline_failure',
    title: 'ETL pipeline failed: schema mismatch',
    service: 'etl-pipeline',
    environment: 'prod',
    severity: 'sev2',
    timestamp: '2024-01-15T10:01:00Z',
    window: {
      start: '2024-01-15T09:30:00Z',
      end: '2024-01-15T10:30:00Z',
    },
    tags: { team: 'data' },
  },
  latency_spike: {
    alert_id: 'alert-2024-003',
    alert_type: 'latency_spike',
    title: 'API Gateway p95 latency doubled',
    service: 'api-gateway',
    environment: 'prod',
    severity: 'sev2',
    timestamp: '2024-01-15T16:45:00Z',
    window: {
      start: '2024-01-15T16:30:00Z',
      end: '2024-01-15T17:00:00Z',
    },
    tags: { team: 'platform' },
  },
}

export default function AlertInput({
  onInvestigate,
  loading,
}: {
  onInvestigate: (alert: any) => void
  loading: boolean
}) {
  const [alertJson, setAlertJson] = useState(
    JSON.stringify(EXAMPLE_ALERTS.error_rate_spike, null, 2)
  )

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const alert = JSON.parse(alertJson)
      onInvestigate(alert)
    } catch (err) {
      alert('Invalid JSON')
    }
  }

  const loadExample = (type: keyof typeof EXAMPLE_ALERTS) => {
    setAlertJson(JSON.stringify(EXAMPLE_ALERTS[type], null, 2))
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-lg font-semibold text-gray-900 mb-4">
        Alert Input
      </h2>

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Example Alerts
        </label>
        <div className="flex gap-2">
          <button
            onClick={() => loadExample('error_rate_spike')}
            className="px-3 py-1 text-xs bg-blue-100 text-blue-700 rounded hover:bg-blue-200"
          >
            Error Rate Spike
          </button>
          <button
            onClick={() => loadExample('pipeline_failure')}
            className="px-3 py-1 text-xs bg-purple-100 text-purple-700 rounded hover:bg-purple-200"
          >
            Pipeline Failure
          </button>
          <button
            onClick={() => loadExample('latency_spike')}
            className="px-3 py-1 text-xs bg-orange-100 text-orange-700 rounded hover:bg-orange-200"
          >
            Latency Spike
          </button>
        </div>
      </div>

      <form onSubmit={handleSubmit}>
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Alert JSON
          </label>
          <textarea
            value={alertJson}
            onChange={(e) => setAlertJson(e.target.value)}
            className="w-full h-96 px-3 py-2 border border-gray-300 rounded-md font-mono text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            placeholder="Paste alert JSON..."
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed font-medium"
        >
          {loading ? 'Investigating...' : 'Investigate Alert'}
        </button>
      </form>
    </div>
  )
}
