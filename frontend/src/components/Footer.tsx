import Link from "next/link";
import { CinemaTaxiLogo } from "./CinemaTaxiLogo";

export function Footer() {
  return (
    <footer className="border-t border-slate-200/80 dark:border-white/10 bg-transparent transition-colors py-8 mt-16">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4">
        
        {/* Brand & Tagline */}
        <div className="flex flex-col items-center sm:items-start gap-1">
          <Link href="/" className="flex items-center gap-2.5 group">
            <CinemaTaxiLogo size={28} className="group-hover:scale-105 transition-transform" />
            <span className="font-extrabold text-slate-900 dark:text-white tracking-tight">
              CINEMA <span className="text-taxi">TAXI</span>
            </span>
          </Link>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 text-center sm:text-left">
            Discover movies, series, and anime matched to your mood.
          </p>
        </div>

        {/* Copyright */}
        <div className="text-xs text-slate-400 dark:text-slate-500 text-center sm:text-right">
          © 2026 Cinema Taxi. All rights reserved.
        </div>
      </div>
    </footer>
  );
}
