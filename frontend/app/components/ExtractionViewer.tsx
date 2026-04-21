'use client'

import { useState } from 'react'
import { TrendingUp, Filter, Search } from 'lucide-react'

interface Entity {
  type: string
  text: string
  confidence: number
  start_pos: number
  end_pos: number
}

interface StructuredData {
  symptoms: string[]
  medications: string[]
  diagnoses: string[]
  other_entities: string[]
}

interface ExtractionViewerProps {
  entities: Entity[]
  structuredData: StructuredData
}

export function ExtractionViewer({ entities, structuredData }: ExtractionViewerProps) {
  const [activeTab, setActiveTab] = useState<'structured' | 'all'>('structured')
  const [entityFilter, setEntityFilter] = useState('all')

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-green-600 bg-green-50'
    if (confidence >= 0.6) return 'text-yellow-600 bg-yellow-50'
    return 'text-red-600 bg-red-50'
  }

  const getEntityTypeColor = (type: string) => {
    switch (type) {
      case 'symptom':
        return 'bg-blue-100 text-blue-800'
      case 'diagnosis':
        return 'bg-purple-100 text-purple-800'
      case 'medication':
        return 'bg-green-100 text-green-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const filteredEntities = entityFilter === 'all' 
    ? entities 
    : entities.filter(entity => entity.type === entityFilter)

  const entityTypes = ['all', ...Array.from(new Set(entities.map(e => e.type)))]

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden">
      <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            <TrendingUp className="w-5 h-5 text-gray-600 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">Extracted Entities</h3>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={() => setActiveTab('structured')}
              className={`px-3 py-1 text-sm rounded-lg transition-colors ${
                activeTab === 'structured'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              Structured
            </button>
            <button
              onClick={() => setActiveTab('all')}
              className={`px-3 py-1 text-sm rounded-lg transition-colors ${
                activeTab === 'all'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              All Entities
            </button>
          </div>
        </div>
      </div>

      <div className="p-6">
        {activeTab === 'structured' && (
          <div className="grid md:grid-cols-2 gap-6">
            {Object.entries(structuredData).map(([key, values]) => (
              values.length > 0 && (
                <div key={key} className="bg-gray-50 rounded-lg p-4">
                  <h4 className="font-medium text-gray-900 capitalize mb-3 flex items-center">
                    {key}
                    <span className="ml-2 text-xs bg-gray-200 text-gray-600 px-2 py-1 rounded-full">
                      {values.length}
                    </span>
                  </h4>
                  <ul className="space-y-2">
                    {values.map((value, index) => (
                      <li key={index} className="flex items-center">
                        <span className="w-2 h-2 bg-primary-500 rounded-full mr-2" />
                        <span className="text-gray-700">{value}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )
            ))}
          </div>
        )}

        {activeTab === 'all' && (
          <div className="space-y-4">
            {/* Filter controls */}
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <Filter className="w-4 h-4 text-gray-500" />
                <select
                  value={entityFilter}
                  onChange={(e) => setEntityFilter(e.target.value)}
                  className="text-sm border border-gray-300 rounded-lg px-3 py-1 focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  {entityTypes.map(type => (
                    <option key={type} value={type}>
                      {type === 'all' ? 'All Types' : type.charAt(0).toUpperCase() + type.slice(1)}
                    </option>
                  ))}
                </select>
              </div>
              <div className="text-sm text-gray-500">
                {filteredEntities.length} entities
              </div>
            </div>

            {/* Entities list */}
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {filteredEntities.map((entity, index) => (
                <div key={index} className="flex items-center justify-between bg-gray-50 rounded-lg p-3">
                  <div className="flex items-center space-x-3">
                    <span className={`px-2 py-1 text-xs font-medium rounded ${getEntityTypeColor(entity.type)}`}>
                      {entity.type}
                    </span>
                    <span className="text-gray-900 font-medium">{entity.text}</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <span className="text-xs text-gray-500">
                      {entity.start_pos}-{entity.end_pos}
                    </span>
                    <span className={`px-2 py-1 text-xs font-medium rounded ${getConfidenceColor(entity.confidence)}`}>
                      {(entity.confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Summary stats */}
        <div className="mt-6 pt-6 border-t border-gray-200">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
            <div>
              <div className="text-2xl font-bold text-primary-600">{entities.length}</div>
              <div className="text-sm text-gray-500">Total Entities</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-blue-600">{structuredData.symptoms?.length || 0}</div>
              <div className="text-sm text-gray-500">Symptoms</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-purple-600">{structuredData.diagnoses?.length || 0}</div>
              <div className="text-sm text-gray-500">Diagnoses</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-green-600">{structuredData.medications?.length || 0}</div>
              <div className="text-sm text-gray-500">Medications</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
