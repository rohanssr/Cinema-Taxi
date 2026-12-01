"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Bookmark,
  Clock,
  Sparkles,
  Trash2,
  CheckCircle2,
  Play,
  Film,
  Calendar,
  Loader2,
  ArrowRight,
  SlidersHorizontal,
  Compass
} from "lucide-react";
import { api } from "@/lib/api";
import { WatchlistItem, PlanMyRideResponse } from "@/lib/types";
import { toast } from "@/components/ToastProvider";

export default function WatchlistPage() {
  const [watchlist, setWatchlist] = useState<WatchlistItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState<string>("all");

  // "Plan My Ride" optimizer drawer state
  const [showOptimizer, setShowOptimizer] = useState(false);
  const [timeBudget, setTimeBudget] = useState<number>(120);
  const [moodQuery, setMoodQuery] = useState("gripping mind-bending sci-fi");
  const [optimizing, setOptimizing] = useState(false);
  const [planResult, setPlanResult] = useState<PlanMyRideResponse | null>(null);

  useEffect(() => {
    loadWatchlist();
  }, []);

  const loadWatchlist = async () => {
    try {
      setLoading(true);
      const data = await api.getWatchlist();
      setWatchlist(data);
    } catch (err: any) {
      console.error("Watchlist load error:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleRemove = async (mediaId: string) => {
    try {
      await api.removeFromWatchlist(mediaId);
      setWatchlist(watchlist.filter((w) => w.media_id !== mediaId));
      toast.info("Removed title from your watchlist.");
    } catch (err: any) {
      toast.error("Failed to remove: " + err.message);
    }
  };

  const handleOptimize = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setOptimizing(true);
      const res = await api.optimizeWatchlist({
        time_budget_minutes: timeBudget,
        mood_query: moodQuery,
        category: "all"
      });
      setPlanResult(res);
      toast.success("Watch itinerary generated!");
    } catch (err: any) {
      toast.error("Optimization error: " + err.message);
    } finally {
      setOptimizing(false);
    }
  };

  const filteredItems = statusFilter === "all"
    ? watchlist
    : watchlist.filter((w) => w.status === statusFilter);

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8 animate-fade-in">
      
      {/* Top Header & Plan My Ride Button */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-200/80 dark:border-white/10">
        <div>
          <div className="flex items-center gap-2">
            <Bookmark className="w-5 h-5 text-taxi" />
            <h1 className="font-serif text-2xl sm:text-3xl font-bold text-slate-900 dark:text-white tracking-tight">
              Passenger Watchlist
            </h1>
          </div>
          <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 mt-1">
            Curate and schedule your entertainment queue across movies, series, and anime.
          </p>
        </div>

        {/* "Plan My Ride" Trigger */}
        <button
          onClick={() => setShowOptimizer(!showOptimizer)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-taxi hover:bg-taxi-hover text-slate-950 font-semibold text-xs transition-all active:scale-95 shrink-0"
        >
          <SlidersHorizontal className="w-3.5 h-3.5" />
          <span>{showOptimizer ? "Hide Optimizer" : "Plan My Ride (Time Knapsack)"}</span>
        </button>
      </div>

      {/* "Plan My Ride" Drawer / Section */}
      {showOptimizer && (
        <section className="p-6 rounded-2xl bg-white dark:bg-midnight-card border-2 border-taxi/40 shadow-xl space-y-6 animate-fade-in">
          <div className="flex items-center gap-2">
            <Compass className="w-5 h-5 text-taxi" />
            <div>
              <h3 className="font-bold text-base text-slate-900 dark:text-white">
                AI Watchlist Schedule Optimizer
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Input your available time and current mood; we filter runtimes and rank matches via cosine similarity.
              </p>
            </div>
          </div>

          <form onSubmit={handleOptimize} className="grid grid-cols-1 md:grid-cols-3 gap-4">
            
            {/* Time Budget Slider */}
            <div className="space-y-2 p-3.5 rounded-xl bg-slate-50 dark:bg-midnight-elevated border border-matinee-border dark:border-midnight-border">
              <div className="flex items-center justify-between text-xs font-semibold">
                <span className="text-slate-700 dark:text-slate-300">Time Budget:</span>
                <span className="font-bold text-taxi text-sm">{timeBudget} mins</span>
              </div>
              <input
                type="range"
                min={30}
                max={360}
                step={15}
                value={timeBudget}
                onChange={(e) => setTimeBudget(Number(e.target.value))}
                className="w-full accent-taxi cursor-pointer"
              />
              <div className="flex justify-between text-[10px] text-slate-400 font-medium">
                <span>30m (Quick Bite)</span>
                <span>2h (Feature Film)</span>
                <span>6h (Binge)</span>
              </div>
            </div>

            {/* Target Vibe / Mood */}
            <div className="space-y-2 p-3.5 rounded-xl bg-slate-50 dark:bg-midnight-elevated border border-matinee-border dark:border-midnight-border md:col-span-2 flex flex-col justify-between">
              <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                Target Vibe or Plot Theme:
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={moodQuery}
                  onChange={(e) => setMoodQuery(e.target.value)}
                  placeholder="e.g. intense psychological mystery with plot twists..."
                  className="flex-1 px-3 py-1.5 text-xs rounded-lg border border-matinee-border dark:border-midnight-border bg-white dark:bg-midnight-card text-slate-900 dark:text-white focus:outline-none focus:border-taxi"
                />
                <button
                  type="submit"
                  disabled={optimizing}
                  className="px-4 py-1.5 bg-taxi hover:bg-taxi-hover text-slate-950 font-bold text-xs rounded-lg transition-all active:scale-95 disabled:opacity-50 shrink-0 flex items-center gap-1.5"
                >
                  {optimizing ? (
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  ) : (
                    <Sparkles className="w-3.5 h-3.5" />
                  )}
                  <span>Calculate Schedule</span>
                </button>
              </div>
            </div>
          </form>

          {/* Optimized Schedule Output */}
          {planResult && (
            <div className="pt-4 border-t border-matinee-border dark:border-midnight-border space-y-3">
              <div className="flex items-center justify-between text-xs">
                <span className="font-bold text-slate-900 dark:text-white">
                  {planResult.schedule_description}
                </span>
                <span className="font-bold text-taxi">
                  {planResult.time_used_minutes} / {planResult.time_budget_minutes} mins allocated
                </span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                {planResult.suggested_schedule?.map((item, i) => (
                  <div
                    key={i}
                    className="p-3 rounded-xl bg-slate-50 dark:bg-midnight-elevated border border-taxi/30 flex items-center gap-3"
                  >
                    <div className="w-10 h-14 bg-slate-800 rounded-md overflow-hidden shrink-0">
                      {item.media.poster_path && (
                        <img
                          src={`https://image.tmdb.org/t/p/w200${item.media.poster_path}`}
                          alt={item.media.title}
                          className="w-full h-full object-cover"
                        />
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-1.5">
                        <span className="px-1.5 py-0.2 rounded text-[9px] font-extrabold uppercase bg-taxi text-slate-950">
                          {item.media.media_type}
                        </span>
                        <span className="text-[10px] font-bold text-emerald-500">
                          {item.match_percentage}% Match
                        </span>
                      </div>
                      <h4 className="font-bold text-xs text-slate-900 dark:text-white truncate mt-0.5">
                        {item.media.title}
                      </h4>
                      <p className="text-[10px] text-slate-400">
                        {item.unit_minutes}m per watch unit ({item.episodes_fit} episode(s) fit)
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      {/* Filter Tabs */}
      <div className="flex items-center gap-2 pb-2">
        {[
          { key: "all", label: "All Items" },
          { key: "want_to_watch", label: "Want to Watch" },
          { key: "watching", label: "Currently Watching" },
          { key: "watched", label: "Watched & Rated" }
        ].map((tab) => (
          <button
            key={tab.key}
            onClick={() => setStatusFilter(tab.key)}
            className={`px-3 py-1.5 text-xs font-semibold rounded-lg border transition-all ${
              statusFilter === tab.key
                ? "bg-taxi text-slate-950 border-taxi font-bold"
                : "border-matinee-border dark:border-midnight-border text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Watchlist Grid */}
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center text-slate-400 gap-2">
          <Loader2 className="w-8 h-8 animate-spin text-taxi" />
          <span className="text-xs">Loading your watchlist queue...</span>
        </div>
      ) : filteredItems.length > 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          {filteredItems.map((entry) => {
            const media = entry.media;
            if (!media) return null;

            return (
              <div
                key={entry.id}
                className="group p-3.5 rounded-2xl bg-white dark:bg-midnight-card border border-matinee-border dark:border-midnight-border hover:border-taxi/50 transition-all shadow-sm flex flex-col justify-between gap-3"
              >
                <div className="flex gap-3">
                  <Link
                    href={`/media/${media.media_type}/${media.id}`}
                    className="w-16 h-24 rounded-xl overflow-hidden bg-slate-800 shrink-0 block relative"
                  >
                    {media.poster_path ? (
                      <img
                        src={`https://image.tmdb.org/t/p/w200${media.poster_path}`}
                        alt={media.title}
                        className="w-full h-full object-cover group-hover:scale-105 transition-transform"
                        onError={(e) => {
                          e.currentTarget.style.display = "none";
                          const fallback = e.currentTarget.nextElementSibling as HTMLElement;
                          if (fallback) fallback.style.display = "flex";
                        }}
                      />
                    ) : null}
                    <div
                      style={{ display: media.poster_path ? "none" : "flex" }}
                      className="w-full h-full flex flex-col items-center justify-center p-1 bg-slate-900 text-slate-400 text-center"
                    >
                      <Film className="w-5 h-5 text-taxi mb-1" />
                      <span className="text-[9px] line-clamp-2">{media.title}</span>
                    </div>
                  </Link>

                  <div className="flex-1 min-w-0">
                    <span className="px-1.5 py-0.5 rounded text-[10px] font-extrabold uppercase bg-slate-100 dark:bg-midnight-elevated text-slate-600 dark:text-slate-300">
                      {media.media_type}
                    </span>
                    <Link
                      href={`/media/${media.media_type}/${media.id}`}
                      className="block font-bold text-sm text-slate-900 dark:text-white truncate mt-1 hover:text-taxi transition-colors"
                    >
                      {media.title}
                    </Link>
                    <p className="text-[11px] text-slate-400 truncate mt-0.5">
                      {media.genres?.join(", ")}
                    </p>
                    <div className="text-[11px] font-semibold text-amber-500 mt-1">
                      ★ {media.vote_average ? media.vote_average.toFixed(1) : "N/A"}
                    </div>
                  </div>
                </div>

                {/* Progress & Remove */}
                <div className="flex items-center justify-between pt-2 border-t border-matinee-border dark:border-midnight-border text-xs">
                  <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400 capitalize">
                    Status: <strong className="text-slate-900 dark:text-white">{entry.status.replace(/_/g, " ")}</strong>
                  </span>

                  <button
                    onClick={() => handleRemove(media.id)}
                    className="p-1 text-slate-400 hover:text-cinema transition-colors"
                    title="Remove from watchlist"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        <div className="p-16 text-center space-y-3 bg-white dark:bg-midnight-card rounded-2xl border border-matinee-border dark:border-midnight-border">
          <Bookmark className="w-10 h-10 text-slate-300 dark:text-slate-600 mx-auto" />
          <h3 className="font-bold text-base text-slate-900 dark:text-white">
            Your watchlist is empty
          </h3>
          <p className="text-xs text-slate-500 max-w-sm mx-auto">
            Browse the catalog or use Mood Search to add films, series, and anime to your queue.
          </p>
          <Link
            href="/"
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-taxi text-slate-950 font-bold text-xs rounded-xl shadow-sm"
          >
            <span>Explore Discovery Feed</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      )}
    </div>
  );
}
