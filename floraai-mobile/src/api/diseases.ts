import { apiClient } from "./client";

export interface Disease {
  code: string;
  displayName: string;
  description: string;
  treatmentMd: string;
  materialsMd: string;
  preventionMd: string;
}

export async function fetchDisease(code: string): Promise<Disease> {
  const { data } = await apiClient.get<Disease>(
    `/api/v1/diseases/${encodeURIComponent(code)}`,
  );
  return data;
}
