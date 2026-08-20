import { Stack, useLocalSearchParams } from "expo-router";
import { FlatList, Pressable, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { SeverityBadge } from "@/components/severity-badge";
import { BrandColors } from "@/constants/theme";
import { usePlants } from "@/hooks/use-plants";
import { usePlantHistoryInfinite } from "@/hooks/use-scans";
import { formatRelativeTime } from "@/utils/format-date";

export default function PlantDetailScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { data: plants } = usePlants();
  const plant = plants?.find((p) => p.id === id);

  const { data, isLoading, isFetchingNextPage, hasNextPage, fetchNextPage } =
    usePlantHistoryInfinite(id);
  const scans = data?.pages.flatMap((page) => page.content) ?? [];

  return (
    <SafeAreaView style={styles.flex} edges={["top"]}>
      <Stack.Screen options={{ title: plant?.nickname ?? "Plant" }} />

      <View style={styles.header}>
        <View style={styles.plantIcon}>
          <Text style={styles.plantIconText}>
            {(plant?.nickname ?? "?").charAt(0).toUpperCase()}
          </Text>
        </View>
        <Text style={styles.title}>{plant?.nickname ?? "Plant"}</Text>
        {plant?.species && <Text style={styles.species}>{plant.species}</Text>}
      </View>

      <Text style={styles.sectionTitle}>Scan History</Text>

      {isLoading ? (
        <Text style={styles.loadingText}>Loading…</Text>
      ) : scans.length === 0 ? (
        <View style={styles.emptyState}>
          <Text style={styles.emptyStateText}>
            No scans for this plant yet.
          </Text>
        </View>
      ) : (
        <FlatList
          data={scans}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.list}
          renderItem={({ item }) => (
            <View style={styles.row}>
              <View style={styles.rowMain}>
                <Text style={styles.disease}>{item.diseaseDisplayName}</Text>
                <Text style={styles.meta}>
                  {formatRelativeTime(item.createdAt)} ·{" "}
                  {Math.round(item.confidence * 100)}% confidence
                </Text>
              </View>
              <SeverityBadge severity={item.severity} />
            </View>
          )}
          ListFooterComponent={
            hasNextPage ? (
              <Pressable
                style={styles.loadMoreButton}
                onPress={() => fetchNextPage()}
                disabled={isFetchingNextPage}
              >
                <Text style={styles.loadMoreText}>
                  {isFetchingNextPage ? "Loading…" : "Load More"}
                </Text>
              </Pressable>
            ) : null
          }
        />
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1, backgroundColor: BrandColors.sandBackground },
  header: { alignItems: "center", paddingTop: 24, paddingBottom: 16 },
  plantIcon: {
    width: 56,
    height: 56,
    borderRadius: 16,
    backgroundColor: BrandColors.sagePrimary,
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 10,
  },
  plantIconText: { color: "#FFFFFF", fontSize: 22, fontWeight: "700" },
  title: { fontSize: 22, fontWeight: "700", color: BrandColors.charcoalText },
  species: {
    fontSize: 14,
    color: BrandColors.charcoalText,
    opacity: 0.6,
    marginTop: 2,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: "600",
    color: BrandColors.charcoalText,
    paddingHorizontal: 20,
    marginBottom: 8,
  },
  loadingText: {
    textAlign: "center",
    marginTop: 40,
    color: BrandColors.charcoalText,
    opacity: 0.6,
  },
  emptyState: {
    backgroundColor: "#FFFFFF",
    borderRadius: 16,
    padding: 20,
    marginHorizontal: 20,
  },
  emptyStateText: {
    color: BrandColors.charcoalText,
    opacity: 0.6,
    fontSize: 14,
    textAlign: "center",
  },
  list: { paddingHorizontal: 20, gap: 8, paddingBottom: 20 },
  row: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    backgroundColor: "#FFFFFF",
    borderRadius: 14,
    padding: 14,
  },
  rowMain: { flex: 1 },
  disease: { fontSize: 15, fontWeight: "600", color: BrandColors.charcoalText },
  meta: {
    fontSize: 13,
    color: BrandColors.charcoalText,
    opacity: 0.5,
    marginTop: 2,
  },
  loadMoreButton: { alignItems: "center", padding: 14 },
  loadMoreText: { color: BrandColors.sagePrimary, fontWeight: "600" },
});
