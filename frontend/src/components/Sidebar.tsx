"use client";

import { ChangeEvent, useRef, useState } from "react";

import type { ChatMode, Language } from "@/lib/types";

interface SidebarProps {
  tenantId: string;
  mode: ChatMode;
  language: Language;
  busy: boolean;
  onTenantChange: (value: string) => void;
  onModeChange: (value: ChatMode) => void;
  onLanguageChange: (value: Language) => void;
  onUpload: (file: File) => void;
  uploadStatus: string;
}

const modes: { value: ChatMode; label: string }[] = [
  { value: "college_tutor", label: "College Tutor" },
  { value: "campus_helpdesk", label: "Campus Helpdesk" },
  { value: "business_support", label: "Business Support" },
  { value: "sales_lead", label: "Sales Lead" },
  { value: "internal_hr", label: "Internal HR" },
];

const languages: Language[] = ["English", "Hindi", "Hinglish"];

export function Sidebar({
  tenantId,
  mode,
  language,
  busy,
  onTenantChange,
  onModeChange,
  onLanguageChange,
  onUpload,
  uploadStatus,
}: SidebarProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  function handleFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (file) onUpload(file);
    event.target.value = "";
  }

  return (
    <aside className="w-full border-b border-slate-200 bg-white p-5 lg:w-80 lg:border-b-0 lg:border-r">
      <div className="mb-6 flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-sm font-bold text-white">
          AI
        </div>
        <div>
          <h1 className="font-semibold text-slate-950">AI Workspace</h1>
          <p className="text-xs text-slate-500">Multi-mode knowledge chat</p>
        </div>
      </div>

      <div className="space-y-5">
        <label className="block">
          <span className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
            Tenant ID
          </span>
          <input
            value={tenantId}
            onChange={(event) => onTenantChange(event.target.value)}
            placeholder="e.g. college-demo"
            className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-400 focus:bg-white focus:ring-4 focus:ring-indigo-100"
          />
        </label>

        <label className="block">
          <span className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
            Chat mode
          </span>
          <select
            value={mode}
            onChange={(event) => onModeChange(event.target.value as ChatMode)}
            className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-400 focus:bg-white focus:ring-4 focus:ring-indigo-100"
          >
            {modes.map((item) => (
              <option key={item.value} value={item.value}>
                {item.label}
              </option>
            ))}
          </select>
        </label>

        <fieldset>
          <legend className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
            Language
          </legend>
          <div className="grid grid-cols-3 rounded-xl bg-slate-100 p-1">
            {languages.map((item) => (
              <button
                key={item}
                type="button"
                onClick={() => onLanguageChange(item)}
                className={`rounded-lg px-2 py-2 text-xs font-medium transition ${
                  language === item
                    ? "bg-white text-indigo-700 shadow-sm"
                    : "text-slate-500 hover:text-slate-800"
                }`}
              >
                {item}
              </button>
            ))}
          </div>
        </fieldset>

        <div>
          <span className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
            Knowledge upload
          </span>
          <button
            type="button"
            disabled={busy}
            onClick={() => inputRef.current?.click()}
            onDragEnter={(event) => {
              event.preventDefault();
              setDragging(true);
            }}
            onDragOver={(event) => event.preventDefault()}
            onDragLeave={() => setDragging(false)}
            onDrop={(event) => {
              event.preventDefault();
              setDragging(false);
              const file = event.dataTransfer.files?.[0];
              if (file) onUpload(file);
            }}
            className={`flex w-full flex-col items-center rounded-2xl border border-dashed px-4 py-6 text-center transition ${
              dragging
                ? "border-indigo-400 bg-indigo-50"
                : "border-slate-300 bg-slate-50 hover:border-indigo-300 hover:bg-indigo-50/40"
            } disabled:cursor-not-allowed disabled:opacity-60`}
          >
            <svg
              viewBox="0 0 24 24"
              aria-hidden="true"
              className="h-6 w-6 text-indigo-500"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.8"
            >
              <path d="M12 16V4m0 0L7.5 8.5M12 4l4.5 4.5" />
              <path d="M5 14v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4" />
            </svg>
            <span className="mt-2 text-sm font-medium text-slate-700">
              Choose or drop a file
            </span>
            <span className="mt-1 text-xs text-slate-400">
              PDF, TXT, or MD
            </span>
          </button>
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.txt,.md"
            onChange={handleFile}
            className="hidden"
          />
          {uploadStatus ? (
            <p className="mt-2 text-xs leading-5 text-slate-500">
              {uploadStatus}
            </p>
          ) : null}
        </div>
      </div>
    </aside>
  );
}
