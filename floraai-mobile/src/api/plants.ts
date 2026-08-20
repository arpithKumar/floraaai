import { apiClient } from "./client";

export interface Plant {
  id: string;
  nickname: string;
  species: string | null;
  createdAt: string;
}

export interface CreatePlantRequest {
  nickname: string;
  species?: string;
}

export async function fetchPlants(): Promise<Plant[]> {
  const { data } = await apiClient.get<Plant[]>("/api/v1/plants");
  return data;
}

export async function createPlant(request: CreatePlantRequest): Promise<Plant> {
  const { data } = await apiClient.post<Plant>("/api/v1/plants", request);
  return data;
}
