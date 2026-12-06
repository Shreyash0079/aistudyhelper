export type JobStatus = 'queued' | 'downloading' | 'transcribing' | 'ready' | 'failed';

export type Language = 'english' | 'marathi' | 'hindi';

export interface TranscriptSegment {
  id: number;
  start: number;  // seconds
  end: number;
  text: string;
}

export interface TranscriptData {
  video_id: string;
  title: string;
  channel: string;
  duration: number;
  thumbnail?: string;
  segments: TranscriptSegment[];
  plain_text: string;
}

export interface JobResponse {
  job_id: string;
  video_id: string;
  status: JobStatus;
  error?: string;
  transcript?: TranscriptData;
}

export interface SummaryResponse {
  video_id: string;
  language: Language;
  summary: string;
  key_concepts: string[];
  revision_notes: string;
}

export interface Citation {
  segment_id: number;
  start: number;
  text_preview: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  citations?: Citation[];
  insufficient_evidence?: boolean;
}

export interface QuizOption {
  id: string;
  text: string;
}

export interface QuizQuestion {
  id: number;
  question: string;
  options: QuizOption[];
  source_start?: number;
}

export interface QuizSession {
  session_id: string;
  video_id: string;
  questions: QuizQuestion[];
}

export interface QuizReviewItem {
  question_id: number;
  question: string;
  your_answer?: string;
  correct_answer: string;
  explanation: string;
  source_start?: number;
  is_correct: boolean;
}

export interface QuizResult {
  session_id: string;
  correct: number;
  total: number;
  percentage: number;
  review: QuizReviewItem[];
}
