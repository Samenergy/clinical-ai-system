'use client'

import { Clock, CheckCircle, XCircle, AlertCircle } from 'lucide-react'

interface StatusBadgeProps {
  status: string
}

export function StatusBadge({ status }: StatusBadgeProps) {
  const getStatusConfig = (status: string) => {
    switch (status) {
      case 'processing':
      case 'transcribing':
      case 'extracting':
      case 'evaluating':
        return {
          icon: <Clock className="w-4 h-4" />,
          label: status.charAt(0).toUpperCase() + status.slice(1),
          className: 'bg-blue-100 text-blue-800'
        }
      case 'completed':
        return {
          icon: <CheckCircle className="w-4 h-4" />,
          label: 'Completed',
          className: 'bg-green-100 text-green-800'
        }
      case 'failed':
        return {
          icon: <XCircle className="w-4 h-4" />,
          label: 'Failed',
          className: 'bg-red-100 text-red-800'
        }
      case 'failed_quality_gate':
        return {
          icon: <XCircle className="w-4 h-4" />,
          label: 'Failed Quality Gate',
          className: 'bg-red-100 text-red-800'
        }
      default:
        return {
          icon: <AlertCircle className="w-4 h-4" />,
          label: status.charAt(0).toUpperCase() + status.slice(1),
          className: 'bg-gray-100 text-gray-800'
        }
    }
  }

  const config = getStatusConfig(status)

  return (
    <div className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${config.className}`}>
      {config.icon}
      <span className="ml-2">{config.label}</span>
    </div>
  )
}
