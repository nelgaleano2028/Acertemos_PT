import { useState } from 'react'
import { marked } from 'marked'
import { uploadPdfs, queryQuestion } from './api'
import './App.css'

type EvidenceItem = {
  text: string
  document_id: string
  document_name: string
  page_number: number
  image_id?: string | null
  image_url?: string | null
}

function App() {
  const [files, setFiles] = useState<FileList | null>(null)
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [evidence, setEvidence] = useState<EvidenceItem[]>([])
  const [status, setStatus] = useState('')

  const handleUpload = async () => {
    if (!files) return
    setStatus('Subiendo e indexando PDFs...')
    try {
      await uploadPdfs(files)
      setStatus('PDF(s) cargado(s) y procesado(s) correctamente.')
    } catch (error) {
      setStatus('Error al subir PDFs. Revisa la consola.')
      console.error(error)
    }
  }

  const handleQuery = async () => {
    if (!question.trim()) return
    setStatus('Consultando...')
    try {
      const result = await queryQuestion(question)
      setAnswer(result.answer)
      setEvidence(result.evidence)
      setStatus('Respuesta generada.')
    } catch (error) {
      setStatus('Error al consultar. Revisa la consola.')
      console.error(error)
    }
  }

  return (
    <div className="app-shell">
      <header>
        <h1>RAG PDF QA</h1>
        <p>Sistema de preguntas sobre documentos técnicos con texto, imágenes y referencias.</p>
      </header>

      <section className="panel upload-panel">
        <h2>Cargar PDF(s)</h2>
        <input type="file" accept="application/pdf" multiple onChange={(event) => setFiles(event.target.files)} />
        <button onClick={handleUpload} disabled={!files?.length}>Subir e indexar</button>
        <div className="status">{status}</div>
      </section>

      <section className="panel chat-panel">
        <h2>Pregunta</h2>
        <textarea value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Escribe tu pregunta aquí..." />
        <button onClick={handleQuery} disabled={!question.trim()}>Enviar pregunta</button>

        <div className="response">
          <h3>Respuesta</h3>
          <div className="markdown" dangerouslySetInnerHTML={{ __html: marked(answer || 'No hay respuesta aún.') }} />
        </div>

        {evidence.length > 0 && (
          <div className="evidence">
            <h3>Contexto y referencias</h3>
            {evidence.map((item, index) => (
              <article key={index} className="evidence-card">
                <div className="meta">
                  <strong>{item.document_name}</strong>
                  <span>Página {item.page_number}</span>
                </div>
                <div className="markdown" dangerouslySetInnerHTML={{ __html: marked(item.text) }} />
                {item.image_url && (
                  <div className="image-preview">
                    <img src={`http://localhost:8000${item.image_url}`} alt={`Figura página ${item.page_number}`} />
                  </div>
                )}
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}

export default App
