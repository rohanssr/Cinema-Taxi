"use client";

import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import {
  Bookmark,
  Sparkles,
  Users,
  LogOut,
} from "lucide-react";
import { ThemeToggle } from "./ThemeToggle";
import { CinemaTaxiLogo } from "./CinemaTaxiLogo";
import { api } from "@/lib/api";
import { UserProfile, MediaCategory } from "@/lib/types";
import { toast } from "./ToastProvider";

export function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const searchParams = useSearchParams();
  const currentCategory = (searchParams.get("category") as MediaCategory) || "all";

  const [user, setUser] = useState<UserProfile | null>(null);
  const [loadingDemo, setLoadingDemo] = useState(false);

  useEffect(() => {
    const cur = api.getCurrentUser();
    setUser(cur);

    const syncUser = () => {
      setUser(api.getCurrentUser());
    };

    window.addEventListener("storage", syncUser);
    window.addEventListener("cinema_taxi_logout", () => setUser(null));
    window.addEventListener("cinema_taxi_unauthorized", () => setUser(null));

    return () => {
      window.removeEventListener("storage", syncUser);
      window.removeEventListener("cinema_taxi_logout", () => setUser(null));
      window.removeEventListener("cinema_taxi_unauthorized", () => setUser(null));
    };
  }, []);

  const handleDemoRide = async () => {
    try {
      setLoadingDemo(true);
      const res = await api.demoLogin();
      setUser(res.user);
      toast.success("Welcome aboard, Demo Passenger! Taste profile active.");
      router.refresh();
    } catch (err: any) {
      toast.error("Failed to start demo ride: " + err.message);
    } finally {
      setLoadingDemo(false);
    }
  };

  const handleLogout = () => {
    api.logout();
    setUser(null);
    toast.success("Signed out successfully");
    if (pathname === "/profile") {
      router.push("/");
    } else {
      router.refresh();
    }
  };

  const handleOpenAuth = (isRegister: boolean = false) => {
    window.dispatchEvent(
      new CustomEvent("cinema_taxi_open_auth", { detail: { isRegister } })
    );
  };

  const handleCategoryChange = (cat: MediaCategory) => {
    const params = new URLSearchParams(searchParams.toString());
    if (cat === "all") {
      params.delete("category");
    } else {
      params.set("category", cat);
    }
    router.push(`/?${params.toString()}`);
  };

  return (
    <header className="sticky top-0 z-50 glass-nav transition-colors">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-14">
          
          {/* Brand Logo & Categories */}
          <div className="flex items-center gap-6 sm:gap-8">
            <Link href="/" className="flex items-center gap-2.5 group">
              <CinemaTaxiLogo size={32} className="group-hover:scale-105 transition-transform" />
              <span className="font-bold tracking-tight text-base sm:text-lg text-slate-900 dark:text-white">
                CINEMA <span className="text-taxi">TAXI</span>
              </span>
            </Link>

            {/* Category Filter Links (Desktop) */}
            <nav className="hidden md:flex items-center gap-1 text-xs">
              {(["all", "movie", "series", "anime", "new-releases"] as MediaCategory[]).map((cat) => {
                const isActive = currentCategory === cat && pathname === "/";
                const labelMap: Record<MediaCategory, string> = {
                  all: "All",
                  movie: "Movies",
                  series: "Series",
                  anime: "Anime",
                  "new-releases": "New Releases",
                };
                return (
                  <button
                    key={cat}
                    onClick={() => handleCategoryChange(cat)}
                    className={`px-2.5 py-1 font-medium rounded-md transition-colors ${
                      isActive
                        ? "text-slate-950 dark:text-white bg-slate-200/80 dark:bg-white/10 font-semibold ring-1 ring-taxi/30"
                        : "text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
                    }`}
                  >
                    {labelMap[cat]}
                  </button>
                );
              })}
            </nav>
          </div>

          {/* Navigation Links & Actions */}
          <div className="flex items-center gap-2 sm:gap-3">
            <Link
              href="/blend"
              className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 text-xs font-medium text-slate-600 dark:text-slate-400 hover:text-slate-950 dark:hover:text-white transition-colors"
            >
              <Users className="w-3.5 h-3.5 text-slate-400" />
              <span>Shared Ride</span>
            </Link>

            <Link
              href="/watchlist"
              className="flex items-center gap-1.5 px-2.5 py-1 text-xs font-medium text-slate-600 dark:text-slate-400 hover:text-slate-950 dark:hover:text-white transition-colors"
            >
              <Bookmark className="w-3.5 h-3.5 text-slate-400" />
              <span>Watchlist</span>
            </Link>

            {/* Theme Toggle */}
            <ThemeToggle />

            {/* Auth / Demo Button */}
            {user ? (
              <div className="flex items-center gap-2 pl-2 border-l border-slate-200 dark:border-white/10">
                <Link
                  href="/profile"
                  className="flex items-center gap-2 px-2.5 py-1 rounded-md bg-slate-100 hover:bg-slate-200/70 dark:bg-white/[0.06] dark:hover:bg-white/10 text-xs font-medium border border-slate-200 dark:border-white/10 transition-colors group"
                  title="View your Profile & Taste Calibration"
                >
                  <span className="w-5 h-5 rounded-full bg-taxi/20 text-taxi border border-taxi/40 flex items-center justify-center font-bold text-[10px] shrink-0">
                    {user.name ? user.name.slice(0, 1).toUpperCase() : "P"}
                  </span>
                  <span className="max-w-[100px] truncate text-slate-800 dark:text-slate-200 group-hover:text-taxi transition-colors">
                    {user.name}
                  </span>
                  {user.is_demo && (
                    <span className="px-1 py-0.2 bg-taxi/20 text-taxi text-[9px] font-bold rounded">
                      DEMO
                    </span>
                  )}
                </Link>

                <button
                  onClick={handleLogout}
                  className="flex items-center gap-1.5 px-2.5 py-1 text-xs font-medium text-slate-500 dark:text-slate-400 hover:text-rose-500 dark:hover:text-rose-400 border border-slate-200/80 dark:border-white/10 hover:border-rose-500/40 dark:hover:border-rose-500/40 rounded-md transition-colors"
                  title="Sign Out of Cinema Taxi"
                >
                  <LogOut className="w-3.5 h-3.5" />
                  <span className="hidden sm:inline">Sign Out</span>
                </button>
              </div>
            ) : (
              <div className="flex items-center gap-2 pl-2 border-l border-slate-200 dark:border-white/10">
                <button
                  onClick={handleDemoRide}
                  disabled={loadingDemo}
                  className="flex items-center gap-1.5 px-3 py-1.5 bg-taxi hover:bg-taxi-hover text-slate-950 font-semibold text-xs rounded-md transition-all active:scale-95 disabled:opacity-50"
                  title="Instantly test all features with calibrated profile"
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>{loadingDemo ? "Calibrating..." : "1-Click Demo"}</span>
                </button>

                <button
                  onClick={() => handleOpenAuth(false)}
                  className="px-2.5 py-1.5 text-xs font-medium text-slate-600 dark:text-slate-300 hover:text-slate-950 dark:hover:text-white transition-colors"
                >
                  Sign In
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
}
