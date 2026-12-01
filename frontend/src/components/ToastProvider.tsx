"use client";

import React, { createContext, useContext, useState, useEffect, useCallback } from "react";
import { CheckCircle2, AlertCircle, Info, X } from "lucide-react";

export type ToastType = "success" | "error" | "info";

export interface ToastMessage {
  id: string;
  type: ToastType;
  message: string;
  duration?: number;
}

interface ToastContextType {
  showToast: (message: string, type?: ToastType, duration?: number) => void;
  success: (message: string, duration?: number) => void;
  error: (message: string, duration?: number) => void;
  info: (message: string, duration?: number) => void;
}

const ToastContext = createContext<ToastContextType | undefined>(undefined);

// Standalone global trigger for non-React contexts (e.g. api.ts)
export const toast = {
  show: (message: string, type: ToastType = "info", duration = 4000) => {
    if (typeof window !== "undefined") {
      window.dispatchEvent(
        new CustomEvent("cinema_taxi_toast", {
          detail: { message, type, duration }
        })
      );
    }
  },
  success: (message: string, duration = 4000) => {
    toast.show(message, "success", duration);
  },
  error: (message: string, duration = 4000) => {
    toast.show(message, "error", duration);
  },
  info: (message: string, duration = 4000) => {
    toast.show(message, "info", duration);
  }
};

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  const removeToast = useCallback((id: string) => {
    setToasts((prev) => prev.filter((t) => t.id !== id));
  }, []);

  const addToast = useCallback(
    (message: string, type: ToastType = "info", duration = 4000) => {
      const id = Math.random().toString(36).substring(2, 9);
      setToasts((prev) => [...prev, { id, type, message, duration }]);

      if (duration > 0) {
        setTimeout(() => {
          removeToast(id);
        }, duration);
      }
    },
    [removeToast]
  );

  useEffect(() => {
    const handleCustomToast = (event: Event) => {
      const customEvent = event as CustomEvent<{
        message: string;
        type?: ToastType;
        duration?: number;
      }>;
      if (customEvent.detail?.message) {
        addToast(
          customEvent.detail.message,
          customEvent.detail.type || "info",
          customEvent.detail.duration ?? 4000
        );
      }
    };

    window.addEventListener("cinema_taxi_toast", handleCustomToast);
    return () => {
      window.removeEventListener("cinema_taxi_toast", handleCustomToast);
    };
  }, [addToast]);

  const contextValue: ToastContextType = {
    showToast: addToast,
    success: (msg, dur) => addToast(msg, "success", dur),
    error: (msg, dur) => addToast(msg, "error", dur),
    info: (msg, dur) => addToast(msg, "info", dur),
  };

  return (
    <ToastContext.Provider value={contextValue}>
      {children}
      {/* Toast Notification Container */}
      <div className="fixed bottom-5 right-5 z-[110] flex flex-col gap-2.5 max-w-sm w-full pointer-events-none px-4 sm:px-0">
        {toasts.map((t) => {
          const isSuccess = t.type === "success";
          const isError = t.type === "error";

          return (
            <div
              key={t.id}
              className={`pointer-events-auto flex items-start gap-3 p-3.5 rounded-2xl shadow-2xl border backdrop-blur-md transition-all duration-300 animate-slide-up ${
                isSuccess
                  ? "bg-white/95 dark:bg-midnight-card/95 border-emerald-500/40 text-slate-900 dark:text-white"
                  : isError
                  ? "bg-white/95 dark:bg-midnight-card/95 border-cinema/40 text-slate-900 dark:text-white"
                  : "bg-white/95 dark:bg-midnight-card/95 border-taxi/40 text-slate-900 dark:text-white"
              }`}
            >
              <div className="mt-0.5 shrink-0">
                {isSuccess && <CheckCircle2 className="w-4 h-4 text-emerald-500" />}
                {isError && <AlertCircle className="w-4 h-4 text-cinema" />}
                {!isSuccess && !isError && <Info className="w-4 h-4 text-taxi" />}
              </div>

              <div className="flex-1 text-xs font-semibold leading-relaxed">
                {t.message}
              </div>

              <button
                onClick={() => removeToast(t.id)}
                className="text-slate-400 hover:text-slate-600 dark:hover:text-white transition-colors shrink-0"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </div>
          );
        })}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const ctx = useContext(ToastContext);
  if (!ctx) {
    return toast;
  }
  return ctx;
}
