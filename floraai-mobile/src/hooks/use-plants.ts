import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { createPlant, CreatePlantRequest, fetchPlants } from "@/api/plants";

export function usePlants() {
  return useQuery({ queryKey: ["plants"], queryFn: fetchPlants });
}

export function useCreatePlant() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (request: CreatePlantRequest) => createPlant(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["plants"] });
    },
  });
}
