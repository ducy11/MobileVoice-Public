/**
 * MobileVoice - Waveform Visualizer Component
 * Animated audio waveform bars that respond to microphone input levels.
 */
import React, { useEffect, useRef } from "react";
import { View, StyleSheet, Animated, Easing } from "react-native";

interface WaveformVisualizerProps {
  isActive: boolean;
  metering: number; // dB value, typically -160 to 0
  barCount?: number;
  color?: string;
  height?: number;
}

export function WaveformVisualizer({
  isActive,
  metering,
  barCount = 28,
  color = "#6C5CE7",
  height = 50,
}: WaveformVisualizerProps) {
  const barAnims = useRef<Animated.Value[]>(
    Array.from({ length: barCount }, () => new Animated.Value(0.1))
  ).current;

  useEffect(() => {
    if (isActive) {
      // Normalize metering from dB (-160 to 0) to 0-1 range
      const normalizedLevel = Math.max(
        0,
        Math.min(1, (metering + 60) / 60)
      );

      barAnims.forEach((anim, index) => {
        // Create a wave pattern - bars near center are taller
        const centerDistance = Math.abs(index - barCount / 2) / (barCount / 2);
        const baseHeight = 0.15;
        const maxVariation = normalizedLevel * (1 - centerDistance * 0.5);

        // Add some randomness for natural look
        const randomFactor = 0.7 + Math.random() * 0.3;
        const targetHeight = Math.max(
          baseHeight,
          maxVariation * randomFactor
        );

        Animated.timing(anim, {
          toValue: targetHeight,
          duration: 80 + Math.random() * 60,
          easing: Easing.out(Easing.ease),
          useNativeDriver: true,
        }).start();
      });
    } else {
      // Reset all bars to minimum
      barAnims.forEach((anim) => {
        Animated.timing(anim, {
          toValue: 0.1,
          duration: 300,
          easing: Easing.out(Easing.ease),
          useNativeDriver: true,
        }).start();
      });
    }
  }, [isActive, metering]);

  return (
    <View style={[styles.container, { height }]}>
      {barAnims.map((anim, index) => (
        <Animated.View
          key={index}
          style={[
            styles.bar,
            {
              backgroundColor: color,
              height,
              transform: [{ scaleY: anim }],
              opacity: isActive ? 0.9 : 0.3,
            },
          ]}
        />
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 2.5,
    paddingHorizontal: 20,
  },
  bar: {
    width: 3,
    borderRadius: 2,
  },
});
