/**
 * MobileVoice - TypeScript Interfaces
 */

export interface SourceCitation {
  source_name: string;
  entity_type: string;
  entity_id: string;
}

export interface ExplainabilityInfo {
  sources: SourceCitation[];
  knowledge_used: string[];
  confidence: "grounded" | "generated" | "blocked";
  safety_flags: string[];
  mode_applied: string;
  reasoning_summary: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  audioUrl?: string;
  timestamp: Date;
  isPlaying?: boolean;
  suggestedQuestions?: string[];
  explainability?: ExplainabilityInfo;
  extractedKeywords?: string[];
}

export interface VoiceProcessResponse {
  transcript: string;
  ai_response: string;
  audio_url: string;
  audio_duration_seconds: number;
  model_used: string;
  suggested_questions?: string[];
  explainability?: ExplainabilityInfo;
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
  explainability?: ExplainabilityInfo;
  audio_url?: string;
  audio_duration_seconds?: number;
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
