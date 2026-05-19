/**
 * MobileVoice - Main Voice Chat Screen
 * The primary interface where users interact with the AI voice assistant.
 */
import React, { useRef, useEffect } from "react";
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  KeyboardAvoidingView,
  Platform,
  Animated,
  Easing,
} from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { useVoiceChat } from "@/hooks/useVoiceChat";
import { useChatStore } from "@/store/chatStore";
import { VoiceButton } from "@/components/VoiceButton";
import { ChatBubble } from "@/components/ChatBubble";
import { WaveformVisualizer } from "@/components/WaveformVisualizer";
import { StatusIndicator } from "@/components/StatusIndicator";

export default function VoiceChatScreen() {
  const insets = useSafeAreaInsets();
  const flatListRef = useRef<FlatList>(null);
  const fadeAnim = useRef(new Animated.Value(0)).current;

  const {
    messages,
    recordingState,
    isRecording,
    metering,
    recordingDuration,
    toggleRecording,
    playAudio,
    stopPlayback,
  } = useVoiceChat();

  const { statusText, isConnected } = useChatStore();

  // Fade in animation on mount
  useEffect(() => {
    Animated.timing(fadeAnim, {
      toValue: 1,
      duration: 600,
      easing: Easing.out(Easing.ease),
      useNativeDriver: true,
    }).start();
  }, []);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (messages.length > 0) {
      setTimeout(() => {
        flatListRef.current?.scrollToEnd({ animated: true });
      }, 100);
    }
  }, [messages.length]);

  const handlePlayAudio = (audioUrl: string, messageId: string) => {
    playAudio(audioUrl, messageId);
  };

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      {/* Background gradient */}
      <LinearGradient
        colors={["#0A0A1A", "#111128", "#0D0D22"]}
        style={StyleSheet.absoluteFill}
      />

      {/* Header */}
      <Animated.View style={[styles.header, { opacity: fadeAnim }]}>
        <View style={styles.headerContent}>
          <View style={styles.logoContainer}>
            <View style={styles.logoIcon}>
              <Text style={styles.logoEmoji}>🎙️</Text>
            </View>
            <View>
              <Text style={styles.title}>MobileVoice</Text>
              <Text style={styles.subtitle}>Trợ lý giọng nói AI</Text>
            </View>
          </View>
          <StatusIndicator
            recordingState={recordingState}
            statusText={statusText}
            isConnected={isConnected}
            recordingDuration={recordingDuration}
          />
        </View>
      </Animated.View>

      {/* Chat Messages */}
      <KeyboardAvoidingView
        style={styles.chatContainer}
        behavior={Platform.OS === "ios" ? "padding" : undefined}
      >
        {messages.length === 0 ? (
          <View style={styles.emptyState}>
            <Animated.View
              style={[styles.emptyContent, { opacity: fadeAnim }]}
            >
              <Text style={styles.emptyEmoji}>🎤</Text>
              <Text style={styles.emptyTitle}>Xin chào!</Text>
              <Text style={styles.emptyText}>
                Nhấn nút micro bên dưới và bắt đầu nói.{"\n"}
                Tôi sẽ lắng nghe và trả lời bạn bằng giọng nói.
              </Text>
              <View style={styles.featureList}>
                <FeatureItem icon="💬" text="Hỏi đáp bằng giọng nói tiếng Việt" />
                <FeatureItem icon="🧠" text="AI thông minh, trả lời tự nhiên" />
                <FeatureItem icon="🔊" text="Phản hồi bằng giọng nói" />
              </View>
            </Animated.View>
          </View>
        ) : (
          <FlatList
            ref={flatListRef}
            data={messages}
            keyExtractor={(item) => item.id}
            renderItem={({ item }) => (
              <ChatBubble
                message={item}
                onPlayAudio={handlePlayAudio}
              />
            )}
            contentContainerStyle={styles.messageList}
            showsVerticalScrollIndicator={false}
          />
        )}
      </KeyboardAvoidingView>

      {/* Bottom Control Area */}
      <Animated.View
        style={[
          styles.controlArea,
          {
            opacity: fadeAnim,
            paddingBottom: Math.max(insets.bottom, 16),
          },
        ]}
      >
        {/* Waveform */}
        <View style={styles.waveformContainer}>
          <WaveformVisualizer
            isActive={isRecording}
            metering={metering}
            color={recordingState === "recording" ? "#FF3B5C" : "#6C5CE7"}
          />
        </View>

        {/* Voice Button */}
        <View style={styles.buttonContainer}>
          <VoiceButton
            recordingState={recordingState}
            onPress={toggleRecording}
            metering={metering}
          />
        </View>

        {/* Help text */}
        <Text style={styles.helpText}>
          {recordingState === "idle" && "Nhấn để bắt đầu nói"}
          {recordingState === "recording" && "Nhấn lần nữa để dừng"}
          {recordingState === "processing" && "Đang xử lý câu trả lời..."}
          {recordingState === "playing" && "Đang phát câu trả lời"}
          {recordingState === "error" && "Thử lại"}
        </Text>
      </Animated.View>
    </View>
  );
}

