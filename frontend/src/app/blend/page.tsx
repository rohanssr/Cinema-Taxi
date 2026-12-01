"use client";

import { useState } from "react";
import { Users, Sparkles, ArrowRight, Loader2, Heart, Film } from "lucide-react";
import { api } from "@/lib/api";
import { MediaItem, MediaCategory } from "@/lib/types";
import { MediaCard } from "@/components/MediaCard";
import { CinemaTaxiLogo } from "@/components/CinemaTaxiLogo";
import { toast } from "@/components/ToastProvider";

export default function BlendPage() {
  const [companionQuery, setCompanionQuery] = useState("");
  const [companionEmail, setCompanionEmail] = useState("");
  const [category, setCategory] = useState<MediaCategory>("all");
  const [blending, setBlending] = useState(false);
  const [blendResult, setBlendResult] = useState<any>(null);

  const handleBlend = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setBlending(true);
      const res = await api.blendRide({
        companion_email: companionEmail.trim() || undefined,
        companion_query: companionQuery.trim() || undefined,
        category
      });
      setBlendResult(res);
    } catch (err: any) {
      toast.error("Blend failed: " + err.message + " (Make sure you are logged in or in Demo Ride)");
    } finally {
      setBlending(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-10 animate-fade-in">
      
      {/* Header */}
      <div className="text-center space-y-3 max-w-2xl mx-auto">
        <CinemaTaxiLogo size={44} className="mx-auto mb-1" />
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-taxi/15 text-slate-900 dark:text-taxi border border-taxi/30">
          <Users className="w-3.5 h-3.5" />
          <span>Shared Ride Mode</span>
        </div>

        <h1 className="font-serif text-3xl sm:text-4xl font-bold text-slate-900 dark:text-white tracking-tight">
          Watch-Together Taste Blend
        </h1>

        <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400">
          Merge your 384-dimensional vector with a companion&apos;s taste or vibe prompt.
          Our harmonic vector optimizer finds titles you will both enjoy.
        </p>
      </div>

      {/* Blend Form */}
      <div className="max-w-2xl mx-auto p-6 rounded-2xl bg-white dark:bg-midnight-card border border-matinee-border dark:border-midnight-border shadow-xl space-y-5">
        <form onSubmit={handleBlend} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Companion Vibe or Genre Prompt:
            </label>
            <input
              type="text"
              value={companionQuery}
              onChange={(e) => setCompanionQuery(e.target.value)}
              placeholder="e.g. cozy wholesome food slice of life anime, or thrilling whodunit..."
              className="w-full px-3.5 py-2.5 text-xs rounded-xl border border-matinee-border dark:border-midnight-border bg-slate-50 dark:bg-midnight-elevated text-slate-900 dark:text-white focus:outline-none focus:border-taxi"
            />
          </div>

          <div className="relative flex items-center justify-center">
            <span className="px-3 bg-white dark:bg-midnight-card text-[11px] text-slate-400 font-bold uppercase">
              OR Companion Passenger Email
            </span>
          </div>

          <div>
            <input
              type="email"
              value={companionEmail}
              onChange={(e) => setCompanionEmail(e.target.value)}
              placeholder="companion@cinemataxi.local"
              className="w-full px-3.5 py-2 text-xs rounded-xl border border-matinee-border dark:border-midnight-border bg-slate-50 dark:bg-midnight-elevated text-slate-900 dark:text-white focus:outline-none focus:border-taxi"
            />
          </div>

          {/* Category Filter */}
          <div className="flex items-center gap-2 pt-1">
            <span className="text-xs font-semibold text-slate-500">Filter format:</span>
            {(["all", "movie", "series", "anime"] as MediaCategory[]).map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCategory(cat)}
                className={`px-3 py-1 rounded-full text-xs font-semibold transition-all ${
                  category === cat
                    ? "bg-taxi text-slate-950 font-bold shadow-sm"
                    : "bg-slate-100 dark:bg-midnight-elevated text-slate-600 dark:text-slate-400"
                }`}
              >
                {cat.toUpperCase()}
              </button>
            ))}
          </div>

          <button
            type="submit"
            disabled={blending}
            className="w-full py-3 bg-taxi hover:bg-taxi-hover text-slate-950 font-extrabold text-sm rounded-xl shadow-md transition-all active:scale-95 disabled:opacity-50 flex items-center justify-center gap-2"
          >
            {blending ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Blending Vector Fares...</span>
              </>
            ) : (
              <>
                <Heart className="w-4 h-4 fill-slate-950" />
                <span>Calculate Shared Ride</span>
              </>
            )}
          </button>
        </form>
      </div>

      {/* Blend Results */}
      {blendResult && (
        <section className="space-y-6 pt-4 animate-fade-in">
          <div className="flex items-center justify-between pb-3 border-b border-matinee-border dark:border-midnight-border">
            <div>
              <h2 className="text-xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <Sparkles className="w-5 h-5 text-taxi" />
                Blended Watch Matches
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Balancing tastes between <strong>{blendResult.rider_a}</strong> &amp; <strong>{blendResult.rider_b}</strong>
              </p>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {blendResult.recommendations?.map((item: MediaItem) => (
              <MediaCard key={item.id} item={item} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
