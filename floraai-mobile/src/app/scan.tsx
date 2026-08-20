import * as ImagePicker from "expo-image-picker";
import { router } from "expo-router";
import { useState } from "react";
import {
  ActivityIndicator,
  Image,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { SeverityBadge } from "@/components/severity-badge";
import { BrandColors } from "@/constants/theme";
import { useDisease } from "@/hooks/use-disease";
import { useCreateScan } from "@/hooks/use-scans";

type Phase = "capture" | "preview" | "uploading" | "result" | "error";

export default function ScanScreen() {
  const [phase, setPhase] = useState<Phase>("capture");
  const [image, setImage] = useState<ImagePicker.ImagePickerAsset | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const createScan = useCreateScan();
  const disease = useDisease(createScan.data?.disease);

  const pickFromCamera = async () => {
    const permission = await ImagePicker.requestCameraPermissionsAsync();
    if (!permission.granted) {
      setErrorMessage("Camera permission is required to scan a plant.");
      setPhase("error");
      return;
    }
    const result = await ImagePicker.launchCameraAsync({ quality: 0.8 });
    if (!result.canceled && result.assets[0]) {
      setImage(result.assets[0]);
      setPhase("preview");
    }
  };

  const pickFromGallery = async () => {
    const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permission.granted) {
      setErrorMessage(
        "Photo library permission is required to select an image.",
      );
      setPhase("error");
      return;
    }
    const result = await ImagePicker.launchImageLibraryAsync({ quality: 0.8 });
    if (!result.canceled && result.assets[0]) {
      setImage(result.assets[0]);
      setPhase("preview");
    }
  };

  const handleDiagnose = () => {
    if (!image) return;
    setPhase("uploading");
    createScan.mutate(
      {
        imageUri: image.uri,
        fileName: image.fileName ?? "scan.jpg",
        mimeType: image.mimeType ?? "image/jpeg",
      },
      {
        onSuccess: () => setPhase("result"),
        onError: () => {
          setErrorMessage(
            "Something went wrong analyzing your plant. Please try again.",
          );
          setPhase("error");
        },
      },
    );
  };

  const reset = () => {
    setImage(null);
    setErrorMessage(null);
    setPhase("capture");
  };

  return (
    <SafeAreaView style={styles.flex} edges={["top", "bottom"]}>
      {phase === "capture" && (
        <View style={styles.centerContainer}>
          <Text style={styles.title}>Scan a Plant</Text>
          <Text style={styles.subtitle}>
            Take a clear photo of the leaf you&apos;d like diagnosed
          </Text>

          <Pressable style={styles.primaryButton} onPress={pickFromCamera}>
            <Text style={styles.primaryButtonText}>Take Photo</Text>
          </Pressable>
          <Pressable style={styles.secondaryButton} onPress={pickFromGallery}>
            <Text style={styles.secondaryButtonText}>Choose from Gallery</Text>
          </Pressable>
          <Pressable style={styles.cancelButton} onPress={() => router.back()}>
            <Text style={styles.cancelButtonText}>Cancel</Text>
          </Pressable>
        </View>
      )}

      {phase === "preview" && image && (
        <View style={styles.centerContainer}>
          <Image source={{ uri: image.uri }} style={styles.previewImage} />
          <Pressable style={styles.primaryButton} onPress={handleDiagnose}>
            <Text style={styles.primaryButtonText}>Diagnose This</Text>
          </Pressable>
          <Pressable style={styles.secondaryButton} onPress={reset}>
            <Text style={styles.secondaryButtonText}>Retake</Text>
          </Pressable>
        </View>
      )}

      {phase === "uploading" && (
        <View style={styles.centerContainer}>
          <ActivityIndicator size="large" color={BrandColors.sagePrimary} />
          <Text style={styles.subtitle}>Analyzing your plant…</Text>
        </View>
      )}

      {phase === "error" && (
        <View style={styles.centerContainer}>
          <Text style={styles.title}>Something went wrong</Text>
          <Text style={styles.subtitle}>{errorMessage}</Text>
          <Pressable style={styles.primaryButton} onPress={reset}>
            <Text style={styles.primaryButtonText}>Try Again</Text>
          </Pressable>
        </View>
      )}

      {phase === "result" && createScan.data && (
        <ScrollView contentContainerStyle={styles.resultContainer}>
          {image && (
            <Image source={{ uri: image.uri }} style={styles.resultImage} />
          )}

          <View style={styles.resultHeader}>
            <Text style={styles.resultDisease}>
              {createScan.data.diseaseDisplayName}
            </Text>
            <SeverityBadge severity={createScan.data.severity} />
          </View>
          <Text style={styles.resultConfidence}>
            {Math.round(createScan.data.confidence * 100)}% confidence
          </Text>

          {disease.isLoading ? (
            <Text style={styles.subtitle}>Loading treatment info…</Text>
          ) : disease.data ? (
            <View style={styles.infoSections}>
              <InfoSection
                title="What it is"
                content={disease.data.description}
              />
              <InfoSection
                title="Immediate Treatment"
                content={disease.data.treatmentMd}
              />
              <InfoSection
                title="Materials Needed"
                content={disease.data.materialsMd}
              />
              <InfoSection
                title="Prevention"
                content={disease.data.preventionMd}
              />
            </View>
          ) : null}

          <Pressable style={styles.primaryButton} onPress={reset}>
            <Text style={styles.primaryButtonText}>Scan Another</Text>
          </Pressable>
          <Pressable
            style={styles.secondaryButton}
            onPress={() => router.back()}
          >
            <Text style={styles.secondaryButtonText}>Done</Text>
          </Pressable>
        </ScrollView>
      )}
    </SafeAreaView>
  );
}

