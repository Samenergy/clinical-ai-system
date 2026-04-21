'use client'

import { useState } from 'react'
import { FileText, Copy, Check } from 'lucide-react'

interface TranscriptBoxProps {
  transcription: string
}

export function TranscriptBox({ transcription }: TranscriptBoxProps) {
  const [copied, setCopied] = useState(false)

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(transcription)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      console.error('Failed to copy text:', err)
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden">
      <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            <FileText className="w-5 h-5 text-gray-600 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">Transcription</h3>
          </div>
          <button
            onClick={handleCopy}
            className="flex items-center px-3 py-1 text-sm text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors"
          >
            {copied ? (
              <>
                <Check className="w-4 h-4 mr-1" />
                Copied
              </>
            ) : (
              <>
                <Copy className="w-4 h-4 mr-1" />
                Copy
              </>
            )}
          </button>
        </div>
      </div>
      
      <div className="p-6">
        <div className="bg-gray-50 rounded-lg p-4 max-h-96 overflow-y-auto">
          <p className="text-gray-800 whitespace-pre-wrap leading-relaxed">
            {transcription}
          </p>
        </div>
        
        <div className="mt-4 flex items-center justify-between text-sm text-gray-500">
          <span>{transcription.split(' ').length} words</span>
          <span>{Math.ceil(transcription.length / 5)} characters</span>
        </div>
      </div>
    </div>
  )
}
