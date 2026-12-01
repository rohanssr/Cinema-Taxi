"use client";

import { X } from "lucide-react";

interface TrailerModalProps {
  youtubeKey: string;
  title: string;
  onClose: () => void;
}

export function TrailerModal({ youtubeKey, title, onClose }: TrailerModalProps) {
  if (!youtubeKey) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-fade-in">
      <div className="relative w-full max-w-4xl bg-midnight-card rounded-2xl overflow-hidden border border-midnight-border shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-3.5 border-b border-midnight-border bg-midnight">
          <span className="font-bold text-sm text-white truncate max-w-md">
            {title} — Official Trailer
          </span>
          <button
            onClick={onClose}
            className="p-1.5 rounded-full hover:bg-midnight-elevated text-slate-400 hover:text-white transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Video Player Embed */}
        <div className="relative aspect-video w-full bg-black">
          <iframe
            src={`https://www.youtube.com/embed/${youtubeKey}?autoplay=1&rel=0`}
            title={`${title} Trailer`}
            className="w-full h-full border-0"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowFullScreen
          />
        </div>
      </div>
    </div>
  );
}
