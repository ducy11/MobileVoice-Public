/**
 * MobileVoice - TypeScript Interfaces
 */

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  audioUrl?: string;
  timestamp: Date;
  isPlaying?: boolean;
  suggestedQuestions?: string[];
}

export interface VoiceProcessResponse {
  transcript: string;
  ai_response: string;
  audio_url: string;
  audio_duration_seconds: number;
  model_used: string;
  suggested_questions?: string[];
}

export interface TranscriptionResponse {
  text: string;
  language: string;
  duration_seconds: number;
}

export interface ChatResponse {
  response: string;
  model: string;
  mode: string;
  suggested_questions?: string[];
}

export interface SynthesizeResponse {
  audio_url: string;
  text: string;
  duration_seconds: number;
}

export interface HealthResponse {
  status: string;
  stt_loaded: boolean;
  tts_loaded: boolean;
  llm_configured: boolean;
  llm_provider: string;
  llm_model: string;
}

export type RecordingState =
  | "idle"
  | "recording"
  | "processing"
  | "playing"
  | "error";

export interface AppSettings {
  serverUrl: string;
  autoPlayResponse: boolean;
  hapticFeedback: boolean;
}
