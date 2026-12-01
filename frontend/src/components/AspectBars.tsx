import { AspectSentiments } from "@/lib/types";

interface AspectBarsProps {
  aspects: AspectSentiments;
}

export function AspectBars({ aspects }: AspectBarsProps) {
  const aspectConfig = [
    { key: "story", label: "Story & Narrative", color: "from-amber-500 to-taxi" },
    { key: "acting", label: "Acting & Voice Performance", color: "from-rose-500 to-cinema" },
    { key: "cinematography", label: "Cinematography & Animation", color: "from-indigo-500 to-cyan-400" },
    { key: "pacing", label: "Pacing & Flow", color: "from-emerald-500 to-teal-400" },
  ];

  return (
    <div className="space-y-3.5 bg-slate-50 dark:bg-midnight-card p-4 rounded-xl border border-matinee-border dark:border-midnight-border">
      <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 flex items-center justify-between">
        <span>Aspect Sentiment Breakdown</span>
        <span className="text-[10px] lowercase text-slate-400">nlp analyzed</span>
      </h4>

      <div className="space-y-2.5">
        {aspectConfig.map(({ key, label, color }) => {
          const rawVal = aspects[key as keyof AspectSentiments] ?? 0.7;
          const pct = Math.round(rawVal * 100);

          return (
            <div key={key} className="space-y-1">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-700 dark:text-slate-300">
                  {label}
                </span>
                <span className="font-bold text-slate-900 dark:text-white">
                  {pct}%
                </span>
              </div>
              <div className="w-full h-2 rounded-full bg-slate-200 dark:bg-midnight-elevated overflow-hidden">
                <div
                  className={`h-full rounded-full bg-gradient-to-r ${color} transition-all duration-700`}
                  style={{ width: `${Math.max(5, Math.min(100, pct))}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
