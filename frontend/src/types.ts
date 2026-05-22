export type Message = {
  role: 'user' | 'assistant'
  text: string
}

export type EvidenceItem = {
  text: string
  document_id: string
  document_name: string
  page_number: number
  image_id?: string | null
  image_url?: string | null
}
