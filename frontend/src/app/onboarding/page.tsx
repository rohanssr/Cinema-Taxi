"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Sparkles, Check, ArrowRight, Loader2, Compass } from "lucide-react";
import { api } from "@/lib/api";
import { MediaItem } from "@/lib/types";
import { CinemaTaxiLogo } from "@/components/CinemaTaxiLogo";

export default function OnboardingPage() {
  const router = useRouter();
  const [catalog, setCatalog] = useState<MediaItem[]>([]);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    loadCatalog();
  }, []);

  const loadCatalog = async () => {
    try {
      setLoading(true);
      const res = await api.listMedia("all");
      setCatalog(res.items);
    } catch (err: any) {
      setError("Failed to load catalog: " + err.message);
    } finally {
      setLoading(false);
    }
  };

  const toggleSelect = (id: string) => {
    if (selectedIds.includes(id)) {
      setSelectedIds(selectedIds.filter((x) => x !== id));
    } else {
      if (selectedIds.length < 5) {
        setSelectedIds([...selectedIds, id]);
      }
    }
  };

  const handleComplete = async () => {
    if (selectedIds.length !== 5) return;
    try {
      setSubmitting(true);
      setError("");
      await api.completeOnboarding(selectedIds);
      router.push("/");
    } catch (err: any) {
      setError(err.message || "Failed to complete onboarding. Please ensure you are logged in.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 animate-fade-in">
      
      {/* Header Banner */}
      <div className="text-center space-y-3 max-w-2xl mx-auto">
        <CinemaTaxiLogo size={52} className="mx-auto mb-1 shadow-lg taxi-glow" />
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-taxi/15 text-slate-900 dark:text-taxi border border-taxi/30">
          <Compass className="w-3.5 h-3.5" />
          <span>Cold-Start Vector Calibration</span>
        </div>

        <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 dark:text-white tracking-tight">
          Pick your 5 landmark favorites.
        </h1>

        <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400">
          Select exactly 5 titles from Movies, TV Series, and Anime to calculate the initial centroid of your 384-dimensional taste vector.
        </p>

        {/* Counter Meter */}
        <div className="pt-2 flex items-center justify-center gap-2">
          <span className="text-sm font-bold text-slate-900 dark:text-white">
            Selections: {selectedIds.length} / 5
          </span>
          <div className="w-32 h-2.5 rounded-full bg-slate-200 dark:bg-midnight-elevated overflow-hidden">
            <div
              className="h-full bg-taxi rounded-full transition-all duration-300"
              style={{ width: `${(selectedIds.length / 5) * 100}%` }}
            />
          </div>
        </div>
      </div>

      {error && (
        <div className="max-w-md mx-auto p-3 rounded-xl bg-cinema/10 border border-cinema/30 text-cinema text-xs text-center">
          {error}
        </div>
      )}

      {/* Grid */}
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center text-slate-400 gap-2">
          <Loader2 className="w-8 h-8 animate-spin text-taxi" />
          <span className="text-xs">Loading onboarding titles...</span>
        </div>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {catalog.map((item) => {
            const isSelected = selectedIds.includes(item.id);
            const posterUrl = item.poster_path
              ? (item.poster_path.startsWith("http")
                  ? item.poster_path
                  : `https://image.tmdb.org/t/p/w500${item.poster_path}`)
              : null;

            return (
              <div
                key={item.id}
                onClick={() => toggleSelect(item.id)}
                className={`group relative rounded-2xl overflow-hidden cursor-pointer border-2 transition-all duration-200 select-none ${
                  isSelected
                    ? "border-taxi shadow-lg taxi-glow scale-[1.02]"
                    : "border-matinee-border dark:border-midnight-border hover:border-slate-400 dark:hover:border-slate-600"
                }`}
              >
                {/* Poster */}
                <div className="aspect-[2/3] w-full bg-slate-800 relative">
                  {posterUrl && (
                    <img
                      src={posterUrl}
                      alt={item.title}
                      className="w-full h-full object-cover"
                    />
                  )}

                  {/* Selection Overlay */}
                  <div
                    className={`absolute inset-0 bg-black/50 backdrop-blur-[2px] flex items-center justify-center transition-opacity ${
                      isSelected ? "opacity-100" : "opacity-0 group-hover:opacity-30"
                    }`}
                  >
                    <div className="w-10 h-10 rounded-full bg-taxi text-slate-950 flex items-center justify-center shadow-lg font-black">
                      <Check className="w-6 h-6 stroke-[3]" />
                    </div>
                  </div>

                  {/* Media Type Tag */}
                  <span className="absolute top-2 left-2 px-2 py-0.5 rounded text-[10px] font-extrabold uppercase bg-slate-950/80 text-white backdrop-blur-sm">
                    {item.media_type}
                  </span>
                </div>

                {/* Info */}
                <div className="p-2.5 bg-white dark:bg-midnight-card">
                  <h4 className="font-bold text-xs text-slate-900 dark:text-white truncate">
                    {item.title}
                  </h4>
                  <p className="text-[10px] text-slate-500 dark:text-slate-400 truncate mt-0.5">
                    {item.genres?.join(", ")}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Floating Bottom Bar */}
      <div className="sticky bottom-6 z-40 max-w-md mx-auto">
        <div className="p-3 bg-white/95 dark:bg-midnight-card/95 backdrop-blur-md rounded-2xl border border-matinee-border dark:border-midnight-border shadow-2xl flex items-center justify-between gap-4">
          <div className="text-xs">
            <span className="font-bold text-slate-900 dark:text-white">
              {selectedIds.length === 5 ? "Ready to compute!" : `${5 - selectedIds.length} more needed`}
            </span>
            <p className="text-[10px] text-slate-500 dark:text-slate-400">
              {selectedIds.length === 5 ? "Meter calibrated" : "Pick 5 favorite titles"}
            </p>
          </div>

          <button
            onClick={handleComplete}
            disabled={selectedIds.length !== 5 || submitting}
            className="flex items-center gap-2 px-5 py-2.5 bg-taxi hover:bg-taxi-hover text-slate-950 font-bold text-xs rounded-xl shadow-md transition-all active:scale-95 disabled:opacity-40 disabled:pointer-events-none"
          >
            {submitting ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Calibrating...
              </>
            ) : (
              <>
                <span>Calibrate Taste</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
