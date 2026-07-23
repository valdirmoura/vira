export type TranscriptSegment = { start: number; end: number; text: string }

export type TranscriptResult = {
  title: string
  channel: string
  duration: number
  method: 'caption' | 'speech_recognition'
  videoUrl: string
  segments: TranscriptSegment[]
  txt: string
  srt: string
}

export type TranscriptJob = {
  id: string
  status: 'queued' | 'processing' | 'completed' | 'failed'
  stage: string
  result?: TranscriptResult
  error?: { code: string; message: string }
}

export function formatTime(seconds: number) {
  const value = Math.max(Math.floor(seconds), 0)
  const hours = Math.floor(value / 3600)
  const minutes = Math.floor((value % 3600) / 60)
  const remainder = value % 60
  return hours > 0
    ? `${hours}:${String(minutes).padStart(2, '0')}:${String(remainder).padStart(2, '0')}`
    : `${minutes}:${String(remainder).padStart(2, '0')}`
}

export function timestampUrl(videoUrl: string, seconds: number) {
  const url = new URL(videoUrl)
  url.searchParams.set('t', String(Math.max(Math.floor(seconds), 0)))
  return url.toString()
}

export function filterSegments(segments: TranscriptSegment[], search: string) {
  const query = search.trim().toLocaleLowerCase('pt-BR')
  if (!query) return segments
  return segments.filter((segment) => segment.text.toLocaleLowerCase('pt-BR').includes(query))
}