function InfoSection({ title, content }: { title: string; content: string }) {
  return (
    <View style={styles.infoSection}>
      <Text style={styles.infoSectionTitle}>{title}</Text>
      <Text style={styles.infoSectionContent}>{content}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1, backgroundColor: BrandColors.sandBackground },
  centerContainer: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    padding: 24,
    gap: 12,
  },
  title: {
    fontSize: 22,
    fontWeight: "700",
    color: BrandColors.charcoalText,
    textAlign: "center",
  },
  subtitle: {
    fontSize: 15,
    color: BrandColors.charcoalText,
    opacity: 0.6,
    textAlign: "center",
  },
  primaryButton: {
    backgroundColor: BrandColors.sagePrimary,
    borderRadius: 12,
    paddingVertical: 14,
    paddingHorizontal: 32,
    alignItems: "center",
    alignSelf: "stretch",
    marginTop: 8,
  },
  primaryButtonText: { color: "#FFFFFF", fontSize: 16, fontWeight: "600" },
  secondaryButton: {
    paddingVertical: 12,
    alignItems: "center",
    alignSelf: "stretch",
  },
  secondaryButtonText: {
    color: BrandColors.sagePrimary,
    fontSize: 15,
    fontWeight: "600",
  },
  cancelButton: {
    paddingVertical: 8,
    alignItems: "center",
    alignSelf: "stretch",
  },
  cancelButtonText: {
    color: BrandColors.charcoalText,
    opacity: 0.5,
    fontSize: 14,
  },
  previewImage: {
    width: "100%",
    aspectRatio: 1,
    borderRadius: 16,
    marginBottom: 8,
  },
  resultContainer: { padding: 20, gap: 16 },
  resultImage: { width: "100%", aspectRatio: 1, borderRadius: 16 },
  resultHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },
  resultDisease: {
    fontSize: 22,
    fontWeight: "700",
    color: BrandColors.charcoalText,
    flex: 1,
  },
  resultConfidence: {
    fontSize: 14,
    color: BrandColors.charcoalText,
    opacity: 0.6,
    marginTop: -12,
  },
  infoSections: { gap: 12 },
  infoSection: { backgroundColor: "#FFFFFF", borderRadius: 14, padding: 16 },
  infoSectionTitle: {
    fontSize: 15,
    fontWeight: "600",
    color: BrandColors.charcoalText,
    marginBottom: 6,
  },
  infoSectionContent: {
    fontSize: 14,
    color: BrandColors.charcoalText,
    opacity: 0.75,
    lineHeight: 20,
  },
});
