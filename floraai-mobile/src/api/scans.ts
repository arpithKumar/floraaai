import { apiClient } from "./client";

export type Severity = "HEALTHY" | "MILD" | "SEVERE";

export interface Scan {
  id: string;
  plantId: string | null;
  disease: string;
  diseaseDisplayName: string;
  confidence: number;
  severity: Severity;
  createdAt: string;
}

export interface PageResponse<T> {
  content: T[];
  totalElements: number;
  totalPages: number;
  number: number;
  size: number;
}

export async function fetchScans(
  page = 0,
  size = 20,
): Promise<PageResponse<Scan>> {
  const { data } = await apiClient.get<PageResponse<Scan>>("/api/v1/scans", {
    params: { page, size },
  });
  return data;
}

export async function fetchPlantHistory(
  plantId: string,
  page = 0,
  size = 20,
): Promise<PageResponse<Scan>> {
  const { data } = await apiClient.get<PageResponse<Scan>>(
    `/api/v1/plants/${plantId}/history`,
    {
      params: { page, size },
    },
  );
  return data;
}

export interface CreateScanRequest {
  imageUri: string;
  fileName: string;
  mimeType: string;
  plantId?: string;
}

export async function createScan(request: CreateScanRequest): Promise<Scan> {
  const formData = new FormData();
  // React Native's FormData accepts this {uri, name, type} object shape for
  // local files — a real, RN-specific extension to the DOM FormData API.
  formData.append("file", {
    uri: request.imageUri,
    name: request.fileName,
    type: request.mimeType,
  } as any);
  if (request.plantId) {
    formData.append("plantId", request.plantId);
  }

  // Deliberately NOT setting Content-Type manually — multipart/form-data
  // requires a boundary parameter that axios generates automatically when
  // it detects a FormData body. Setting the header explicitly without that
  // boundary silently breaks the upload server-side.
  const { data } = await apiClient.post<Scan>("/api/v1/scans", formData);
  return data;
}