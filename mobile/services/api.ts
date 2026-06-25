/**
 * MobileVoice - API Service
 * Handles all HTTP communication with the FastAPI backend.
 */
import axios, { AxiosInstance } from "axios";
import { File as ExpoFile } from "expo-file-system";
import { Config, API_ENDPOINTS } from "@/constants/config";
import { Platform } from "react-native";
import {
  VoiceProcessResponse,
  TranscriptionResponse,
  SynthesizeResponse,
  HealthResponse,
  ChatMessage,
} from "@/types";

class ApiService {
  private client: AxiosInstance;
  private baseUrl: string;

  constructor() {
    this.baseUrl = Config.API_URL;
    this.client = axios.create({
      baseURL: this.baseUrl,
      timeout: Config.API_TIMEOUT,
    });
    this.client.interceptors.response.use(
      (response) => response,
      (error) => Promise.reject(this.toApiError(error))
    );
  }

  private toApiError(error: unknown): Error {
    if (axios.isAxiosError(error)) {
      const status = error.response?.status;
      const data = error.response?.data as
        | string
        | { detail?: unknown; error?: unknown; message?: unknown }
        | undefined;

      let message: string | undefined;
      if (typeof data === "string") {
        message = data;
      } else if (typeof data?.detail === "string") {
        message = data.detail;
      } else if (typeof data?.error === "string") {
        message = data.error;
      } else if (typeof data?.message === "string") {
        message = data.message;
      }

      if (message) {
        return new Error(status ? `Backend error (${status}): ${message}` : message);
      }

      return new Error(error.message);
    }

    return error instanceof Error ? error : new Error("Unknown API error");
  }

  /** Update the server URL (e.g., from settings) */
  setBaseUrl(url: string) {
    this.baseUrl = url;
    this.client.defaults.baseURL = url;
  }

  /** Health check - verify all services are running */
  async checkHealth(): Promise<HealthResponse> {
    const response = await this.client.get<HealthResponse>(
      API_ENDPOINTS.HEALTH
    );
    return response.data;
  }

  /**
   * Full voice pipeline: Upload audio → STT → LLM → TTS
   * Returns transcript, AI response text, and audio URL
   */
  async processVoice(
    audioUri: string,
    conversationHistory: ChatMessage[] = []
  ): Promise<VoiceProcessResponse> {
    const formData = new FormData();

    if (Platform.OS === 'web') {
      const response = await fetch(audioUri);
      const blob = await response.blob();
      formData.append("file", blob, "recording.webm");
    } else {
      // Read the audio file and append to form data
      const audioFile = new ExpoFile(audioUri);
      if (!audioFile.exists) {
        throw new Error("Audio file not found");
      }

      formData.append("file", {
        uri: audioUri,
        name: "recording.m4a",
        type: "audio/m4a",
      } as any);
    }

    // Append conversation history if available
    if (conversationHistory.length > 0) {
      const history = conversationHistory.map((msg) => ({
        role: msg.role,
        content: msg.content,
      }));
      formData.append("conversation_history", JSON.stringify(history));
    }

    const response = await this.client.post<VoiceProcessResponse>(
      API_ENDPOINTS.VOICE_PROCESS,
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      }
    );

    return response.data;
  }

  /** Transcribe audio only (STT) */
  async transcribeAudio(audioUri: string): Promise<TranscriptionResponse> {
    const formData = new FormData();

    formData.append("file", {
      uri: audioUri,
      name: "recording.m4a",
      type: "audio/m4a",
    } as any);

    const response = await this.client.post<TranscriptionResponse>(
      API_ENDPOINTS.VOICE_TRANSCRIBE,
      formData,
      {
        headers: { "Content-Type": "multipart/form-data" },
      }
    );

    return response.data;
  }

  /** Synthesize text to speech (TTS only) */
  async synthesizeSpeech(text: string): Promise<SynthesizeResponse> {
    const response = await this.client.post<SynthesizeResponse>(
      API_ENDPOINTS.VOICE_SYNTHESIZE,
      { text }
    );
    return response.data;
  }

  /** Get the full URL for an audio file */
  getAudioUrl(audioPath: string): string {
    if (audioPath.startsWith("http")) return audioPath;
    return `${this.baseUrl}${audioPath}`;
  }

  /** Send a text-only chat message */
  async sendChatMessage(
    message: string,
    history: ChatMessage[] = []
  ): Promise<import("@/types").ChatResponse> {
    const response = await this.client.post(API_ENDPOINTS.CHAT_MESSAGE, {
      message,
      conversation_history: history.map((m) => ({
        role: m.role,
        content: m.content,
      })),
    });
    return response.data;
  }
}

export const apiService = new ApiService();
