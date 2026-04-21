'use client'

import { useState } from 'react'
import { Upload, FileAudio, Activity, CheckCircle } from 'lucide-react'
import { createConsultation } from './lib/api'
import { useRouter } from 'next/navigation'

export default function HomePage() {
  const [isUploading, setIsUploading] = useState(false)
  const [consultationId, setConsultationId] = useState<string | null>(null)
  const router = useRouter()

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return

    setIsUploading(true)
    try {
      const result = await createConsultation(file)
      setConsultationId(result.consultation_id)
      
      // Navigate to consultation page
      router.push(`/consultation/${result.consultation_id}`)
    } catch (error) {
      console.error('Upload failed:', error)
    } finally {
      setIsUploading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-16">
        <div className="text-center mb-16">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            Clinical AI System
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Transform medical consultations with AI-powered transcription, 
            entity extraction, and quality evaluation
          </p>
        </div>

        <div className="max-w-2xl mx-auto">
          <div className="bg-white rounded-lg shadow-md p-8">
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
              <div className="mx-auto w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mb-4">
                <FileAudio className="w-8 h-8 text-gray-400" />
              </div>
              
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Upload Audio File
              </h3>
              <p className="text-sm text-gray-500 mb-6">
                Drag and drop or click to browse
              </p>

              <label className="cursor-pointer">
                <input
                  type="file"
                  accept="audio/*"
                  onChange={handleFileUpload}
                  disabled={isUploading}
                  className="hidden"
                />
                <div className="bg-primary-600 text-white px-6 py-3 rounded-lg hover:bg-primary-700 transition-colors inline-flex items-center">
                  {isUploading ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2" />
                      Processing...
                    </>
                  ) : (
                    <>
                      <Upload className="w-4 h-4 mr-2" />
                      Choose File
                    </>
                  )}
                </div>
              </label>

              <div className="text-xs text-gray-400 mt-4">
                Supported formats: MP3, WAV, M4A, FLAC, AAC, OGG (Max 50MB)
              </div>
            </div>
          </div>

          {consultationId && (
            <div className="mt-6 bg-green-50 border border-green-200 rounded-lg p-4">
              <div className="flex items-center">
                <CheckCircle className="w-5 h-5 text-green-600 mr-2" />
                <span className="text-green-800">
                  Consultation {consultationId} created successfully!
                </span>
              </div>
            </div>
          )}
        </div>

        <div className="mt-16 grid md:grid-cols-3 gap-8">
          <div className="text-center">
            <Activity className="w-12 h-12 text-primary-600 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Audio Processing</h3>
            <p className="text-gray-600">Advanced ASR transcription for medical consultations</p>
          </div>
          <div className="text-center">
            <FileAudio className="w-12 h-12 text-primary-600 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Entity Extraction</h3>
            <p className="text-gray-600">Automated extraction of symptoms, diagnoses, and medications</p>
          </div>
          <div className="text-center">
            <CheckCircle className="w-12 h-12 text-primary-600 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Quality Control</h3>
            <p className="text-gray-600">AI-powered evaluation to ensure high-quality results</p>
          </div>
        </div>
      </div>
    </div>
  )
}
