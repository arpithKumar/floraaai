import { StyleSheet, Text, View } from "react-native";

import { Severity } from "@/api/scans";
import { BrandColors } from "@/constants/theme";

const SEVERITY_CONFIG: Record<Severity, { label: string; color: string }> = {
  HEALTHY: { label: "Healthy", color: BrandColors.healthyGreen },
  MILD: { label: "Mild", color: BrandColors.warningAmber },
  SEVERE: { label: "Severe", color: BrandColors.dangerRed },
};

export function SeverityBadge({ severity }: { severity: Severity }) {
  const config = SEVERITY_CONFIG[severity];
  return (
    <View style={[styles.badge, { backgroundColor: `${config.color}22` }]}>
      <View style={[styles.dot, { backgroundColor: config.color }]} />
      <Text style={[styles.text, { color: config.color }]}>{config.label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  badge: {
    flexDirection: "row",
    alignItems: "center",
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 999,
    gap: 4,
    alignSelf: "flex-start",
  },
  dot: { width: 6, height: 6, borderRadius: 3 },
  text: { fontSize: 12, fontWeight: "600" },
});
