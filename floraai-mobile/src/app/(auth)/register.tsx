import { Link } from "expo-router";
import { useState } from "react";
import {
  KeyboardAvoidingView,
  Platform,
  Pressable,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { BrandColors } from "@/constants/theme";
import { useAuthStore } from "@/stores/auth-store";

export default function RegisterScreen() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const register = useAuthStore((state) => state.register);
  const error = useAuthStore((state) => state.error);
  const [linkHovered, setLinkHovered] = useState(false);
  const [linkPressed, setLinkPressed] = useState(false);

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      await register(email, password);
    } catch {
      // error already surfaced via the store's `error` field
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <KeyboardAvoidingView
      style={styles.flex}
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <SafeAreaView style={styles.flex}>
        <View style={styles.container}>
          <View style={styles.hero}>
            <View style={styles.badge}>
              <Text style={styles.badgeText}>F</Text>
            </View>
            <Text style={styles.title}>Create Account</Text>
            <Text style={styles.tagline}>Start growing with FloraAI</Text>
          </View>

          <View style={styles.card}>
            <View>
              <Text style={styles.label}>Email</Text>
              <TextInput
                style={styles.input}
                placeholder="you@example.com"
                placeholderTextColor="#9CA3AF"
                autoCapitalize="none"
                keyboardType="email-address"
                value={email}
                onChangeText={setEmail}
              />
            </View>

            <View>
              <Text style={styles.label}>Password</Text>
              <TextInput
                style={styles.input}
                placeholder="At least 8 characters"
                placeholderTextColor="#9CA3AF"
                secureTextEntry
                value={password}
                onChangeText={setPassword}
              />
            </View>

            {error && <Text style={styles.error}>{error}</Text>}

            <Pressable
              style={styles.button}
              onPress={handleSubmit}
              disabled={submitting}
            >
              <Text style={styles.buttonText}>
                {submitting ? "Creating account…" : "Sign Up"}
              </Text>
            </Pressable>
          </View>

          <View style={styles.linkRow}>
            <Text style={styles.linkLead}>Already have an account? </Text>
            <Link href="/login" asChild>
              <Pressable
                onHoverIn={() => setLinkHovered(true)}
                onHoverOut={() => setLinkHovered(false)}
                onPressIn={() => setLinkPressed(true)}
                onPressOut={() => setLinkPressed(false)}
              >
                <Text
                  style={[
                    styles.linkAction,
                    linkHovered && styles.linkActionHover,
                    linkPressed && styles.linkActionPressed,
                  ]}
                >
                  Log in
                </Text>
              </Pressable>
            </Link>
          </View>
        </View>
      </SafeAreaView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  container: {
    flex: 1,
    justifyContent: "center",
    paddingHorizontal: 24,
    backgroundColor: BrandColors.sandBackground,
  },
  hero: { alignItems: "center", marginBottom: 40 },
  badge: {
    width: 80,
    height: 80,
    borderRadius: 24,
    backgroundColor: BrandColors.sagePrimary,
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 16,
  },
  badgeText: { fontSize: 30, fontWeight: "700", color: "#FFFFFF" },
  title: { fontSize: 30, fontWeight: "700", color: BrandColors.charcoalText },
  tagline: {
    fontSize: 16,
    color: BrandColors.charcoalText,
    opacity: 0.6,
    marginTop: 4,
  },
  card: {
    backgroundColor: "#FFFFFF",
    borderRadius: 16,
    padding: 20,
    gap: 12,
    shadowColor: "#000",
    shadowOpacity: 0.06,
    shadowRadius: 12,
    shadowOffset: { width: 0, height: 4 },
    elevation: 2,
  },
  label: {
    fontSize: 14,
    fontWeight: "500",
    color: BrandColors.charcoalText,
    opacity: 0.7,
    marginBottom: 4,
  },
  input: {
    borderWidth: 1,
    borderColor: "#E5E7EB",
    borderRadius: 12,
    padding: 12,
    fontSize: 16,
    color: BrandColors.charcoalText,
    backgroundColor: "#FFFFFF",
  },
  error: { color: BrandColors.dangerRed, fontSize: 14 },
  button: {
    backgroundColor: BrandColors.sagePrimary,
    borderRadius: 12,
    padding: 16,
    alignItems: "center",
    marginTop: 4,
  },
  buttonText: { color: "#FFFFFF", fontSize: 16, fontWeight: "600" },
  link: {
    textAlign: "center",
    marginTop: 24,
    color: BrandColors.sagePrimary,
    fontSize: 16,
  },
  linkBold: { fontWeight: "600" },
  linkRow: { flexDirection: "row", justifyContent: "center", marginTop: 24 },
  linkLead: { fontSize: 16, color: BrandColors.charcoalText, opacity: 0.6 },
  linkAction: {
    fontWeight: "600",
    color: BrandColors.sagePrimary,
    userSelect: "none",
  },
  linkActionHover: { textDecorationLine: "underline" },
  linkActionPressed: { color: BrandColors.charcoalText },
});
