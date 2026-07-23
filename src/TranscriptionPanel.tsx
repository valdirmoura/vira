import { useEffect, useMemo, useRef, useState } from 'react'
import { filterSegments, formatTime, timestampUrl, type TranscriptJob, type TranscriptResult } from './lib/transcription'

const stages: Record<string, string> = {
  queued: 'Aguardando disponibilidade do processador…',
  checking_video: 'Validando o vídeo e seus limites…',
  checking_captions: 'Procurando legendas disponíveis…',
  transcribing_audio: 'As legendas não estavam disponíveis. Reconhecendo o áudio…',
  finalizing: 'Organizando os trechos e timestamps…',
}

function downloadFile(content: string, extension: string, title: string) {
  const blob = new Blob([extension === 'txt' ? '\uFEFF' : '', content], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${title.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '').toLowerCase() || 'vira-transcricao'}.${extension}`
  link.click()
  URL.revokeObjectURL(url)
}

export function TranscriptionPanel() {
  const requestRef = useRef(0)
  const [url, setUrl] = useState('')
  const [language, setLanguage] = useState('auto')
  const [stage, setStage] = useState('')
  const [result, setResult] = useState<TranscriptResult | null>(null)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [copied, setCopied] = useState(false)
  const processing = Boolean(stage)
  const visibleSegments = useMemo(() => filterSegments(result?.segments ?? [], search), [result, search])

  useEffect(() => () => { requestRef.current += 1 }, [])

  async function readResponse(response: Response) {
    const payload = await response.json().catch(() => null)
    if (!response.ok) throw new Error(payload?.message || 'O serviço de transcrição não respondeu como esperado.')
    return payload
  }

  async function transcribe() {
    const requestId = ++requestRef.current
    setError('')
    setResult(null)
    setSearch('')
    setStage('queued')
    try {
      const created = await readResponse(await fetch('/api/transcriptions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url, language }),
      })) as TranscriptJob
      let job = created
      while (job.status === 'queued' || job.status === 'processing') {
        if (requestRef.current !== requestId) return
        setStage(job.stage)
        await new Promise((resolve) => window.setTimeout(resolve, 1500))
        job = await readResponse(await fetch(`/api/transcriptions/${job.id}`)) as TranscriptJob
      }
      if (requestRef.current !== requestId) return
      if (job.status === 'failed') throw new Error(job.error?.message || 'Não foi possível transcrever o vídeo.')
      if (!job.result) throw new Error('A transcrição terminou sem produzir um resultado.')
      setResult(job.result)
    } catch (caught) {
      if (requestRef.current === requestId) setError(caught instanceof Error ? caught.message : 'Não foi possível transcrever o vídeo.')
    } finally {
      if (requestRef.current === requestId) setStage('')
    }
  }

  async function copyTranscript() {
    if (!result) return
    try {
      await navigator.clipboard.writeText(result.txt)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 1800)
    } catch {
      setError('Não foi possível copiar automaticamente. Use o download em TXT.')
    }
  }

  return (
    <div className="transcription-workbench">
      <div className="transcription-input">
        <p className="result-kicker">ENTRADA · VÍDEO DO YOUTUBE</p>
        <label className="field-label">Link público do vídeo
          <input type="url" value={url} onChange={(event) => setUrl(event.target.value)} placeholder="https://www.youtube.com/watch?v=…" disabled={processing} />
        </label>
        <label className="field-label">Idioma falado
          <select value={language} onChange={(event) => setLanguage(event.target.value)} disabled={processing}>
            <option value="auto">Detectar automaticamente</option>
            <option value="pt">Português</option>
            <option value="en">Inglês</option>
            <option value="es">Espanhol</option>
          </select>
        </label>
        <div className="server-notice">
          <strong>Processamento no servidor</strong>
          <p>Esta conversão é processada no servidor. O conteúdo temporário é apagado ao concluir.</p>
        </div>
        <p className="usage-note">Processe apenas conteúdo ao qual você tenha acesso legítimo e respeite os direitos e termos aplicáveis.</p>
        <button className="primary-button" type="button" onClick={() => void transcribe()} disabled={processing || !url.trim()}>
          {processing ? 'Transcrevendo…' : 'Transcrever vídeo'}
        </button>
        {processing && <div className="progress-status" role="status" aria-live="polite"><span aria-hidden="true" />{stages[stage] || stages.queued}</div>}
        {error && <p className="structured-error" role="alert">{error}</p>}
      </div>
      <div className="transcription-output" aria-live="polite">
        <p className="result-kicker">RESULTADO · TEXTO / TRANSCRIÇÃO</p>
        {!result && <p className="empty-result">Título, canal, método e trechos com timestamps aparecerão aqui.</p>}
        {result && <>
          <div className="transcript-meta">
            <strong>{result.title}</strong>
            <span>{result.channel} · {formatTime(result.duration)} · {result.method === 'caption' ? 'Legenda do vídeo' : 'Reconhecimento de áudio'}</span>
          </div>
          <label className="transcript-search">Buscar na transcrição
            <input type="search" value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Digite uma palavra ou trecho" />
          </label>
          <div className="transcript-segments" tabIndex={0} aria-label="Trechos da transcrição">
            {visibleSegments.map((segment, index) => <div className="transcript-segment" key={`${segment.start}-${index}`}>
              <a href={timestampUrl(result.videoUrl, segment.start)} target="_blank" rel="noreferrer" aria-label={`Abrir vídeo em ${formatTime(segment.start)}`}>{formatTime(segment.start)}</a>
              <p>{segment.text}</p>
            </div>)}
            {!visibleSegments.length && <p>Nenhum trecho corresponde à busca.</p>}
          </div>
          <div className="transcript-actions">
            <button className="secondary-button" type="button" onClick={() => void copyTranscript()}>{copied ? 'Texto copiado' : 'Copiar texto'}</button>
            <button className="download-button" type="button" onClick={() => downloadFile(result.txt, 'txt', result.title)}>Baixar TXT</button>
            <button className="secondary-button" type="button" onClick={() => downloadFile(result.srt, 'srt', result.title)}>Baixar SRT</button>
          </div>
        </>}
      </div>
    </div>
  )
}
