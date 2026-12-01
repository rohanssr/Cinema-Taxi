"use client";

import { useState } from "react";
import { EpisodeCurvePoint } from "@/lib/types";
import { TrendingUp, Star, MessageSquare } from "lucide-react";

interface EpisodeCurveChartProps {
  data: EpisodeCurvePoint[];
}

export function EpisodeCurveChart({ data }: EpisodeCurveChartProps) {
  const [hoveredIndex, setHoveredIndex] = useState<number | null>(null);

  if (!data || data.length === 0) {
    return (
      <div className="p-8 text-center text-xs text-slate-500 bg-slate-50 dark:bg-midnight-card rounded-xl border border-matinee-border dark:border-midnight-border">
        No episodic curve data available for this title.
      </div>
    );
  }

  // Dimensions
  const height = 180;
  const paddingX = 40;
  const paddingY = 25;
  const chartWidth = Math.max(500, data.length * 45);

  // Normalization ranges
  const minRating = 7.0;
  const maxRating = 10.0;
  const minSentiment = 0.4;
  const maxSentiment = 1.0;

  const getX = (index: number) => {
    return paddingX + (index * (chartWidth - 2 * paddingX)) / (data.length - 1 || 1);
  };

  const getYRating = (val: number) => {
    const clamped = Math.max(minRating, Math.min(maxRating, val));
    const ratio = (clamped - minRating) / (maxRating - minRating);
    return height - paddingY - ratio * (height - 2 * paddingY);
  };

  const getYSentiment = (val: number) => {
    const clamped = Math.max(minSentiment, Math.min(maxSentiment, val));
    const ratio = (clamped - minSentiment) / (maxSentiment - minSentiment);
    return height - paddingY - ratio * (height - 2 * paddingY);
  };

  // Build SVG path strings
  const ratingPoints = data.map((d, i) => `${getX(i)},${getYRating(d.community_rating)}`).join(" ");
  const sentimentPoints = data.map((d, i) => `${getX(i)},${getYSentiment(d.sentiment_score)}`).join(" ");

  const hoveredPoint = hoveredIndex !== null ? data[hoveredIndex] : null;

  return (
    <div className="bg-slate-50 dark:bg-midnight-card p-5 rounded-2xl border border-matinee-border dark:border-midnight-border space-y-4">
      
      {/* Header & Legend */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h3 className="font-bold text-sm text-slate-900 dark:text-white flex items-center gap-2">
            <TrendingUp className="w-4 h-4 text-taxi" />
            Episode Rating & Sentiment Curve
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Community ratings plotted alongside discussion NLP sentiment across episodes.
          </p>
        </div>

        {/* Legend */}
        <div className="flex items-center gap-4 text-xs font-semibold">
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-taxi shadow-sm" />
            <span className="text-slate-700 dark:text-slate-300">Rating (1-10)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-cyan-400 shadow-sm" />
            <span className="text-slate-700 dark:text-slate-300">Sentiment (%)</span>
          </div>
        </div>
      </div>

      {/* SVG Chart Container */}
      <div className="overflow-x-auto pb-2">
        <svg
          viewBox={`0 0 ${chartWidth} ${height}`}
          className="w-full min-w-[500px] h-[180px] overflow-visible"
        >
          {/* Horizontal Grid lines */}
          {[0.25, 0.5, 0.75, 1.0].map((level, i) => {
            const y = height - paddingY - level * (height - 2 * paddingY);
            return (
              <line
                key={i}
                x1={paddingX}
                y1={y}
                x2={chartWidth - paddingX}
                y2={y}
                stroke="currentColor"
                className="text-slate-200 dark:text-midnight-border"
                strokeDasharray="4 4"
              />
            );
          })}

          {/* Rating Line (Amber Taxi) */}
          <polyline
            fill="none"
            stroke="#FACC15"
            strokeWidth="3"
            strokeLinecap="round"
            strokeLinejoin="round"
            points={ratingPoints}
          />

          {/* Sentiment Line (Cyan) */}
          <polyline
            fill="none"
            stroke="#22D3EE"
            strokeWidth="2.5"
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeDasharray="5 3"
            points={sentimentPoints}
          />

          {/* Data Points */}
          {data.map((d, i) => {
            const x = getX(i);
            const yRating = getYRating(d.community_rating);
            const ySent = getYSentiment(d.sentiment_score);
            const isHovered = hoveredIndex === i;

            return (
              <g key={i} className="cursor-pointer" onMouseEnter={() => setHoveredIndex(i)}>
                {/* Rating Point */}
                <circle
                  cx={x}
                  y1={yRating}
                  cy={yRating}
                  r={isHovered ? 6 : 4}
                  fill="#FACC15"
                  stroke="#0B0E14"
                  strokeWidth="2"
                  className="transition-all"
                />

                {/* Sentiment Point */}
                <circle
                  cx={x}
                  cy={ySent}
                  r={isHovered ? 5 : 3.5}
                  fill="#22D3EE"
                  stroke="#0B0E14"
                  strokeWidth="1.5"
                  className="transition-all"
                />

                {/* X Axis Label */}
                <text
                  x={x}
                  y={height - 6}
                  textAnchor="middle"
                  className={`text-[10px] font-semibold select-none ${
                    isHovered
                      ? "fill-slate-950 dark:fill-white font-bold"
                      : "fill-slate-400 dark:fill-slate-500"
                  }`}
                >
                  {d.episode_code}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      {/* Hover Info Tooltip Bar */}
      {hoveredPoint ? (
        <div className="flex items-center justify-between p-3 rounded-xl bg-white dark:bg-midnight-elevated border border-matinee-border dark:border-midnight-border text-xs">
          <div className="flex items-center gap-2">
            <span className="font-extrabold px-2 py-0.5 rounded bg-taxi text-slate-950">
              {hoveredPoint.episode_code}
            </span>
            <span className="font-semibold text-slate-700 dark:text-slate-300">
              Season {hoveredPoint.season_number}, Episode {hoveredPoint.episode_number}
            </span>
          </div>

          <div className="flex items-center gap-4">
            <span className="flex items-center gap-1 font-bold text-amber-500">
              <Star className="w-3.5 h-3.5 fill-amber-500" />
              {hoveredPoint.community_rating.toFixed(1)} / 10
            </span>
            <span className="flex items-center gap-1 font-bold text-cyan-500 dark:text-cyan-400">
              <MessageSquare className="w-3.5 h-3.5" />
              {Math.round(hoveredPoint.sentiment_score * 100)}% Positive
            </span>
          </div>
        </div>
      ) : (
        <div className="text-center text-[11px] text-slate-400 italic">
          Hover over points to inspect episode rating and NLP sentiment breakdown.
        </div>
      )}
    </div>
  );
}
