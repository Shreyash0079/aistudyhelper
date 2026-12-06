/**
 * All backend API calls.
 * Dev:  /api  (proxied to localhost:8000 by Vite)
 * Prod: VITE_API_URL env var → Render backend URL
 */
import type {
  JobResponse,
  SummaryResponse,
  Language,
  ChatMessage,
  Citation,
  QuizSession,
  QuizResult,
} from '../types';

// Dev: empty string → Vite proxy sends /api to localhost:8000
// Prod: VITE_API_URL=https://your-app.onrender.com
const BASE = (import.meta.env.VITE_API_URL ?? '') + '/api';

async function request<T>(
  method: string,
  path: string,
  body?: unknown,
): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

// --- Videos ---

export function submitVideo(url: string): Promise<JobResponse> {
  return request('POST', '/videos', { url });
}

export function getJobStatus(jobId: string): Promise<JobResponse> {
  return request('GET', `/videos/${jobId}`);
}

// --- Summary ---

export function getSummary(videoId: string, language: Language): Promise<SummaryResponse> {
  return request('POST', '/summary', { video_id: videoId, language });
}

// --- Chat ---

export interface ChatApiResponse {
  answer: string;
  citations: Citation[];
  insufficient_evidence: boolean;
}

export function sendChat(
  videoId: string,
  question: string,
  history: ChatMessage[],
): Promise<ChatApiResponse> {
  return request('POST', '/chat', {
    video_id: videoId,
    question,
    history: history.map((m) => ({ role: m.role, content: m.content })),
  });
}

// --- Quiz ---

export function generateQuiz(videoId: string, numQuestions = 5): Promise<QuizSession> {
  return request('POST', `/quiz/generate?video_id=${videoId}&num_questions=${numQuestions}`);
}

export function submitQuiz(sessionId: string, answers: Record<string, string>): Promise<QuizResult> {
  return request('POST', '/quiz/submit', { session_id: sessionId, answers });
}

// --- PDF ---

export async function downloadPDF(
  videoId: string,
  language: Language,
  quizSessionId?: string,
): Promise<void> {
  const body: Record<string, unknown> = { video_id: videoId, language };
  if (quizSessionId) body.include_quiz_session_id = quizSessionId;

  const res = await fetch(`${BASE}/pdf`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `study_guide_${videoId}_${language}.pdf`;
  a.click();
  URL.revokeObjectURL(url);
}
