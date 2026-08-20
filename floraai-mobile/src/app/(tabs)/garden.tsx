import { useState } from "react";
import {
  FlatList,
  Pressable,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { BrandColors } from "@/constants/theme";
import { useCreatePlant, usePlants } from "@/hooks/use-plants";
import { Link } from "expo-router";

export default function GardenScreen() {
  const { data: plants, isLoading } = usePlants();
  const createPlant = useCreatePlant();

  const [showForm, setShowForm] = useState(false);
  const [nickname, setNickname] = useState("");
  const [species, setSpecies] = useState("");

  const handleAdd = () => {
    if (!nickname.trim()) return;
    createPlant.mutate(
      { nickname: nickname.trim(), species: species.trim() || undefined },
      {
        onSuccess: () => {
          setNickname("");
          setSpecies("");
          setShowForm(false);
        },
      },
    );
  };

  return (
    <SafeAreaView style={styles.flex} edges={["top"]}>
      <View style={styles.header}>
        <Text style={styles.title}>My Garden</Text>
        <Pressable
          style={styles.addButton}
          onPress={() => setShowForm((v) => !v)}
        >
          <Text style={styles.addButtonText}>
            {showForm ? "Cancel" : "+ Add Plant"}
          </Text>
        </Pressable>
      </View>

      {showForm && (
        <View style={styles.form}>
          <TextInput
            style={styles.input}
            placeholder="Nickname (e.g. Balcony Monstera)"
            placeholderTextColor="#9CA3AF"
            value={nickname}
            onChangeText={setNickname}
          />
          <TextInput
            style={styles.input}
            placeholder="Species (optional)"
            placeholderTextColor="#9CA3AF"
            value={species}
            onChangeText={setSpecies}
          />
          <Pressable
            style={styles.submitButton}
            onPress={handleAdd}
            disabled={createPlant.isPending}
          >
            <Text style={styles.submitButtonText}>
              {createPlant.isPending ? "Adding…" : "Add Plant"}
            </Text>
          </Pressable>
        </View>
      )}

      {isLoading ? (
        <Text style={styles.loadingText}>Loading…</Text>
      ) : !plants || plants.length === 0 ? (
        <View style={styles.emptyState}>
          <Text style={styles.emptyStateText}>
            No plants yet. Add one to start tracking its health over time.
          </Text>
        </View>
      ) : (
        <FlatList
          data={plants}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.list}
          renderItem={({ item }) => (
            <Link
              href={{ pathname: "/plant/[id]", params: { id: item.id } }}
              asChild
            >
              <Pressable style={styles.plantCard}>
                <View style={styles.plantIcon}>
                  <Text style={styles.plantIconText}>
                    {item.nickname.charAt(0).toUpperCase()}
                  </Text>
                </View>
                <View>
                  <Text style={styles.plantName}>{item.nickname}</Text>
                  {item.species && (
                    <Text style={styles.plantSpecies}>{item.species}</Text>
                  )}
                </View>
              </Pressable>
            </Link>
          )}
        />
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1, backgroundColor: BrandColors.sandBackground },
  header: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    padding: 20,
    paddingBottom: 12,
  },
  title: { fontSize: 26, fontWeight: "700", color: BrandColors.charcoalText },
  addButton: {
    backgroundColor: BrandColors.sagePrimary,
    borderRadius: 10,
    paddingHorizontal: 14,
    paddingVertical: 8,
  },
  addButtonText: { color: "#FFFFFF", fontWeight: "600", fontSize: 14 },
  form: {
    backgroundColor: "#FFFFFF",
    borderRadius: 16,
    padding: 16,
    marginHorizontal: 20,
    marginBottom: 16,
    gap: 10,
  },
  input: {
    borderWidth: 1,
    borderColor: "#E5E7EB",
    borderRadius: 10,
    padding: 12,
    fontSize: 15,
    color: BrandColors.charcoalText,
  },
  submitButton: {
    backgroundColor: BrandColors.sagePrimary,
    borderRadius: 10,
    padding: 12,
    alignItems: "center",
  },
  submitButtonText: { color: "#FFFFFF", fontWeight: "600", fontSize: 15 },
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
  list: { paddingHorizontal: 20, gap: 10 },
  plantCard: {
    flexDirection: "row",
    alignItems: "center",
    gap: 12,
    backgroundColor: "#FFFFFF",
    borderRadius: 14,
    padding: 14,
  },
  plantIcon: {
    width: 44,
    height: 44,
    borderRadius: 12,
    backgroundColor: BrandColors.sagePrimary,
    alignItems: "center",
    justifyContent: "center",
  },
  plantIconText: { color: "#FFFFFF", fontSize: 18, fontWeight: "700" },
  plantName: {
    fontSize: 16,
    fontWeight: "600",
    color: BrandColors.charcoalText,
  },
  plantSpecies: {
    fontSize: 13,
    color: BrandColors.charcoalText,
    opacity: 0.6,
    marginTop: 1,
  },
});
