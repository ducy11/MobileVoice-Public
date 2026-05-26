/**
 * MobileVoice - Chat Store (Zustand)
 * Manages conversation state, messages, and recording status.
 */
import { create } from "zustand";
import { ChatMessage, RecordingState, AppSettings } from "@/types";

interface ChatStore {
  // Messages
  messages: ChatMessage[];
  addMessage: (message: Omit<ChatMessage, "id" | "timestamp">) => string;
  updateMessage: (id: string, updates: Partial<ChatMessage>) => void;
  clearMessages: () => void;

  // Recording state
  recordingState: RecordingState;
  setRecordingState: (state: RecordingState) => void;

  // Processing status
  statusText: string;
  setStatusText: (text: string) => void;

  // Settings
  settings: AppSettings;
  updateSettings: (updates: Partial<AppSettings>) => void;

  // Server connection
  isConnected: boolean;
  setConnected: (connected: boolean) => void;
}

let messageCounter = 0;

export const useChatStore = create<ChatStore>((set, get) => ({
  // Messages
  messages: [],
  addMessage: (message) => {
    const id = `msg_${Date.now()}_${messageCounter++}`;
    const newMessage: ChatMessage = {
      ...message,
      id,
      timestamp: new Date(),
    };
    set((state) => ({
      messages: [...state.messages, newMessage],
    }));
    return id;
  },
  updateMessage: (id, updates) => {
    set((state) => ({
      messages: state.messages.map((msg) =>
        msg.id === id ? { ...msg, ...updates } : msg
      ),
    }));
  },
  clearMessages: () => set({ messages: [] }),

  // Recording state
  recordingState: "idle",
  setRecordingState: (recordingState) => set({ recordingState }),

  // Status
  statusText: "Nhấn để nói",
  setStatusText: (statusText) => set({ statusText }),

  // Settings
  settings: {
    serverUrl: "http://192.168.1.100:8000",
    autoPlayResponse: true,
    hapticFeedback: true,
  },
  updateSettings: (updates) =>
    set((state) => ({
      settings: { ...state.settings, ...updates },
    })),

  // Connection
  isConnected: false,
  setConnected: (isConnected) => set({ isConnected }),
}));
