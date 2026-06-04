/**
 * MobileVoice - Voice Chat Hook
 * Orchestrates the full voice chat flow: Record → Upload → Display response → Play audio
 */
import { useCallback, useRef } from "react";
import { Audio } from "expo-av";
import { useChatStore } from "@/store/chatStore";
import { useAudioRecorder } from "@/hooks/useAudioRecorder";
import { apiService } from "@/services/api";

export function useVoiceChat() {
  const {
    messages,
    addMessage,
    updateMessage,
    recordingState,
    setRecordingState,
    setStatusText,
    settings,
  } = useChatStore();

  const recorder = useAudioRecorder();
  const soundRef = useRef<Audio.Sound | null>(null);
  const currentPlayingIdRef = useRef<string | null>(null);

  /** Stop current audio playback */
  const stopPlayback = useCallback(async () => {
    try {
      if (soundRef.current) {
        await soundRef.current.stopAsync();
        await soundRef.current.unloadAsync();
        soundRef.current = null;
      }
      if (currentPlayingIdRef.current) {
        updateMessage(currentPlayingIdRef.current, { isPlaying: false });
        currentPlayingIdRef.current = null;
      }
    } catch (error) {
      console.error("Failed to stop playback:", error);
    }
  }, [updateMessage]);

  /** Play audio response from the server */
  const playAudio = useCallback(
    async (audioPath: string, messageId?: string) => {
      try {
        await stopPlayback();

        const audioUrl = apiService.getAudioUrl(audioPath);
        const { sound } = await Audio.Sound.createAsync(
          { uri: audioUrl },
          { shouldPlay: true },
          (status) => {
            if (status.isLoaded && status.didJustFinish) {
              if (messageId) {
                updateMessage(messageId, { isPlaying: false });
              }
              currentPlayingIdRef.current = null;
              setRecordingState("idle");
              setStatusText("Nhấn để nói");
            }
          }
        );

        soundRef.current = sound;
        currentPlayingIdRef.current = messageId || null;

        if (messageId) {
          updateMessage(messageId, { isPlaying: true });
        }
      } catch (error) {
        console.error("Failed to play audio:", error);
        setRecordingState("idle");
        setStatusText("Nhấn để nói");
      }
    },
    [stopPlayback, updateMessage, setRecordingState, setStatusText]
  );

  /** Start recording user's voice */
  const startListening = useCallback(async () => {
    try {
      await stopPlayback();
      setRecordingState("recording");
      setStatusText("Đang nghe...");
      await recorder.startRecording();
    } catch (error) {
      console.error("Failed to start listening:", error);
      setRecordingState("error");
      setStatusText("Lỗi: Không thể truy cập micro");
    }
  }, [stopPlayback, recorder, setRecordingState, setStatusText]);

  /** Stop recording and process the audio */
  const stopListening = useCallback(async () => {
    try {
      const audioUri = await recorder.stopRecording();
      if (!audioUri) {
        setRecordingState("idle");
        setStatusText("Nhấn để nói");
        return;
      }

      setRecordingState("processing");
      setStatusText("Đang xử lý...");

      const userMsgId = addMessage({
        role: "user",
        content: "🎤 Đang nhận diện...",
      });

      const response = await apiService.processVoice(
        audioUri,
        messages.slice(-10)
      );

      updateMessage(userMsgId, {
        content: response.transcript || "(không nhận diện được)",
      });

      const aiMsgId = addMessage({
        role: "assistant",
        content: response.ai_response,
        audioUrl: response.audio_url,
        suggestedQuestions: response.suggested_questions,
        explainability: response.explainability,
      });

      if (settings.autoPlayResponse && response.audio_url) {
        setRecordingState("playing");
        setStatusText("Đang phát...");
        await playAudio(response.audio_url, aiMsgId);
      } else {
        setRecordingState("idle");
        setStatusText("Nhấn để nói hoặc nhập tin nhắn");
      }
    } catch (error: any) {
      console.error("Voice processing failed:", error);
      setRecordingState("error");

      const errorMessage =
        error.response?.data?.detail ||
        error.message ||
        "Không thể kết nối server";
      setStatusText(`Lỗi: ${errorMessage}`);

      addMessage({
        role: "assistant",
        content: `⚠️ Lỗi: ${errorMessage}`,
      });

      setTimeout(() => {
        setRecordingState("idle");
        setStatusText("Nhấn để nói hoặc nhập tin nhắn");
      }, 3000);
    }
  }, [
    recorder,
    messages,
    addMessage,
    updateMessage,
    playAudio,
    setRecordingState,
    setStatusText,
    settings,
  ]);

  /** Send a text message */
  const sendTextMessage = useCallback(async (text: string) => {
    try {
      await stopPlayback();

      setRecordingState("processing");
      setStatusText("Đang xử lý...");

      addMessage({
        role: "user",
        content: text,
      });

      const response = await apiService.sendChatMessage(
        text,
        messages.slice(-10)
      );

      const aiMsgId = addMessage({
        role: "assistant",
        content: response.response,
        audioUrl: response.audio_url || undefined,
        suggestedQuestions: response.suggested_questions,
        explainability: response.explainability,
      });

      if (settings.autoPlayResponse && response.audio_url) {
        setRecordingState("playing");
        setStatusText("Đang phát...");
        await playAudio(response.audio_url, aiMsgId);
      } else {
        setRecordingState("idle");
        setStatusText("Nhấn để nói hoặc nhập tin nhắn");
      }
    } catch (error: any) {
      console.error("Text processing failed:", error);
      setRecordingState("error");

      const errorMessage =
        error.response?.data?.detail ||
        error.message ||
        "Không thể kết nối server";
      setStatusText(`Lỗi: ${errorMessage}`);

      addMessage({
        role: "assistant",
        content: `⚠️ Lỗi: ${errorMessage}`,
      });

      setTimeout(() => {
        setRecordingState("idle");
        setStatusText("Nhấn để nói hoặc nhập tin nhắn");
      }, 3000);
    }
  }, [messages, addMessage, stopPlayback, playAudio, setRecordingState, setStatusText, settings]);

  /** Toggle recording on/off */
  const toggleRecording = useCallback(async () => {
    if (recordingState === "recording") {
      await stopListening();
    } else if (recordingState === "idle" || recordingState === "error") {
      await startListening();
    }
  }, [recordingState, startListening, stopListening]);

  return {
    messages,
    recordingState,
    isRecording: recorder.isRecording,
    metering: recorder.metering,
    recordingDuration: recorder.recordingDuration,
    startListening,
    stopListening,
    toggleRecording,
    playAudio,
    stopPlayback,
    sendTextMessage,
  };
}
