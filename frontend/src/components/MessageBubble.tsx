import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import type { UiMessage } from "@/lib/types";

interface MessageBubbleProps {
  message: UiMessage;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[88%] sm:max-w-[78%] ${
          isUser
            ? "rounded-[1.35rem] rounded-br-md bg-slate-950 px-4 py-3 text-white shadow-sm"
            : "rounded-[1.35rem] rounded-bl-md border border-slate-200 bg-white px-4 py-3 text-slate-700 shadow-sm"
        }`}
      >
        {isUser ? (
          <p className="whitespace-pre-wrap text-sm leading-6">{message.text}</p>
        ) : (
          <div className="markdown text-sm leading-6">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {message.text}
            </ReactMarkdown>
          </div>
        )}

        {!isUser && message.sources && message.sources.length > 0 ? (
          <div className="mt-3 flex flex-wrap gap-1.5 border-t border-slate-100 pt-3">
            {message.sources.map((source) => (
              <span
                key={source}
                className="rounded-full bg-indigo-50 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wide text-indigo-700"
              >
                {source}
              </span>
            ))}
          </div>
        ) : null}
      </div>
    </div>
  );
}
