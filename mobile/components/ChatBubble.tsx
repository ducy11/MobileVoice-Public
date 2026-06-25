/**
 * MobileVoice - Chat Bubble Component
 * Displays user and AI messages with different styling.
 */
import React, { useState } from "react";
import { View, Text, Pressable, StyleSheet } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { ChatMessage } from "@/types";
import KnowledgeGraph from './KnowledgeGraph';

interface ChatBubbleProps {
  message: ChatMessage;
  onPlayAudio?: (audioUrl: string, messageId: string) => void;
}

export function ChatBubble({ message, onPlayAudio }: ChatBubbleProps) {
  const isUser = message.role === "user";
  const hasAudio = !!message.audioUrl;
  const [showSources, setShowSources] = useState(false);

  const explainability = message.explainability;
  const hasSources =
    !isUser &&
    explainability &&
    explainability.sources &&
    explainability.sources.length > 0;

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
        {/* Confidence badge */}
        {!isUser && explainability && (
          <View style={styles.confidenceRow}>
            <View
              style={[
                styles.confidenceBadge,
                explainability.confidence === "grounded"
                  ? styles.confidenceGrounded
                  : explainability.confidence === "blocked"
                  ? styles.confidenceBlocked
                  : styles.confidenceGenerated,
              ]}
            >
              <Ionicons
                name={
                  explainability.confidence === "grounded"
                    ? "checkmark-circle"
                    : explainability.confidence === "blocked"
                    ? "close-circle"
                    : "information-circle"
                }
                size={10}
                color="#FFFFFF"
              />
              <Text style={styles.confidenceText}>
                {explainability.confidence === "grounded"
                  ? "Có nguồn tham khảo"
                  : explainability.confidence === "blocked"
                  ? "Bị chặn"
                  : "Kiến thức chung"}
              </Text>
            </View>
          </View>
        )}

        {/* Message text */}
        <Text
          style={[styles.text, isUser ? styles.userText : styles.assistantText]}
        >
          {message.content}
        </Text>

        {/* Sources */}
        {hasSources && (
          <Pressable
            style={styles.sourcesToggle}
            onPress={() => setShowSources(!showSources)}
          >
            <Ionicons
              name={showSources ? "chevron-up" : "document-text-outline"}
              size={14}
              color="#A29BFE"
            />
            <Text style={styles.sourcesToggleText}>
              {showSources
                ? "Ẩn nguồn"
                : `${explainability!.sources.length} nguồn tham khảo`}
            </Text>
          </Pressable>
        )}

        {hasSources && showSources && (
          <View style={styles.sourcesList}>
            {explainability!.sources.map((src, idx) => (
              <View key={idx} style={styles.sourceItem}>
                <Ionicons name="link-outline" size={12} color="#8B85C1" />
                <Text style={styles.sourceText}>{src.source_name}</Text>
                <Text style={styles.sourceType}>
                  {src.entity_type === "site"
                    ? "Di tích"
                    : src.entity_type === "artist"
                    ? "Nghệ sĩ"
                    : src.entity_type === "piece"
                    ? "Tác phẩm"
                    : src.entity_type === "art_form"
                    ? "Nghệ thuật"
                    : "Thuật ngữ"}
                </Text>
              </View>
            ))}
          </View>
        )}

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

        {!isUser && message.extractedKeywords && message.extractedKeywords.length > 0 && (
          <View style={styles.graphContainer}>
            <KnowledgeGraph activeKeywords={message.extractedKeywords} />
          </View>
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
  confidenceRow: {
    flexDirection: "row",
    marginBottom: 6,
  },
  confidenceBadge: {
    flexDirection: "row",
    alignItems: "center",
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 10,
    gap: 4,
  },
  confidenceGrounded: {
    backgroundColor: "rgba(46, 213, 115, 0.2)",
  },
  confidenceGenerated: {
    backgroundColor: "rgba(255, 165, 2, 0.2)",
  },
  confidenceBlocked: {
    backgroundColor: "rgba(255, 71, 87, 0.2)",
  },
  confidenceText: {
    fontSize: 10,
    color: "rgba(255, 255, 255, 0.7)",
    fontWeight: "600",
  },
  sourcesToggle: {
    flexDirection: "row",
    alignItems: "center",
    marginTop: 8,
    paddingVertical: 4,
    gap: 6,
  },
  sourcesToggleText: {
    fontSize: 12,
    color: "#A29BFE",
    fontWeight: "500",
  },
  sourcesList: {
    marginTop: 4,
    paddingTop: 6,
    borderTopWidth: 1,
    borderTopColor: "rgba(108, 92, 231, 0.15)",
    gap: 4,
  },
  sourceItem: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
  },
  sourceText: {
    fontSize: 11,
    color: "rgba(255, 255, 255, 0.6)",
    flex: 1,
  },
  sourceType: {
    fontSize: 10,
    color: "rgba(108, 92, 231, 0.6)",
    fontWeight: "500",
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
  graphContainer: {
    marginTop: 12,
    borderTopWidth: 1,
    borderTopColor: "rgba(108, 92, 231, 0.15)",
    paddingTop: 8,
  },
});
