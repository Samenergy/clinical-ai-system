import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor for adding auth token if needed
api.interceptors.request.use(
  (config) => {
    // Add auth token here if implementing authentication
    // const token = localStorage.getItem('token')
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`
    // }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      // window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export interface ConsultationResponse {
  consultation_id: string
  status: string
  task_id?: string
  created_at?: string
}

export interface ConsultationStatus {
  consultation_id: string
  status: string
  message?: string
  updated_at: string
}

// API functions
export const createConsultation = async (audioFile: File): Promise<ConsultationResponse> => {
  const formData = new FormData()
  formData.append('audio_file', audioFile)

  const response = await api.post('/api/v1/consultation', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })

  return response.data
}

export const getConsultationStatus = async (consultationId: string): Promise<ConsultationStatus> => {
  const response = await api.get(`/api/v1/consultation/${consultationId}`)
  return response.data
}

export const getConsultationResult = async (consultationId: string) => {
  const response = await api.get(`/api/v1/consultation/${consultationId}/result`)
  return response.data
}

export const getConsultations = async (limit: number = 50, offset: number = 0) => {
  const response = await api.get('/api/v1/consultations', {
    params: { limit, offset }
  })
  return response.data
}

export const deleteConsultation = async (consultationId: string): Promise<void> => {
  await api.delete(`/api/v1/consultation/${consultationId}`)
}

export const retryConsultation = async (consultationId: string): Promise<ConsultationResponse> => {
  const response = await api.post(`/api/v1/consultation/${consultationId}/retry`)
  return response.data
}

// Health check
export const healthCheck = async (): Promise<{ status: string }> => {
  const response = await api.get('/health')
  return response.data
}
