/**
 * MobileVoice - Status Indicator Component
 * Shows current status (connected, recording, processing, etc.) with animated indicator.
 */
import React, { useEffect, useRef } from "react";
import { View, Text, StyleSheet, Animated, Easing } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { RecordingState } from "@/types";

interface StatusIndicatorProps {
  recordingState: RecordingState;
  statusText: string;
  isConnected: boolean;
  recordingDuration?: number;
}

export function StatusIndicator({
  recordingState,
  statusText,
  isConnected,
  recordingDuration = 0,
}: StatusIndicatorProps) {
  const dotAnim = useRef(new Animated.Value(0.3)).current;

  useEffect(() => {
    if (recordingState === "recording") {
      const blink = Animated.loop(
        Animated.sequence([
          Animated.timing(dotAnim, {
            toValue: 1,
            duration: 500,
            useNativeDriver: true,
          }),
          Animated.timing(dotAnim, {
            toValue: 0.3,
            duration: 500,
            useNativeDriver: true,
          }),
        ])
      );
      blink.start();
      return () => blink.stop();
    } else if (recordingState === "processing") {
      const pulse = Animated.loop(
        Animated.sequence([
          Animated.timing(dotAnim, {
            toValue: 1,
            duration: 800,
            easing: Easing.inOut(Easing.ease),
            useNativeDriver: true,
          }),
          Animated.timing(dotAnim, {
            toValue: 0.3,
            duration: 800,
            easing: Easing.inOut(Easing.ease),
            useNativeDriver: true,
          }),
        ])
      );
      pulse.start();
      return () => pulse.stop();
    } else {
      dotAnim.setValue(1);
    }
  }, [recordingState]);

  const getStatusColor = () => {
    switch (recordingState) {
      case "recording":
        return "#FF3B5C";
      case "processing":
        return "#FFB800";
      case "playing":
        return "#00D2FF";
      case "error":
        return "#FF6B6B";
      default:
        return isConnected ? "#00E676" : "#FF6B6B";
    }
  };

  const getStatusIcon = (): keyof typeof Ionicons.glyphMap => {
    switch (recordingState) {
      case "recording":
        return "radio";
      case "processing":
        return "hourglass";
      case "playing":
        return "volume-high";
      case "error":
        return "alert-circle";
      default:
        return isConnected ? "wifi" : "wifi-outline";
    }
  };

  const formatDuration = (seconds: number): string => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, "0")}`;
  };

  return (
    <View style={styles.container}>
      <Animated.View
        style={[
          styles.dot,
          {
            backgroundColor: getStatusColor(),
            opacity: dotAnim,
          },
        ]}
      />
      <Ionicons
        name={getStatusIcon()}
        size={14}
        color={getStatusColor()}
        style={styles.icon}
      />
      <Text style={[styles.text, { color: getStatusColor() }]}>
        {recordingState === "recording"
          ? `${statusText} ${formatDuration(recordingDuration)}`
          : statusText}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    paddingVertical: 8,
    paddingHorizontal: 16,
    borderRadius: 20,
    backgroundColor: "rgba(255, 255, 255, 0.05)",
  },
  dot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginRight: 8,
  },
  icon: {
    marginRight: 6,
  },
  text: {
    fontSize: 13,
    fontWeight: "600",
    letterSpacing: 0.3,
  },
});
