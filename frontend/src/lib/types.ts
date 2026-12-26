export type ChatMode =
  | "college_tutor"
  | "campus_helpdesk"
  | "business_support"
  | "sales_lead"
  | "internal_hr";

export type Language = "English" | "Hindi" | "Hinglish";
export type MessageRole = "user" | "model";

export interface ChatMessage {
  role: MessageRole;
  text: string;
}

export interface ChatRequest {
  tenant_id: string;
  mode: ChatMode;
  message: string;
  history: ChatMessage[];
  language: Language;
}

export interface ChatResponse {
  reply: string;
  mode: ChatMode;
  sources: string[];
}

export interface IngestResponse {
  tenant_id: string;
  mode: ChatMode;
  filename: string;
  chunks_added: number;
}

export interface HealthResponse {
  status: "ok";
}

export interface UiMessage {
  id: string;
  role: MessageRole;
  text: string;
  sources?: string[];
}
