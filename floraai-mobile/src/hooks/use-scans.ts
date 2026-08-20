import { useInfiniteQuery, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { createScan, CreateScanRequest, fetchPlantHistory, fetchScans } from "@/api/scans";

export function useScans(page = 0) {
  return useQuery({
    queryKey: ["scans", page],
    queryFn: () => fetchScans(page),
  });
}

export function useScansInfinite() {
  return useInfiniteQuery({
    queryKey: ["scans", "infinite"],
    queryFn: ({ pageParam }) => fetchScans(pageParam),
    initialPageParam: 0,
    getNextPageParam: (lastPage) =>
      lastPage.number + 1 < lastPage.totalPages
        ? lastPage.number + 1
        : undefined,
  });
}

export function usePlantHistoryInfinite(plantId: string) {
  return useInfiniteQuery({
    queryKey: ["plants", plantId, "history"],
    queryFn: ({ pageParam }) => fetchPlantHistory(plantId, pageParam),
    initialPageParam: 0,
    getNextPageParam: (lastPage) =>
      lastPage.number + 1 < lastPage.totalPages
        ? lastPage.number + 1
        : undefined,
    enabled: !!plantId,
  });
}

export function useCreateScan() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (request: CreateScanRequest) => createScan(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["scans"] });
    },
  });
}