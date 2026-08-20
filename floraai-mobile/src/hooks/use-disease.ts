import { useQuery } from "@tanstack/react-query";

import { fetchDisease } from "@/api/diseases";

export function useDisease(code: string | undefined) {
  return useQuery({
    queryKey: ["diseases", code],
    queryFn: () => fetchDisease(code!),
    enabled: !!code,
  });
}
