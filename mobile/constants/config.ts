/**
 * MobileVoice - App Configuration
 */

// Change this to your backend server IP address
// Use your laptop's local IP (e.g., 192.168.1.x) when testing on a physical device
// Use localhost when testing on an emulator
const DEV_API_URL = "http://172.25.134.216:8000";
const PROD_API_URL = "https://api.mobilevoice.app";

export const Config = {
  // API
  API_URL: __DEV__ ? DEV_API_URL : PROD_API_URL,
  API_TIMEOUT: 120000, // 120 seconds for voice processing

  // Audio Recording
  AUDIO_SAMPLE_RATE: 44100,
  AUDIO_CHANNELS: 1,
  AUDIO_BIT_RATE: 128000,
  MAX_RECORDING_DURATION_MS: 60000, // 60 seconds

  // UI
  ANIMATION_DURATION: 300,
  WAVEFORM_BAR_COUNT: 40,
} as const;

export const API_ENDPOINTS = {
  HEALTH: "/api/v1/health",
  VOICE_PROCESS: "/api/v1/voice/process",
  VOICE_TRANSCRIBE: "/api/v1/voice/transcribe",
  VOICE_SYNTHESIZE: "/api/v1/voice/synthesize",
  VOICE_AUDIO: "/api/v1/voice/audio",
  CHAT_MESSAGE: "/api/v1/chat/message",
} as const;
