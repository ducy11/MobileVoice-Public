/**
 * MobileVoice - Voice Button Component
 * Animated push-to-talk button with visual states for recording/processing/playing.
 */
import React, { useEffect, useRef } from "react";
import {
  Pressable,
  View,
  StyleSheet,
  Animated,
  Easing,
} from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { RecordingState } from "@/types";

interface VoiceButtonProps {
  recordingState: RecordingState;
  onPress: () => void;
  metering?: number;
}

export function VoiceButton({
  recordingState,
  onPress,
  metering = -160,
}: VoiceButtonProps) {
  const pulseAnim = useRef(new Animated.Value(1)).current;
  const glowAnim = useRef(new Animated.Value(0)).current;
  const rotateAnim = useRef(new Animated.Value(0)).current;
  const scaleAnim = useRef(new Animated.Value(1)).current;

  // Pulse animation when recording
  useEffect(() => {
    if (recordingState === "recording") {
      const pulse = Animated.loop(
        Animated.sequence([
          Animated.timing(pulseAnim, {
            toValue: 1.15,
            duration: 800,
            easing: Easing.inOut(Easing.ease),
            useNativeDriver: true,
          }),
          Animated.timing(pulseAnim, {
            toValue: 1,
            duration: 800,
            easing: Easing.inOut(Easing.ease),
            useNativeDriver: true,
          }),
        ])
      );
      pulse.start();

      // Glow
      Animated.timing(glowAnim, {
        toValue: 1,
        duration: 400,
        useNativeDriver: false,
      }).start();

      return () => pulse.stop();
    } else {
      pulseAnim.setValue(1);
      Animated.timing(glowAnim, {
        toValue: 0,
        duration: 300,
        useNativeDriver: false,
      }).start();
    }
  }, [recordingState]);

  // Rotate animation when processing
  useEffect(() => {
    if (recordingState === "processing") {
      const rotate = Animated.loop(
        Animated.timing(rotateAnim, {
          toValue: 1,
          duration: 1500,
          easing: Easing.linear,
          useNativeDriver: true,
        })
      );
      rotate.start();
      return () => rotate.stop();
    } else {
      rotateAnim.setValue(0);
    }
  }, [recordingState]);

  // Press animation
  const handlePressIn = () => {
    Animated.spring(scaleAnim, {
      toValue: 0.92,
      useNativeDriver: true,
    }).start();
  };

  const handlePressOut = () => {
    Animated.spring(scaleAnim, {
      toValue: 1,
      friction: 3,
      useNativeDriver: true,
    }).start();
  };

  const rotateInterpolation = rotateAnim.interpolate({
    inputRange: [0, 1],
    outputRange: ["0deg", "360deg"],
  });

  const glowRadius = glowAnim.interpolate({
    inputRange: [0, 1],
    outputRange: [0, 25],
  });

  const getIcon = (): keyof typeof Ionicons.glyphMap => {
    switch (recordingState) {
      case "recording":
        return "stop";
      case "processing":
        return "sync";
      case "playing":
        return "volume-high";
      case "error":
        return "alert-circle";
      default:
        return "mic";
    }
  };

  const getButtonColors = () => {
    switch (recordingState) {
      case "recording":
        return { bg: "#FF3B5C", icon: "#FFFFFF" };
      case "processing":
        return { bg: "#6C5CE7", icon: "#FFFFFF" };
      case "playing":
        return { bg: "#00D2FF", icon: "#FFFFFF" };
      case "error":
        return { bg: "#FF6B6B", icon: "#FFFFFF" };
      default:
        return { bg: "#6C5CE7", icon: "#FFFFFF" };
    }
  };

  const colors = getButtonColors();
  const isDisabled = recordingState === "processing";

  // Metering-based scale for outer ring during recording
  const meterScale =
    recordingState === "recording"
      ? 1 + Math.max(0, (metering + 50) / 50) * 0.3
      : 1;

  return (
    <View style={styles.container}>
      {/* Outer glow rings */}
      <Animated.View
        style={[
          styles.outerRing,
          {
            transform: [{ scale: Animated.multiply(pulseAnim, meterScale) }],
            backgroundColor:
              recordingState === "recording"
                ? "rgba(255, 59, 92, 0.12)"
                : "rgba(108, 92, 231, 0.08)",
          },
        ]}
      />
      <Animated.View
        style={[
          styles.middleRing,
          {
            transform: [{ scale: pulseAnim }],
            backgroundColor:
              recordingState === "recording"
                ? "rgba(255, 59, 92, 0.2)"
                : "rgba(108, 92, 231, 0.12)",
          },
        ]}
      />

      {/* Main button */}
      <Pressable
        onPress={onPress}
        onPressIn={handlePressIn}
        onPressOut={handlePressOut}
        disabled={isDisabled}
        style={{ borderRadius: 999 }}
      >
        <Animated.View
          style={[
            styles.button,
            {
              backgroundColor: colors.bg,
              transform: [
                { scale: Animated.multiply(scaleAnim, 1) },
                ...(recordingState === "processing"
                  ? [{ rotate: rotateInterpolation }]
                  : []),
              ],
              shadowColor: colors.bg,
              shadowOpacity: recordingState === "idle" ? 0.3 : 0.6,
              shadowRadius: recordingState === "recording" ? 20 : 12,
            },
          ]}
        >
          <Ionicons name={getIcon()} size={36} color={colors.icon} />
        </Animated.View>
      </Pressable>
    </View>
  );
}

const BUTTON_SIZE = 80;

const styles = StyleSheet.create({
  container: {
    width: BUTTON_SIZE * 2,
    height: BUTTON_SIZE * 2,
    alignItems: "center",
    justifyContent: "center",
  },
  outerRing: {
    position: "absolute",
    width: BUTTON_SIZE * 1.8,
    height: BUTTON_SIZE * 1.8,
    borderRadius: BUTTON_SIZE,
  },
  middleRing: {
    position: "absolute",
    width: BUTTON_SIZE * 1.4,
    height: BUTTON_SIZE * 1.4,
    borderRadius: BUTTON_SIZE,
  },
  button: {
    width: BUTTON_SIZE,
    height: BUTTON_SIZE,
    borderRadius: BUTTON_SIZE / 2,
    alignItems: "center",
    justifyContent: "center",
    elevation: 8,
    shadowOffset: { width: 0, height: 4 },
  },
});