/** Feature item for empty state */
function FeatureItem({ icon, text }: { icon: string; text: string }) {
  return (
    <View style={styles.featureItem}>
      <Text style={styles.featureIcon}>{icon}</Text>
      <Text style={styles.featureText}>{text}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#0A0A1A",
  },
  header: {
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: "rgba(108, 92, 231, 0.1)",
  },
  headerContent: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
  },
  logoContainer: {
    flexDirection: "row",
    alignItems: "center",
  },
  logoIcon: {
    width: 40,
    height: 40,
    borderRadius: 12,
    backgroundColor: "rgba(108, 92, 231, 0.15)",
    alignItems: "center",
    justifyContent: "center",
    marginRight: 12,
  },
  logoEmoji: {
    fontSize: 22,
  },
  title: {
    fontSize: 20,
    fontWeight: "700",
    color: "#FFFFFF",
    letterSpacing: 0.5,
  },
  subtitle: {
    fontSize: 12,
    color: "rgba(255, 255, 255, 0.5)",
    marginTop: 1,
  },
  chatContainer: {
    flex: 1,
  },
  messageList: {
    paddingVertical: 16,
  },
  emptyState: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: 40,
  },
  emptyContent: {
    alignItems: "center",
  },
  emptyEmoji: {
    fontSize: 64,
    marginBottom: 16,
  },
  emptyTitle: {
    fontSize: 28,
    fontWeight: "700",
    color: "#FFFFFF",
    marginBottom: 12,
  },
  emptyText: {
    fontSize: 15,
    color: "rgba(255, 255, 255, 0.6)",
    textAlign: "center",
    lineHeight: 22,
    marginBottom: 32,
  },
  featureList: {
    alignSelf: "stretch",
    gap: 12,
  },
  featureItem: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "rgba(108, 92, 231, 0.08)",
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "rgba(108, 92, 231, 0.12)",
  },
  featureIcon: {
    fontSize: 20,
    marginRight: 12,
  },
  featureText: {
    fontSize: 14,
    color: "rgba(255, 255, 255, 0.7)",
    flex: 1,
  },
  controlArea: {
    alignItems: "center",
    paddingTop: 8,
    borderTopWidth: 1,
    borderTopColor: "rgba(108, 92, 231, 0.1)",
    backgroundColor: "rgba(10, 10, 26, 0.95)",
  },
  waveformContainer: {
    height: 50,
    width: "100%",
    marginBottom: 4,
  },
  buttonContainer: {
    alignItems: "center",
    justifyContent: "center",
  },
  helpText: {
    fontSize: 12,
    color: "rgba(255, 255, 255, 0.4)",
    marginTop: 4,
    marginBottom: 8,
  },
});
