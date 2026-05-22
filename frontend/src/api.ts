import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: { 'Content-Type': 'application/json' },
})

export type IngestResult = {
  document_id: string
  name: string
  ingested_pages: number
  stored_chunks: number
}

export type EvidenceItem = {
  text: string
  document_id: string
  document_name: string
  page_number: number
  image_id?: string | null
  image_url?: string | null
}

export type QueryResponse = {
  answer: string
  evidence: EvidenceItem[]
}

export const uploadPdfs = async (files: FileList) => {
  const formData = new FormData()
  Array.from(files).forEach((file) => formData.append('files', file))
  const response = await api.post<IngestResult[]>('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return response.data
}

export const queryQuestion = async (question: string) => {
  const response = await api.post<QueryResponse>('/query', { question })
  return response.data
}
