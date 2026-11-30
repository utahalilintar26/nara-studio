import { z } from "zod";

const HealthResponseSchema = z.object({
  status: z.literal("ok"),
  database: z.literal("ok"),
  request_id: z.string().uuid(),
});

export type HealthResponse = z.infer<typeof HealthResponseSchema>;

export async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch("/api/health");
  const body: unknown = await response.json();

  if (!response.ok) {
    throw new Error("Backend atau database belum siap.");
  }

  return HealthResponseSchema.parse(body);
}
