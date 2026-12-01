"use client";

import { useTheme } from "next-themes";
import { useEffect, useState } from "react";
import { Sun, Moon } from "lucide-react";

export function ThemeToggle() {
  const { theme, setTheme, resolvedTheme } = useTheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="w-9 h-9 rounded-full bg-slate-200 dark:bg-midnight-border animate-pulse" />
    );
  }

  const isDark = resolvedTheme === "dark";

  return (
    <button
      onClick={() => setTheme(isDark ? "light" : "dark")}
      className="p-2 rounded-full border border-matinee-border dark:border-midnight-border bg-white dark:bg-midnight-card hover:bg-slate-100 dark:hover:bg-midnight-elevated text-slate-700 dark:text-slate-300 transition-colors shadow-sm"
      aria-label="Toggle theme"
      title={`Switch to ${isDark ? "Daylight Matinee" : "Midnight Theater"} mode`}
    >
      {isDark ? (
        <Sun className="w-4 h-4 text-taxi" />
      ) : (
        <Moon className="w-4 h-4 text-slate-700" />
      )}
    </button>
  );
}
