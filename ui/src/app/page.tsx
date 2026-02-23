'use client'

import { useState } from 'react'
import AlertInput from '@/components/AlertInput'
import InvestigationResult from '@/components/InvestigationResult'
import LoadingState from '@/components/LoadingState'

export default function Home() {
  const [investigation, setInvestigation] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleInvestigate = async (alert: any) => {
    setLoading(true)
    setError(null)
    setInvestigation(null)

    try {
      const response = await fetch('http://localhost:8000/api/investigate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ alert }),
      })

      if (!response.ok) {
        const err = await response.json()
        throw new Error(err.detail || 'Investigation failed')
      }

      const data = await response.json()
      setInvestigation(data)
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <h1 className="text-3xl font-bold text-gray-900">Mini Tracer</h1>
          <p className="mt-1 text-sm text-gray-500">
            AI-Powered Alert Investigation System
          </p>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left: Alert Input */}
          <div>
            <AlertInput onInvestigate={handleInvestigate} loading={loading} />
          </div>

          {/* Right: Results */}
          <div>
            {loading && <LoadingState />}
            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                <p className="text-sm text-red-800">
                  <strong>Error:</strong> {error}
                </p>
              </div>
            )}
            {investigation && <InvestigationResult data={investigation} />}
          </div>
        </div>
      </main>
    </div>
  )
}
