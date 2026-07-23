import { describe, expect, it } from 'vitest'
import { filterSegments, formatTime, timestampUrl, type TranscriptSegment } from './transcription'

const segments: TranscriptSegment[] = [
  { start: 1, end: 2, text: 'Olá, mundo' },
  { start: 65, end: 68, text: 'Outro trecho' },
]

describe('transcription helpers', () => {
  it('formats short and long durations', () => {
    expect(formatTime(65)).toBe('1:05')
    expect(formatTime(3661)).toBe('1:01:01')
  })

  it('adds a safe timestamp to the original YouTube URL', () => {
    expect(timestampUrl('https://youtu.be/dQw4w9WgXcQ', 65.8)).toBe('https://youtu.be/dQw4w9WgXcQ?t=65')
  })

  it('filters transcript segments without case sensitivity', () => {
    expect(filterSegments(segments, 'OLÁ')).toEqual([segments[0]])
    expect(filterSegments(segments, '')).toEqual(segments)
  })
})

