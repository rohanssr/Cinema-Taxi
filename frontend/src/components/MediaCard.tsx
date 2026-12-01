"use client";

import Link from "next/link";
import { useState } from "react";
import { Star, Bookmark, Check, Sparkles, Film, Play } from "lucide-react";
import { MediaItem } from "@/lib/types";
import { api } from "@/lib/api";
import { toast } from "./ToastProvider";

interface MediaCardProps {
  item: MediaItem;
  onWatchlistToggle?: (itemId: string, added: boolean) => void;
  isWatchlisted?: boolean;
}

export function MediaCard({ item, onWatchlistToggle, isWatchlisted = false }: MediaCardProps) {
  const [inWatchlist, setInWatchlist] = useState(isWatchlisted);
  const [loading, setLoading] = useState(false);
  const [imgError, setImgError] = useState(false);

  const handleWatchlistClick = async (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    try {
      setLoading(true);
      if (inWatchlist) {
        await api.removeFromWatchlist(item.id);
        setInWatchlist(false);
        onWatchlistToggle?.(item.id, false);
        toast.info(`Removed "${item.title}" from watchlist`);
      } else {
        await api.addToWatchlist(item.id, "want_to_watch");
        setInWatchlist(true);
        onWatchlistToggle?.(item.id, true);
        toast.success(`Saved "${item.title}" to your watchlist!`);
      }
    } catch (err: any) {
      toast.info(err.message || "Sign in or click 1-Click Demo Ride to save to your watchlist");
    } finally {
      setLoading(false);
    }
  };

  const posterUrl = item.poster_path
    ? (item.poster_path.startsWith("http")
        ? item.poster_path
        : `https://image.tmdb.org/t/p/w500${item.poster_path}`)
    : null;

  const year = item.release_date ? item.release_date.slice(0, 4) : "";
  const categoryLabel = item.media_type ? item.media_type.toUpperCase() : "FILM";
  const rating = item.vote_average ? item.vote_average.toFixed(1) : null;

  return (
    <Link
      href={`/media/${item.media_type}/${item.id}`}
      className="group relative flex flex-col focus:outline-none transition-transform duration-300 hover:-translate-y-1.5"
    >
      {/* Poster Image Container with Ambient Elevation on Hover */}
      <div className="relative aspect-[2/3] w-full overflow-hidden rounded-md bg-slate-900 border border-slate-200/80 dark:border-white/10 shadow-sm transition-all duration-300 group-hover:shadow-2xl group-hover:shadow-black/70 group-hover:border-white/25">
        {posterUrl && !imgError ? (
          <img
            src={posterUrl}
            alt={item.title}
            className="w-full h-full object-cover transition-transform duration-500 ease-out group-hover:scale-105"
            loading="lazy"
            onError={() => setImgError(true)}
          />
        ) : (
          <div className="w-full h-full flex flex-col items-center justify-between p-4 text-center bg-gradient-to-br from-slate-900 via-slate-950 to-black text-slate-300 border border-white/5">
            <div className="w-full flex justify-between items-center text-[10px] text-slate-500 font-bold uppercase">
              <span>{categoryLabel}</span>
              {year && <span>{year}</span>}
            </div>
            <div className="flex flex-col items-center my-auto px-1">
              <Film className="w-7 h-7 text-taxi/80 mb-2" />
              <span className="text-xs font-bold text-white line-clamp-3 leading-snug">{item.title}</span>
            </div>
            <div className="w-full text-[10px] text-taxi font-medium truncate">
              {item.genres?.slice(0, 2).join(" · ") || "Cinema"}
            </div>
          </div>
        )}

        {/* Clean At-Rest Pill (Top-Right): Match % or Rating */}
        <div className="absolute top-2 right-2 z-10">
          {item.match_percentage && item.match_percentage > 0 ? (
            <div className="flex items-center gap-1 px-1.5 py-0.5 rounded bg-black/80 backdrop-blur-md border border-taxi/30 text-taxi text-[10px] font-semibold shadow-sm">
              <Sparkles className="w-2.5 h-2.5 text-taxi" />
              <span>{item.match_percentage}%</span>
            </div>
          ) : rating ? (
            <div className="flex items-center gap-0.5 px-1.5 py-0.5 rounded bg-black/80 backdrop-blur-md border border-white/15 text-amber-400 text-[10px] font-medium shadow-sm">
              <Star className="w-2.5 h-2.5 fill-amber-400 text-amber-400" />
              <span>{rating}</span>
            </div>
          ) : null}
        </div>

        {/* Rich Frosted-Glass Bottom Tray (Revealed on Hover) */}
        <div className="absolute inset-x-0 bottom-0 p-2.5 bg-gradient-to-t from-black/95 via-black/85 to-transparent backdrop-blur-md opacity-0 group-hover:opacity-100 transition-opacity duration-200 flex flex-col justify-end gap-2 z-20">
          
          {/* Top 2 Genre Tags */}
          {item.genres && item.genres.length > 0 && (
            <div className="flex flex-wrap items-center gap-1">
              {item.genres.slice(0, 2).map((g, i) => (
                <span
                  key={i}
                  className="px-1.5 py-0.5 rounded text-[9px] font-medium tracking-wide uppercase bg-white/15 text-white/90 border border-white/10 backdrop-blur-sm"
                >
                  {g}
                </span>
              ))}
            </div>
          )}

          {/* Action Buttons: View/Trailer + Watchlist Toggle */}
          <div className="flex items-center gap-1.5">
            <div
              className="flex-1 flex items-center justify-center gap-1 px-2 py-1.5 rounded bg-white/20 hover:bg-white/30 text-white text-[11px] font-semibold backdrop-blur-sm transition-colors cursor-pointer"
            >
              <Play className="w-3 h-3 fill-current text-taxi shrink-0" />
              <span className="truncate">{item.trailer_youtube_key ? "Trailer" : "View"}</span>
            </div>

            <button
              onClick={handleWatchlistClick}
              disabled={loading}
              className={`p-1.5 rounded transition-all active:scale-90 shrink-0 ${
                inWatchlist
                  ? "bg-cinema text-white shadow"
                  : "bg-white/20 hover:bg-taxi hover:text-slate-950 text-white"
              }`}
              title={inWatchlist ? "In Watchlist" : "Add to Watchlist"}
            >
              {inWatchlist ? (
                <Check className="w-3.5 h-3.5" />
              ) : (
                <Bookmark className="w-3.5 h-3.5" />
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Two Clean Text Lines Below Poster */}
      <div className="mt-2.5 flex flex-col gap-0.5 px-0.5">
        <h4 className="font-medium text-sm text-slate-900 dark:text-slate-100 truncate group-hover:text-taxi transition-colors">
          {item.title}
        </h4>
        <div className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-1.5 font-normal">
          {year && <span>{year}</span>}
          {year && <span>•</span>}
          <span>{categoryLabel}</span>
          {rating && (
            <>
              <span>•</span>
              <span className="flex items-center gap-0.5 text-amber-500 font-medium">
                <Star className="w-3 h-3 fill-amber-500 text-amber-500" />
                {rating}
              </span>
            </>
          )}
        </div>
      </div>
    </Link>
  );
}
