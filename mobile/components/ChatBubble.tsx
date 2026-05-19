/**
 * MobileVoice - Chat Bubble Component
 * Displays user and AI messages with different styling.
 */
import React from "react";
import { View, Text, Pressable, StyleSheet } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { ChatMessage } from "@/types";

interface ChatBubbleProps {
  message: ChatMessage;
  onPlayAudio?: (audioUrl: string, messageId: string) => void;
}

export function ChatBubble({ message, onPlayAudio }: ChatBubbleProps) {
  const isUser = message.role === "user";
  const hasAudio = !!message.audioUrl;

  return (
    <View
      style={[
        styles.container,
        isUser ? styles.userContainer : styles.assistantContainer,
      ]}
    >
      {/* Avatar */}
      {!isUser && (
        <View style={styles.avatar}>
          <Ionicons name="sparkles" size={18} color="#6C5CE7" />
        </View>
      )}

      <View
        style={[
          styles.bubble,
          isUser ? styles.userBubble : styles.assistantBubble,
        ]}
      >
        {/* Message text */}
        <Text
          style={[styles.text, isUser ? styles.userText : styles.assistantText]}
        >
          {message.content}
        </Text>

        {/* Audio play button for AI responses */}
        {hasAudio && !isUser && (
          <Pressable
            style={[
              styles.audioButton,
              message.isPlaying && styles.audioButtonPlaying,
            ]}
            onPress={() =>
              onPlayAudio?.(message.audioUrl!, message.id)
            }
          >
            <Ionicons
              name={message.isPlaying ? "pause" : "play"}
              size={16}
              color={message.isPlaying ? "#FFFFFF" : "#6C5CE7"}
            />
            <Text
              style={[
                styles.audioButtonText,
                message.isPlaying && styles.audioButtonTextPlaying,
              ]}
            >
              {message.isPlaying ? "Đang phát" : "Nghe lại"}
            </Text>
          </Pressable>
        )}

        {/* Timestamp */}
        <Text style={[styles.time, isUser ? styles.userTime : styles.aiTime]}>
          {formatTime(message.timestamp)}
        </Text>
      </View>

      {/* User avatar */}
      {isUser && (
        <View style={[styles.avatar, styles.userAvatar]}>
          <Ionicons name="person" size={18} color="#FFFFFF" />
        </View>
      )}
    </View>
  );
}

function formatTime(date: Date): string {
  return date.toLocaleTimeString("vi-VN", {
    hour: "2-digit",
    minute: "2-digit",
  });
}

const styles = StyleSheet.create({
  container: {
    flexDirection: "row",
    marginVertical: 6,
    marginHorizontal: 12,
    alignItems: "flex-end",
  },
  userContainer: {
    justifyContent: "flex-end",
  },
  assistantContainer: {
    justifyContent: "flex-start",
  },
  avatar: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: "rgba(108, 92, 231, 0.12)",
    alignItems: "center",
    justifyContent: "center",
    marginHorizontal: 6,
  },
  userAvatar: {
    backgroundColor: "#6C5CE7",
  },
  bubble: {
    maxWidth: "72%",
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 20,
  },
  userBubble: {
    backgroundColor: "#6C5CE7",
    borderBottomRightRadius: 6,
  },
  assistantBubble: {
    backgroundColor: "#1E1E2E",
    borderBottomLeftRadius: 6,
    borderWidth: 1,
    borderColor: "rgba(108, 92, 231, 0.2)",
  },
  text: {
    fontSize: 15,
    lineHeight: 22,
  },
  userText: {
    color: "#FFFFFF",
  },
  assistantText: {
    color: "#E0E0E0",
  },
  audioButton: {
    flexDirection: "row",
    alignItems: "center",
    marginTop: 8,
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
    backgroundColor: "rgba(108, 92, 231, 0.12)",
    alignSelf: "flex-start",
  },
  audioButtonPlaying: {
    backgroundColor: "#6C5CE7",
  },
  audioButtonText: {
    fontSize: 12,
    color: "#6C5CE7",
    marginLeft: 4,
    fontWeight: "600",
  },
  audioButtonTextPlaying: {
    color: "#FFFFFF",
  },
  time: {
    fontSize: 10,
    marginTop: 4,
  },
  userTime: {
    color: "rgba(255, 255, 255, 0.6)",
    textAlign: "right",
  },
  aiTime: {
    color: "rgba(255, 255, 255, 0.3)",
  },
});
