import type {
  ChatRequest,
  ChatResponse,
  HealthResponse,
  IngestResponse,
} from "@/lib/types";

const API_URL = (
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000"
).replace(/\/$/, "");

async function parseResponse<T>(response: Response): Promise<T> {
  const body = await response.json().catch(() => null);

  if (!response.ok) {
    const detail =
      body && typeof body === "object" && "detail" in body
        ? String(body.detail)
        : `Request failed (${response.status})`;
    throw new Error(detail);
  }

  if (!body) {
    throw new Error("The backend returned an empty response.");
  }

  return body as T;
}

export async function checkHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_URL}/health`, {
    cache: "no-store",
  });
  return parseResponse<HealthResponse>(response);
}

export async function ingestDocument(
  tenantId: string,
  mode: ChatRequest["mode"],
  file: File,
): Promise<IngestResponse> {
  const formData = new FormData();
  formData.set("tenant_id", tenantId);
  formData.set("mode", mode);
  formData.set("file", file);

  const response = await fetch(`${API_URL}/api/ingest`, {
    method: "POST",
    body: formData,
  });

  return parseResponse<IngestResponse>(response);
}

export async function sendChat(
  payload: ChatRequest,
): Promise<ChatResponse> {
  const response = await fetch(`${API_URL}/api/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  return parseResponse<ChatResponse>(response);
}
