'use client'

import { useState, useEffect } from 'react'
import { useParams } from 'next/navigation'
import { getConsultationStatus, getConsultationResult } from '../lib/api'
import { TranscriptBox } from '../../components/TranscriptBox'
import { StatusBadge } from '../../components/StatusBadge'
import { ExtractionViewer } from '../../components/ExtractionViewer'
import { Clock, CheckCircle, XCircle, AlertCircle } from 'lucide-react'

interface ConsultationData {
  consultation_id: string
  status: string
  message?: string
  transcription?: string
  entities?: Array<{
    type: string
    text: string
    confidence: number
    start_pos: number
    end_pos: number
  }>
  structured_data?: {
    symptoms: string[]
    medications: string[]
    diagnoses: string[]
    other_entities: string[]
  }
  evaluation?: {
    overall_score: number
    transcription_quality: number
    extraction_completeness: number
    clinical_relevance: number
    confidence_score: number
    recommendations: string[]
  }
}

export default function ConsultationPage() {
  const params = useParams()
  const consultationId = params.id as string
  
  const [consultation, setConsultation] = useState<ConsultationData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchConsultation = async () => {
      try {
        setLoading(true)
        
        // First get status
        const status = await getConsultationStatus(consultationId)
        setConsultation(status)

        // If completed, get full result
        if (status.status === 'completed') {
          const result = await getConsultationResult(consultationId)
          setConsultation(result)
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load consultation')
      } finally {
        setLoading(false)
      }
    }

    fetchConsultation()

    // Set up polling for processing consultations
    const interval = setInterval(async () => {
      if (consultation?.status === 'processing' || 
          consultation?.status === 'transcribing' || 
          consultation?.status === 'extracting' || 
          consultation?.status === 'evaluating') {
        try {
          const status = await getConsultationStatus(consultationId)
          setConsultation(status)

          if (status.status === 'completed') {
            const result = await getConsultationResult(consultationId)
            setConsultation(result)
            clearInterval(interval)
          } else if (status.status === 'failed' || status.status === 'failed_quality_gate') {
            clearInterval(interval)
          }
        } catch (err) {
          console.error('Error polling status:', err)
        }
      }
    }, 2000)

    return () => clearInterval(interval)
  }, [consultationId, consultation?.status])

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="w-8 h-8 border-2 border-primary-600 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-gray-600">Loading consultation...</p>
        </div>
      </div>
    )
  }

  if (error || !consultation) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <XCircle className="w-12 h-12 text-red-600 mx-auto mb-4" />
          <p className="text-red-800 font-medium mb-2">Error</p>
          <p className="text-gray-600">{error || 'Consultation not found'}</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="container mx-auto px-4 max-w-4xl">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 mb-2">
                Consultation {consultation.consultation_id}
              </h1>
              <div className="flex items-center space-x-4">
                <StatusBadge status={consultation.status} />
                {consultation.message && (
                  <p className="text-gray-600">{consultation.message}</p>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Processing Status */}
        {(consultation.status === 'processing' || 
          consultation.status === 'transcribing' || 
          consultation.status === 'extracting' || 
          consultation.status === 'evaluating') && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-6">
            <div className="flex items-center">
              <Clock className="w-5 h-5 text-blue-500 mr-2 animate-spin" />
              <span className="text-blue-600 font-medium">
                {consultation.status === 'processing' && 'Processing consultation...'}
                {consultation.status === 'transcribing' && 'Transcribing audio...'}
                {consultation.status === 'extracting' && 'Extracting medical entities...'}
                {consultation.status === 'evaluating' && 'Evaluating quality...'}
              </span>
            </div>
            
            {/* Progress Steps */}
            <div className="mt-4 space-y-2">
              {[
                { step: 'transcribing', label: 'Audio Transcription' },
                { step: 'extracting', label: 'Entity Extraction' },
                { step: 'evaluating', label: 'Quality Evaluation' },
                { step: 'completed', label: 'Completed' }
              ].map(({ step, label }) => {
                const isActive = consultation.status === step || 
                               (consultation.status === 'completed' && step === 'completed')
                
                return (
                  <div key={step} className="flex items-center">
                    <div className={`w-3 h-3 rounded-full mr-3 ${
                      isActive ? 'bg-primary-600' : 'bg-gray-300'
                    }`} />
                    <span className={`text-sm ${
                      isActive ? 'text-gray-900 font-medium' : 'text-gray-500'
                    }`}>
                      {label}
                    </span>
                  </div>
                )
              })}
            </div>
          </div>
        )}

        {/* Results */}
        {consultation.status === 'completed' && consultation.transcription && (
          <div className="space-y-6">
            <TranscriptBox transcription={consultation.transcription} />
            
            {consultation.structured_data && (
              <ExtractionViewer 
                entities={consultation.entities || []}
                structuredData={consultation.structured_data}
              />
            )}

            {consultation.evaluation && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Quality Evaluation</h3>
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="space-y-3">
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-gray-600">Overall Score</span>
                      <span className="font-medium text-green-600">
                        {(consultation.evaluation.overall_score * 100).toFixed(0)}%
                      </span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-gray-600">Transcription Quality</span>
                      <span className="font-medium text-blue-600">
                        {(consultation.evaluation.transcription_quality * 100).toFixed(0)}%
                      </span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-gray-600">Extraction Completeness</span>
                      <span className="font-medium text-purple-600">
                        {(consultation.evaluation.extraction_completeness * 100).toFixed(0)}%
                      </span>
                    </div>
                  </div>
                  <div className="space-y-3">
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-gray-600">Clinical Relevance</span>
                      <span className="font-medium text-orange-600">
                        {(consultation.evaluation.clinical_relevance * 100).toFixed(0)}%
                      </span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-gray-600">Confidence Score</span>
                      <span className="font-medium text-indigo-600">
                        {(consultation.evaluation.confidence_score * 100).toFixed(0)}%
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Failed Status */}
        {(consultation.status === 'failed' || consultation.status === 'failed_quality_gate') && (
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center mb-4">
              <XCircle className="w-5 h-5 text-red-500 mr-2" />
              <h3 className="text-lg font-semibold text-red-800">Processing Failed</h3>
            </div>
            <p className="text-gray-600 mb-4">
              {consultation.message || 'The consultation processing could not be completed.'}
            </p>
            <div className="flex space-x-4">
              <button className="bg-primary-600 text-white px-4 py-2 rounded-lg hover:bg-primary-700">
                Try Again
              </button>
              <button 
                onClick={() => window.location.href = '/'}
                className="bg-gray-200 text-gray-800 px-4 py-2 rounded-lg hover:bg-gray-300"
              >
                Back to Home
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
