/**
 * MobileVoice - Settings Screen
 * Configure server URL, audio preferences, and app settings.
 */
import React, { useState, useEffect } from "react";
import AsyncStorage from '@react-native-async-storage/async-storage';
import {
  View,
  Text,
  TextInput,
  Switch,
  StyleSheet,
  ScrollView,
  Pressable,
  Alert,
} from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { Ionicons } from "@expo/vector-icons";
import { useChatStore } from "@/store/chatStore";
import { apiService } from "@/services/api";
import { HealthResponse } from "@/types";

export default function SettingsScreen() {
  const insets = useSafeAreaInsets();
  const { settings, updateSettings, clearMessages, setConnected } =
    useChatStore();
  const [serverUrl, setServerUrl] = useState(settings.serverUrl);
  const [healthStatus, setHealthStatus] = useState<HealthResponse | null>(null);
  const [isChecking, setIsChecking] = useState(false);

  useEffect(() => {
    const loadSavedUrl = async () => {
      try {
        const savedUrl = await AsyncStorage.getItem('SAVED_SERVER_URL');
        if (savedUrl) {
          setServerUrl(savedUrl);
          apiService.setBaseUrl(savedUrl);
          updateSettings({ serverUrl: savedUrl });
        }
      } catch (e) {
        console.error('Lỗi khi tải URL:', e);
      }
    };
    loadSavedUrl();
  }, [updateSettings]);

  const handleCheckConnection = async () => {
    setIsChecking(true);
    try {
      apiService.setBaseUrl(serverUrl);
      updateSettings({ serverUrl });
      const health = await apiService.checkHealth();

      await AsyncStorage.setItem('SAVED_SERVER_URL', serverUrl);
      updateSettings({ serverUrl });

      setHealthStatus(health);
      setConnected(true);
      Alert.alert("✅ Kết nối thành công!", "Server đang hoạt động.");
    } catch (error: any) {
      setHealthStatus(null);
      setConnected(false);
      Alert.alert(
        "❌ Không thể kết nối",
        `Kiểm tra lại URL server.\n\nLỗi: ${error.message}`
      );
    } finally {
      setIsChecking(false);
    }
  };

  const handleClearHistory = () => {
    Alert.alert(
      "Xóa lịch sử",
      "Bạn có chắc muốn xóa toàn bộ lịch sử hội thoại?",
      [
        { text: "Hủy", style: "cancel" },
        {
          text: "Xóa",
          style: "destructive",
          onPress: () => clearMessages(),
        },
      ]
    );
  };

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      <LinearGradient
        colors={["#0A0A1A", "#111128", "#0D0D22"]}
        style={StyleSheet.absoluteFill}
      />

      <View style={styles.header}>
        <Text style={styles.headerTitle}>Cài đặt</Text>
      </View>

      <ScrollView
        style={styles.content}
        contentContainerStyle={styles.contentContainer}
        showsVerticalScrollIndicator={false}
      >
        {/* Server Connection */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>🖥️ Kết nối Server</Text>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>URL Server</Text>
            <TextInput
              style={styles.input}
              value={serverUrl}
              onChangeText={setServerUrl}
              placeholder="http://192.168.1.100:8000"
              placeholderTextColor="rgba(255,255,255,0.3)"
              autoCapitalize="none"
              autoCorrect={false}
              keyboardType="url"
            />
          </View>

          <Pressable
            style={[styles.checkButton, isChecking && styles.checkButtonLoading]}
            onPress={handleCheckConnection}
            disabled={isChecking}
          >
            <Ionicons
              name={isChecking ? "sync" : "wifi"}
              size={18}
              color="#FFFFFF"
            />
            <Text style={styles.checkButtonText}>
              {isChecking ? "Đang kiểm tra..." : "Kiểm tra kết nối"}
            </Text>
          </Pressable>

          {/* Health status display */}
          {healthStatus && (
            <View style={styles.healthStatus}>
              <StatusRow
                label="Speech-to-Text (STT)"
                active={healthStatus.stt_loaded}
              />
              <StatusRow
                label="AI Model (LLM)"
                active={healthStatus.llm_configured}
              />
              <StatusRow
                label="Text-to-Speech (TTS)"
                active={healthStatus.tts_loaded}
              />
            </View>
          )}
        </View>

        {/* Audio Settings */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>🔊 Âm thanh</Text>

          <View style={styles.settingRow}>
            <View style={styles.settingInfo}>
              <Text style={styles.settingLabel}>Tự động phát trả lời</Text>
              <Text style={styles.settingDesc}>
                Phát giọng nói AI ngay khi nhận được
              </Text>
            </View>
            <Switch
              value={settings.autoPlayResponse}
              onValueChange={(value) =>
                updateSettings({ autoPlayResponse: value })
              }
              trackColor={{ false: "#333", true: "rgba(108, 92, 231, 0.5)" }}
              thumbColor={settings.autoPlayResponse ? "#6C5CE7" : "#888"}
            />
          </View>

          <View style={styles.settingRow}>
            <View style={styles.settingInfo}>
              <Text style={styles.settingLabel}>Phản hồi rung</Text>
              <Text style={styles.settingDesc}>
                Rung nhẹ khi bắt đầu/dừng ghi âm
              </Text>
            </View>
            <Switch
              value={settings.hapticFeedback}
              onValueChange={(value) =>
                updateSettings({ hapticFeedback: value })
              }
              trackColor={{ false: "#333", true: "rgba(108, 92, 231, 0.5)" }}
              thumbColor={settings.hapticFeedback ? "#6C5CE7" : "#888"}
            />
          </View>
        </View>

        {/* Data */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>📋 Dữ liệu</Text>

          <Pressable style={styles.dangerButton} onPress={handleClearHistory}>
            <Ionicons name="trash-outline" size={18} color="#FF6B6B" />
            <Text style={styles.dangerButtonText}>Xóa lịch sử hội thoại</Text>
          </Pressable>
        </View>

        {/* About */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>ℹ️ Thông tin</Text>
          <View style={styles.aboutInfo}>
            <Text style={styles.aboutText}>MobileVoice v0.1.0</Text>
            <Text style={styles.aboutDesc}>
              Trợ lý giọng nói tiếng Việt với AI
            </Text>
            <Text style={styles.aboutDesc}>
              STT: PhoWhisper • LLM: Azure OpenAI • TTS: Piper
            </Text>
          </View>
        </View>
      </ScrollView>
    </View>
  );
}

function StatusRow({ label, active }: { label: string; active: boolean }) {
  return (
    <View style={styles.statusRow}>
      <View
        style={[
          styles.statusDot,
          { backgroundColor: active ? "#00E676" : "#FF6B6B" },
        ]}
      />
      <Text style={styles.statusLabel}>{label}</Text>
      <Text style={[styles.statusValue, { color: active ? "#00E676" : "#FF6B6B" }]}>
        {active ? "Sẵn sàng" : "Chưa sẵn sàng"}
      </Text>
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
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: "rgba(108, 92, 231, 0.1)",
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: "700",
    color: "#FFFFFF",
  },
  content: {
    flex: 1,
  },
  contentContainer: {
    padding: 20,
    paddingBottom: 40,
  },
  section: {
    marginBottom: 28,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: "700",
    color: "#FFFFFF",
    marginBottom: 16,
  },
  inputGroup: {
    marginBottom: 12,
  },
  label: {
    fontSize: 13,
    color: "rgba(255, 255, 255, 0.6)",
    marginBottom: 6,
  },
  input: {
    backgroundColor: "rgba(255, 255, 255, 0.06)",
    borderWidth: 1,
    borderColor: "rgba(108, 92, 231, 0.2)",
    borderRadius: 12,
    paddingHorizontal: 16,
    paddingVertical: 12,
    fontSize: 15,
    color: "#FFFFFF",
  },
  checkButton: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: "#6C5CE7",
    paddingVertical: 12,
    borderRadius: 12,
    gap: 8,
  },
  checkButtonLoading: {
    opacity: 0.7,
  },
  checkButtonText: {
    color: "#FFFFFF",
    fontSize: 15,
    fontWeight: "600",
  },
  healthStatus: {
    marginTop: 16,
    backgroundColor: "rgba(255, 255, 255, 0.04)",
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: "rgba(108, 92, 231, 0.1)",
  },
  statusRow: {
    flexDirection: "row",
    alignItems: "center",
    paddingVertical: 8,
  },
  statusDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginRight: 10,
  },
  statusLabel: {
    flex: 1,
    fontSize: 14,
    color: "rgba(255, 255, 255, 0.7)",
  },
  statusValue: {
    fontSize: 13,
    fontWeight: "600",
  },
  settingRow: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    backgroundColor: "rgba(255, 255, 255, 0.04)",
    paddingHorizontal: 16,
    paddingVertical: 14,
    borderRadius: 12,
    marginBottom: 8,
    borderWidth: 1,
    borderColor: "rgba(108, 92, 231, 0.08)",
  },
  settingInfo: {
    flex: 1,
    marginRight: 12,
  },
  settingLabel: {
    fontSize: 15,
    color: "#FFFFFF",
    fontWeight: "500",
  },
  settingDesc: {
    fontSize: 12,
    color: "rgba(255, 255, 255, 0.4)",
    marginTop: 2,
  },
  dangerButton: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: "rgba(255, 107, 107, 0.1)",
    paddingVertical: 12,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "rgba(255, 107, 107, 0.2)",
    gap: 8,
  },
  dangerButtonText: {
    color: "#FF6B6B",
    fontSize: 15,
    fontWeight: "600",
  },
  aboutInfo: {
    backgroundColor: "rgba(255, 255, 255, 0.04)",
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: "rgba(108, 92, 231, 0.08)",
  },
  aboutText: {
    fontSize: 16,
    color: "#FFFFFF",
    fontWeight: "600",
    marginBottom: 4,
  },
  aboutDesc: {
    fontSize: 13,
    color: "rgba(255, 255, 255, 0.4)",
    marginTop: 2,
  },
});
