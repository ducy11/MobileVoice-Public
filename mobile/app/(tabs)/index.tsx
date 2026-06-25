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
  TextInput,
  TouchableOpacity,
  ScrollView,
} from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { useVoiceChat } from "@/hooks/useVoiceChat";
import { useChatStore } from "@/store/chatStore";
import { VoiceButton } from "@/components/VoiceButton";
import { ChatBubble } from "@/components/ChatBubble";
import { WaveformVisualizer } from "@/components/WaveformVisualizer";
import { StatusIndicator } from "@/components/StatusIndicator";
import KnowledgeGraph from "@/components/KnowledgeGraph";

export default function VoiceChatScreen() {
  const insets = useSafeAreaInsets();
  const flatListRef = useRef<FlatList>(null);
  const fadeAnim = useRef(new Animated.Value(0)).current;
  const [inputText, setInputText] = React.useState("");

  const {
    messages,
    recordingState,
    isRecording,
    metering,
    recordingDuration,
    toggleRecording,
    playAudio,
    stopPlayback,
    sendTextMessage,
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

  const handleSendText = (text: string) => {
    if (!text.trim()) return;
    if (recordingState === "processing" || recordingState === "recording") return;
    sendTextMessage(text);
    setInputText("");
  };

  const lastMessage = messages.length > 0 ? messages[messages.length - 1] : null;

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
          <ScrollView
            style={styles.chatContainer}
            contentContainerStyle={styles.emptyScrollContent}
            showsVerticalScrollIndicator={false}
          >
            <Animated.View style={[styles.emptyStateContainer, { opacity: fadeAnim }]}>
              <View style={styles.emptyContent}>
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
              </View>
              <View style={styles.graphSection}>
                <KnowledgeGraph />
              </View>  
            </Animated.View>
          </ScrollView>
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

      {/* Suggested Questions */}
      {lastMessage?.role === "assistant" &&
        lastMessage.suggestedQuestions &&
        lastMessage.suggestedQuestions.length > 0 && (
          <View style={styles.suggestionsContainer}>
            <Text style={styles.suggestionsTitle}>Có thể bạn muốn hỏi:</Text>
            <FlatList
              horizontal
              showsHorizontalScrollIndicator={false}
              data={lastMessage.suggestedQuestions}
              keyExtractor={(item, index) => index.toString()}
              renderItem={({ item }) => (
                <TouchableOpacity
                  style={styles.suggestionChip}
                  onPress={() => handleSendText(item)}
                >
                  <Text style={styles.suggestionText}>{item}</Text>
                </TouchableOpacity>
              )}
              contentContainerStyle={styles.suggestionsList}
            />
          </View>
        )}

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
        {/* Text Input Row */}
        <View style={styles.textInputContainer}>
          <TextInput
            style={styles.textInput}
            value={inputText}
            onChangeText={setInputText}
            placeholder="Hoặc nhập câu hỏi..."
            placeholderTextColor="rgba(255, 255, 255, 0.4)"
            onSubmitEditing={() => handleSendText(inputText)}
            editable={recordingState === "idle" || recordingState === "error" || recordingState === "playing"}
            returnKeyType="send"
          />
          {inputText.trim().length > 0 && (
            <TouchableOpacity
              style={styles.sendButton}
              onPress={() => handleSendText(inputText)}
            >
              <Text style={styles.sendButtonText}>Gửi</Text>
            </TouchableOpacity>
          )}
        </View>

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
  textInputContainer: {
    flexDirection: "row",
    alignItems: "center",
    width: "100%",
    paddingHorizontal: 16,
    marginBottom: 8,
  },
  textInput: {
    flex: 1,
    backgroundColor: "rgba(255, 255, 255, 0.05)",
    borderRadius: 20,
    paddingHorizontal: 16,
    paddingVertical: 10,
    color: "#FFFFFF",
    fontSize: 14,
    borderWidth: 1,
    borderColor: "rgba(108, 92, 231, 0.2)",
  },
  sendButton: {
    marginLeft: 12,
    backgroundColor: "#6C5CE7",
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 20,
  },
  sendButtonText: {
    color: "#FFFFFF",
    fontWeight: "bold",
    fontSize: 14,
  },
  suggestionsContainer: {
    paddingHorizontal: 16,
    paddingBottom: 12,
    paddingTop: 8,
    borderTopWidth: 1,
    borderTopColor: "rgba(108, 92, 231, 0.1)",
    backgroundColor: "rgba(10, 10, 26, 0.95)",
  },
  suggestionsTitle: {
    color: "rgba(255, 255, 255, 0.6)",
    fontSize: 12,
    marginBottom: 8,
  },
  suggestionsList: {
    gap: 8,
  },
  suggestionChip: {
    backgroundColor: "rgba(108, 92, 231, 0.15)",
    borderWidth: 1,
    borderColor: "rgba(108, 92, 231, 0.3)",
    borderRadius: 16,
    paddingHorizontal: 12,
    paddingVertical: 8,
    marginRight: 8,
  },
  suggestionText: {
    color: "#A29BFE",
    fontSize: 13,
  },
  emptyScrollContent: {
    paddingVertical: 20,
    alignItems: "center",
  },
  emptyStateContainer: {
    width: "100%",
    alignItems: "center",
    maxWidth: 600, 
  },
  stylesFeatureListOverride: {
    alignSelf: "stretch",
    gap: 12,
    width: "100%",
    maxWidth: 450, 
  },
  graphSection: {
    width: "100%",
    minHeight: 500, 
    marginTop: 28,
    marginBottom: 20,
  },
  scrollContent: {
    padding: 24,
    alignItems: 'center',
    justifyContent: 'center',
    width: '100%',
  },
  graphBox: {
    width: '100%',
    maxWidth: 800,
    marginTop: 40,
  },
});
