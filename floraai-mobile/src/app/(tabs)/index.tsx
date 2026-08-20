import { Link } from "expo-router";
import { FlatList, Pressable, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { SeverityBadge } from "@/components/severity-badge";
import { BottomTabInset, BrandColors } from "@/constants/theme";
import { usePlants } from "@/hooks/use-plants";
import { useScans } from "@/hooks/use-scans";
import { formatRelativeTime } from "@/utils/format-date";

export default function DashboardScreen() {
  const { data: plants } = usePlants();
  const { data: scansPage } = useScans();

  const recentScans = scansPage?.content.slice(0, 5) ?? [];

  return (
    <SafeAreaView style={styles.flex} edges={["top"]}>
      <View style={styles.container}>
        <Text style={styles.greeting}>Welcome back</Text>
        <Text style={styles.subGreeting}>
          Here&apos;s how your garden is doing
        </Text>

        <View style={styles.statsRow}>
          <View style={styles.statCard}>
            <Text style={styles.statValue}>{plants?.length ?? 0}</Text>
            <Text style={styles.statLabel}>Plants</Text>
          </View>
          <View style={styles.statCard}>
            <Text style={styles.statValue}>
              {scansPage?.totalElements ?? 0}
            </Text>
            <Text style={styles.statLabel}>Scans</Text>
          </View>
        </View>

        <Text style={styles.sectionTitle}>Recent Scans</Text>

        {recentScans.length === 0 ? (
          <View style={styles.emptyState}>
            <Text style={styles.emptyStateText}>
              No scans yet. Tap the camera button to diagnose your first plant.
            </Text>
          </View>
        ) : (
          <FlatList
            data={recentScans}
            keyExtractor={(item) => item.id}
            scrollEnabled={false}
            renderItem={({ item }) => (
              <View style={styles.scanRow}>
                <View style={styles.scanRowMain}>
                  <Text style={styles.scanDisease}>
                    {item.diseaseDisplayName}
                  </Text>
                  <Text style={styles.scanTime}>
                    {formatRelativeTime(item.createdAt)}
                  </Text>
                </View>
                <SeverityBadge severity={item.severity} />
              </View>
            )}
          />
        )}
      </View>

      <Link href="/scan" asChild>
        <Pressable style={styles.fab}>
          <Text style={styles.fabIcon}>+</Text>
        </Pressable>
      </Link>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1, backgroundColor: BrandColors.sandBackground },
  container: { flex: 1, padding: 20 },
  greeting: {
    fontSize: 26,
    fontWeight: "700",
    color: BrandColors.charcoalText,
  },
  subGreeting: {
    fontSize: 15,
    color: BrandColors.charcoalText,
    opacity: 0.6,
    marginTop: 2,
    marginBottom: 20,
  },
  statsRow: { flexDirection: "row", gap: 12, marginBottom: 24 },
  statCard: {
    flex: 1,
    backgroundColor: "#FFFFFF",
    borderRadius: 16,
    padding: 16,
    alignItems: "center",
    shadowColor: "#000",
    shadowOpacity: 0.05,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 2 },
    elevation: 1,
  },
  statValue: {
    fontSize: 24,
    fontWeight: "700",
    color: BrandColors.sagePrimary,
  },
  statLabel: {
    fontSize: 13,
    color: BrandColors.charcoalText,
    opacity: 0.6,
    marginTop: 2,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: "600",
    color: BrandColors.charcoalText,
    marginBottom: 12,
  },
  emptyState: { backgroundColor: "#FFFFFF", borderRadius: 16, padding: 20 },
  emptyStateText: {
    color: BrandColors.charcoalText,
    opacity: 0.6,
    fontSize: 14,
    textAlign: "center",
  },
  scanRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    backgroundColor: "#FFFFFF",
    borderRadius: 12,
    padding: 14,
    marginBottom: 8,
  },
  scanRowMain: { flex: 1 },
  scanDisease: {
    fontSize: 15,
    fontWeight: "600",
    color: BrandColors.charcoalText,
  },
  scanTime: {
    fontSize: 13,
    color: BrandColors.charcoalText,
    opacity: 0.5,
    marginTop: 2,
  },
  fab: {
    position: "absolute",
    bottom: BottomTabInset + 16,
    alignSelf: "center",
    width: 60,
    height: 60,
    borderRadius: 30,
    backgroundColor: BrandColors.sagePrimary,
    alignItems: "center",
    justifyContent: "center",
    shadowColor: "#000",
    shadowOpacity: 0.2,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 4 },
    elevation: 4,
  },
  fabIcon: { fontSize: 32, color: "#FFFFFF", fontWeight: "300", marginTop: -2 },
});
