"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  User,
  Mail,
  Bookmark,
  CheckCircle2,
  Star,
  LogOut,
  Edit3,
  Sliders,
  Sparkles,
  Trash2,
  Film,
  Calendar,
  Loader2,
  Check,
  Plus,
  Clock,
  ArrowRight,
  Shield,
  Eye
} from "lucide-react";
import { api } from "@/lib/api";
import { UserProfileFull, WatchlistItem, UserReviewItem } from "@/lib/types";
import { toast } from "@/components/ToastProvider";
import { CinemaTaxiLogo } from "@/components/CinemaTaxiLogo";

const AVAILABLE_GENRES = [
  "Sci-Fi",
  "Psychological Thriller",
  "Cyberpunk",
  "Anime",
  "Indian Cinema",
  "Action & Adventure",
  "Neo-Noir",
  "Dystopian",
  "Mind-Bending",
  "Comedy",
  "Crime",
  "Drama",
  "Supernatural",
  "Horror",
  "Cozy / Slice of Life",
  "Mystery"
];

export default function ProfilePage() {
  const router = useRouter();
  const [profile, setProfile] = useState<UserProfileFull | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"watchlist" | "watched" | "reviews">("watchlist");

  // Taste Editor state
  const [selectedGenres, setSelectedGenres] = useState<string[]>([]);
  const [savingTaste, setSavingTaste] = useState(false);

  // Edit Name & Bio Modal
  const [editingInfo, setEditingInfo] = useState(false);
  const [editName, setEditName] = useState("");
  const [editBio, setEditBio] = useState("");
  const [savingInfo, setSavingInfo] = useState(false);

  // Auth / Demo state
  const [loadingDemo, setLoadingDemo] = useState(false);

  useEffect(() => {
    loadProfile();

    const handleLogoutSync = () => {
      setProfile(null);
    };

    window.addEventListener("cinema_taxi_logout", handleLogoutSync);
    window.addEventListener("cinema_taxi_unauthorized", handleLogoutSync);

    return () => {
      window.removeEventListener("cinema_taxi_logout", handleLogoutSync);
      window.removeEventListener("cinema_taxi_unauthorized", handleLogoutSync);
    };
  }, []);

  const loadProfile = async () => {
    const user = api.getCurrentUser();
    if (!user) {
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      const data = await api.getUserProfile();
      setProfile(data);
      setSelectedGenres(data.favorite_genres || []);
      setEditName(data.name || "");
      setEditBio(data.bio || "");
    } catch (err: any) {
      console.error("Profile load error:", err);
      // Fallback: use local storage user
      setProfile({
        ...user,
        watchlist: [],
        watched_history: [],
        reviews: [],
        stats: { watchlist_count: 0, watched_count: 0, reviews_count: 0 }
      });
      setSelectedGenres(user.favorite_genres || []);
    } finally {
      setLoading(false);
    }
  };

  const handleSignOut = () => {
    api.logout();
    setProfile(null);
    toast.success("Signed out successfully");
    router.push("/");
  };

  const handleDemoLogin = async () => {
    try {
      setLoadingDemo(true);
      await api.demoLogin();
      toast.success("Welcome aboard, Demo Passenger!");
      await loadProfile();
    } catch (err: any) {
      toast.error("Demo login failed: " + err.message);
    } finally {
      setLoadingDemo(false);
    }
  };

  const handleOpenAuth = () => {
    window.dispatchEvent(new CustomEvent("cinema_taxi_open_auth", { detail: { isRegister: false } }));
  };

  const toggleGenre = (genre: string) => {
    if (selectedGenres.includes(genre)) {
      setSelectedGenres(selectedGenres.filter((g) => g !== genre));
    } else {
      setSelectedGenres([...selectedGenres, genre]);
    }
  };

  const handleSaveTaste = async () => {
    try {
      setSavingTaste(true);
      const updated = await api.updateUserProfile({
        favorite_genres: selectedGenres
      });
      setProfile(updated);
      toast.success("Taste matrix saved! Homepage recommendations recalibrated.");
    } catch (err: any) {
      toast.error("Failed to save taste preferences: " + err.message);
    } finally {
      setSavingTaste(false);
    }
  };

  const handleSaveInfo = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setSavingInfo(true);
      const updated = await api.updateUserProfile({
        name: editName,
        bio: editBio
      });
      setProfile(updated);
      setEditingInfo(false);
      toast.success("Profile updated successfully!");
    } catch (err: any) {
      toast.error("Failed to update profile: " + err.message);
    } finally {
      setSavingInfo(false);
    }
  };

  const handleRemoveWatchlist = async (mediaId: string) => {
    try {
      await api.removeFromWatchlist(mediaId);
      if (profile) {
        const nextWatchlist = profile.watchlist.filter((w) => w.media_id !== mediaId);
        const nextWatched = profile.watched_history.filter((w) => w.media_id !== mediaId);
        setProfile({
          ...profile,
          watchlist: nextWatchlist,
          watched_history: nextWatched,
          stats: {
            ...profile.stats,
            watchlist_count: nextWatchlist.length,
            watched_count: nextWatched.length
          }
        });
      }
      toast.info("Removed from your watchlist.");
    } catch (err: any) {
      toast.error("Failed to remove: " + err.message);
    }
  };

  // 1. Loading State
  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-28 flex flex-col items-center justify-center gap-3 text-slate-400">
        <Loader2 className="w-8 h-8 animate-spin text-taxi" />
        <span className="text-xs font-medium">Hailing passenger profile...</span>
      </div>
    );
  }

  // 2. Unauthenticated State
  if (!profile) {
    return (
      <div className="max-w-xl mx-auto px-4 py-20 animate-fade-in text-center">
        <div className="p-8 sm:p-10 rounded-2xl bg-white dark:bg-white/[0.04] border border-slate-200 dark:border-white/10 shadow-xl space-y-6">
          <div className="w-16 h-16 mx-auto rounded-2xl bg-taxi/15 border border-taxi/30 flex items-center justify-center">
            <CinemaTaxiLogo size={36} />
          </div>

          <div className="space-y-2">
            <h1 className="font-serif text-2xl sm:text-3xl font-bold text-slate-900 dark:text-white">
              Passenger Profile
            </h1>
            <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 max-w-md mx-auto leading-relaxed">
              Sign in to manage your saved watchlist, review history, and calibrate your 384-dimensional mood recommendations.
            </p>
          </div>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-2">
            <button
              onClick={handleDemoLogin}
              disabled={loadingDemo}
              className="w-full sm:w-auto px-6 py-2.5 bg-taxi hover:bg-taxi-hover text-slate-950 font-bold text-xs rounded-xl shadow-lg transition-all active:scale-95 disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {loadingDemo ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Calibrating...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  <span>1-Click Demo Ride</span>
                </>
              )}
            </button>

            <button
              onClick={handleOpenAuth}
              className="w-full sm:w-auto px-6 py-2.5 bg-slate-100 hover:bg-slate-200 dark:bg-white/10 dark:hover:bg-white/15 text-slate-900 dark:text-white font-medium text-xs rounded-xl border border-slate-200 dark:border-white/10 transition-colors"
            >
              Sign In or Register
            </button>
          </div>
        </div>
      </div>
    );
  }

  const initials = profile.name
    ? profile.name
        .split(" ")
        .map((p) => p[0])
        .slice(0, 2)
        .join("")
        .toUpperCase()
    : "P";

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-10 animate-fade-in">
      
      {/* Sleek Profile Header Banner */}
      <section className="relative overflow-hidden p-6 sm:p-8 rounded-2xl bg-white/80 dark:bg-white/[0.04] backdrop-blur-xl border border-slate-200 dark:border-white/10 shadow-xl">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          
          {/* Avatar & Info */}
          <div className="flex items-start sm:items-center gap-4 sm:gap-5">
            <div className="relative w-16 h-16 sm:w-20 sm:sm:h-20 rounded-2xl bg-gradient-to-br from-taxi/30 to-taxi/10 border-2 border-taxi/40 flex items-center justify-center font-serif text-xl sm:text-2xl font-bold text-taxi shadow-lg shrink-0">
              <span>{initials}</span>
              <span className="absolute -bottom-1 -right-1 w-4 h-4 rounded-full bg-emerald-500 border-2 border-white dark:border-slate-900" title="Online" />
            </div>

            <div className="space-y-1.5">
              <div className="flex flex-wrap items-center gap-2">
                <h1 className="font-serif text-2xl sm:text-3xl font-bold text-slate-900 dark:text-white tracking-tight">
                  {profile.name}
                </h1>
                {profile.is_demo ? (
                  <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-taxi/20 text-taxi border border-taxi/30 tracking-wider uppercase">
                    Demo Passenger
                  </span>
                ) : (
                  <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/15 text-emerald-500 border border-emerald-500/30 tracking-wider uppercase">
                    Member
                  </span>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500 dark:text-slate-400">
                <span className="flex items-center gap-1">
                  <Mail className="w-3.5 h-3.5" />
                  {profile.email}
                </span>
                <span>•</span>
                <span className="flex items-center gap-1">
                  <Shield className="w-3.5 h-3.5 text-taxi" />
                  Calibrated Embedding Active
                </span>
              </div>

              {profile.bio && (
                <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 pt-1 max-w-xl italic">
                  &ldquo;{profile.bio}&rdquo;
                </p>
              )}
            </div>
          </div>

          {/* Action Bar: Edit Profile + Prominent Sign Out */}
          <div className="flex items-center gap-2.5 self-end md:self-auto shrink-0">
            <button
              onClick={() => setEditingInfo(true)}
              className="flex items-center gap-1.5 px-3 py-2 text-xs font-semibold rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-white/[0.08] dark:hover:bg-white/15 text-slate-900 dark:text-white border border-slate-200 dark:border-white/10 transition-colors"
            >
              <Edit3 className="w-3.5 h-3.5 text-slate-500 dark:text-slate-400" />
              <span>Edit Profile</span>
            </button>

            <button
              onClick={handleSignOut}
              className="flex items-center gap-1.5 px-3.5 py-2 text-xs font-semibold rounded-xl bg-rose-500/10 hover:bg-rose-500 text-rose-500 hover:text-white border border-rose-500/30 hover:border-transparent transition-all shadow-sm active:scale-95"
              title="Sign Out of Cinema Taxi"
            >
              <LogOut className="w-3.5 h-3.5" />
              <span>Sign Out</span>
            </button>
          </div>
        </div>

        {/* Quick Stats Counter Grid */}
        <div className="grid grid-cols-3 gap-3 sm:gap-4 mt-6 pt-6 border-t border-slate-200/80 dark:border-white/10">
          <div className="p-3 sm:p-4 rounded-xl bg-slate-100/60 dark:bg-white/[0.02] border border-slate-200/60 dark:border-white/5 text-center sm:text-left">
            <span className="text-[10px] font-semibold tracking-wider uppercase text-slate-400 dark:text-slate-500 block">
              Watchlist
            </span>
            <span className="font-serif text-xl sm:text-2xl font-bold text-slate-900 dark:text-white mt-0.5 block">
              {profile.stats?.watchlist_count || profile.watchlist?.length || 0}
            </span>
          </div>

          <div className="p-3 sm:p-4 rounded-xl bg-slate-100/60 dark:bg-white/[0.02] border border-slate-200/60 dark:border-white/5 text-center sm:text-left">
            <span className="text-[10px] font-semibold tracking-wider uppercase text-slate-400 dark:text-slate-500 block">
              Watched Titles
            </span>
            <span className="font-serif text-xl sm:text-2xl font-bold text-slate-900 dark:text-white mt-0.5 block">
              {profile.stats?.watched_count || profile.watched_history?.length || 0}
            </span>
          </div>

          <div className="p-3 sm:p-4 rounded-xl bg-slate-100/60 dark:bg-white/[0.02] border border-slate-200/60 dark:border-white/5 text-center sm:text-left">
            <span className="text-[10px] font-semibold tracking-wider uppercase text-slate-400 dark:text-slate-500 block">
              Reviews Written
            </span>
            <span className="font-serif text-xl sm:text-2xl font-bold text-slate-900 dark:text-white mt-0.5 block">
              {profile.stats?.reviews_count || profile.reviews?.length || 0}
            </span>
          </div>
        </div>
      </section>

      {/* Interactive Taste & Mood Preferences Editor */}
      <section className="p-6 sm:p-8 rounded-2xl bg-white/80 dark:bg-white/[0.04] backdrop-blur-xl border border-slate-200 dark:border-white/10 shadow-lg space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <div className="flex items-center gap-2">
              <Sliders className="w-4 h-4 text-taxi" />
              <h2 className="font-serif text-lg sm:text-xl font-bold text-slate-900 dark:text-white">
                Taste &amp; Mood Preferences
              </h2>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
              Select your favorite cinema vibes to recalibrate your 384-dimensional recommendation vector on the fly.
            </p>
          </div>

          <button
            onClick={handleSaveTaste}
            disabled={savingTaste}
            className="self-start sm:self-auto px-4 py-2 bg-taxi hover:bg-taxi-hover text-slate-950 font-bold text-xs rounded-xl shadow-md transition-all active:scale-95 disabled:opacity-50 flex items-center gap-1.5"
          >
            {savingTaste ? (
              <>
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                <span>Recalibrating...</span>
              </>
            ) : (
              <>
                <Check className="w-3.5 h-3.5" />
                <span>Save Preferences</span>
              </>
            )}
          </button>
        </div>

        {/* Toggleable Genre / Vibe Badges */}
        <div className="flex flex-wrap gap-2 pt-2">
          {AVAILABLE_GENRES.map((genre) => {
            const isSelected = selectedGenres.includes(genre);
            return (
              <button
                key={genre}
                type="button"
                onClick={() => toggleGenre(genre)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all flex items-center gap-1.5 ${
                  isSelected
                    ? "bg-taxi text-slate-950 font-bold shadow-sm"
                    : "bg-slate-100 hover:bg-slate-200/70 dark:bg-white/[0.06] dark:hover:bg-white/10 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-white/10"
                }`}
              >
                {isSelected ? (
                  <Check className="w-3 h-3 stroke-[3]" />
                ) : (
                  <Plus className="w-3 h-3 text-slate-400" />
                )}
                <span>{genre}</span>
              </button>
            );
          })}
        </div>
      </section>

      {/* Tabbed Activity Section */}
      <section className="space-y-6">
        
        {/* Tab Switcher */}
        <div className="flex items-center justify-between border-b border-slate-200/80 dark:border-white/10 pb-2">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setActiveTab("watchlist")}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md transition-colors ${
                activeTab === "watchlist"
                  ? "bg-slate-200/80 dark:bg-white/10 text-slate-900 dark:text-white"
                  : "text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
              }`}
            >
              <Bookmark className="w-3.5 h-3.5" />
              <span>My Watchlist ({profile.watchlist?.length || 0})</span>
            </button>

            <button
              onClick={() => setActiveTab("watched")}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md transition-colors ${
                activeTab === "watched"
                  ? "bg-slate-200/80 dark:bg-white/10 text-slate-900 dark:text-white"
                  : "text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
              }`}
            >
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span>Watched ({profile.watched_history?.length || 0})</span>
            </button>

            <button
              onClick={() => setActiveTab("reviews")}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md transition-colors ${
                activeTab === "reviews"
                  ? "bg-slate-200/80 dark:bg-white/10 text-slate-900 dark:text-white"
                  : "text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
              }`}
            >
              <Star className="w-3.5 h-3.5" />
              <span>My Reviews ({profile.reviews?.length || 0})</span>
            </button>
          </div>

          {activeTab === "watchlist" && (
            <Link
              href="/watchlist"
              className="text-xs font-semibold text-taxi hover:underline flex items-center gap-1"
            >
              <span>Open Plan My Ride</span>
              <ArrowRight className="w-3 h-3" />
            </Link>
          )}
        </div>

        {/* Tab 1: Watchlist */}
        {activeTab === "watchlist" && (
          <div>
            {profile.watchlist && profile.watchlist.length > 0 ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {profile.watchlist.map((item) => {
                  const media = item.media;
                  const poster = media?.poster_path
                    ? media.poster_path.startsWith("http")
                      ? media.poster_path
                      : `https://image.tmdb.org/t/p/w300${media.poster_path}`
                    : null;
                  return (
                    <div
                      key={item.id}
                      className="flex items-center gap-3 p-3 rounded-xl bg-white dark:bg-white/[0.03] border border-slate-200/80 dark:border-white/10 hover:border-taxi/50 transition-all group"
                    >
                      <Link
                        href={`/media/${media?.media_type || "movie"}/${item.media_id}`}
                        className="relative w-14 h-20 rounded-lg overflow-hidden bg-slate-900 shrink-0 border border-slate-200/50 dark:border-white/10"
                      >
                        {poster ? (
                          <img
                            src={poster}
                            alt={media?.title || "Poster"}
                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                          />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center text-slate-600">
                            <Film className="w-5 h-5" />
                          </div>
                        )}
                      </Link>

                      <div className="flex-1 min-w-0">
                        <Link
                          href={`/media/${media?.media_type || "movie"}/${item.media_id}`}
                          className="font-medium text-sm text-slate-900 dark:text-slate-100 truncate block hover:text-taxi transition-colors"
                        >
                          {media?.title || "Untitled"}
                        </Link>
                        <div className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-2 mt-0.5">
                          <span className="uppercase text-[10px] font-semibold px-1.5 py-0.2 rounded bg-slate-100 dark:bg-white/10">
                            {media?.media_type || "FILM"}
                          </span>
                          {media?.vote_average ? (
                            <span className="flex items-center gap-0.5 text-amber-500 font-medium">
                              <Star className="w-3 h-3 fill-amber-500" />
                              {media.vote_average.toFixed(1)}
                            </span>
                          ) : null}
                        </div>
                        <span className="inline-block mt-2 text-[10px] font-medium text-slate-400">
                          Status: <span className="capitalize text-slate-600 dark:text-slate-300">{item.status.replace(/_/g, " ")}</span>
                        </span>
                      </div>

                      <button
                        onClick={() => handleRemoveWatchlist(item.media_id)}
                        className="p-2 text-slate-400 hover:text-rose-500 transition-colors rounded-lg hover:bg-rose-500/10"
                        title="Remove from watchlist"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="py-16 text-center text-slate-400 space-y-2">
                <Bookmark className="w-8 h-8 mx-auto text-slate-500" />
                <p className="text-sm font-medium">Your watchlist is currently empty.</p>
                <Link href="/" className="inline-block text-xs text-taxi hover:underline font-semibold">
                  Browse catalog &amp; hail your next watch →
                </Link>
              </div>
            )}
          </div>
        )}

        {/* Tab 2: Watched History */}
        {activeTab === "watched" && (
          <div>
            {profile.watched_history && profile.watched_history.length > 0 ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {profile.watched_history.map((item) => {
                  const media = item.media;
                  const poster = media?.poster_path
                    ? media.poster_path.startsWith("http")
                      ? media.poster_path
                      : `https://image.tmdb.org/t/p/w300${media.poster_path}`
                    : null;
                  return (
                    <div
                      key={item.id}
                      className="flex items-center gap-3 p-3 rounded-xl bg-white dark:bg-white/[0.03] border border-slate-200/80 dark:border-white/10 hover:border-emerald-500/50 transition-all group"
                    >
                      <Link
                        href={`/media/${media?.media_type || "movie"}/${item.media_id}`}
                        className="relative w-14 h-20 rounded-lg overflow-hidden bg-slate-900 shrink-0 border border-slate-200/50 dark:border-white/10"
                      >
                        {poster ? (
                          <img
                            src={poster}
                            alt={media?.title || "Poster"}
                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                          />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center text-slate-600">
                            <Film className="w-5 h-5" />
                          </div>
                        )}
                      </Link>

                      <div className="flex-1 min-w-0">
                        <Link
                          href={`/media/${media?.media_type || "movie"}/${item.media_id}`}
                          className="font-medium text-sm text-slate-900 dark:text-slate-100 truncate block hover:text-emerald-400 transition-colors"
                        >
                          {media?.title || "Untitled"}
                        </Link>
                        <div className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-2 mt-0.5">
                          <span className="uppercase text-[10px] font-semibold px-1.5 py-0.2 rounded bg-emerald-500/10 text-emerald-500">
                            COMPLETED
                          </span>
                          {media?.vote_average ? (
                            <span className="flex items-center gap-0.5 text-amber-500 font-medium">
                              <Star className="w-3 h-3 fill-amber-500" />
                              {media.vote_average.toFixed(1)}
                            </span>
                          ) : null}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="py-16 text-center text-slate-400 space-y-2">
                <CheckCircle2 className="w-8 h-8 mx-auto text-slate-500" />
                <p className="text-sm font-medium">No watched history recorded yet.</p>
                <p className="text-xs text-slate-500">
                  Mark items as watched on their detail page to track your viewing history.
                </p>
              </div>
            )}
          </div>
        )}

        {/* Tab 3: Reviews */}
        {activeTab === "reviews" && (
          <div className="space-y-4">
            {profile.reviews && profile.reviews.length > 0 ? (
              profile.reviews.map((rev) => (
                <div
                  key={rev.id}
                  className="p-5 rounded-xl bg-white dark:bg-white/[0.03] border border-slate-200/80 dark:border-white/10 space-y-3"
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <Link
                        href={`/media/${rev.media_type || "movie"}/${rev.media_id}`}
                        className="font-bold text-base text-slate-900 dark:text-white hover:text-taxi transition-colors"
                      >
                        {rev.media_title || "Review"}
                      </Link>
                      <span className="text-xs text-slate-500 ml-2">
                        {rev.media_year && `(${rev.media_year})`}
                      </span>
                    </div>

                    <div className="flex items-center gap-1 px-2 py-0.5 rounded bg-amber-500/15 text-amber-500 font-bold text-xs border border-amber-500/30">
                      <Star className="w-3 h-3 fill-amber-500" />
                      <span>{rev.rating}/10</span>
                    </div>
                  </div>

                  <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed">
                    {rev.review_text}
                  </p>

                  {/* Aspect Sentiments */}
                  {rev.aspect_sentiments && (
                    <div className="flex flex-wrap gap-2 pt-1 border-t border-slate-100 dark:border-white/5">
                      {Object.entries(rev.aspect_sentiments).map(([aspect, score]) => (
                        <div
                          key={aspect}
                          className="px-2 py-0.5 rounded text-[10px] font-semibold bg-slate-100 dark:bg-white/5 text-slate-600 dark:text-slate-400 border border-slate-200 dark:border-white/10"
                        >
                          <span className="capitalize">{aspect}:</span>{" "}
                          <span className={score >= 0.7 ? "text-emerald-500" : score >= 0.4 ? "text-amber-500" : "text-rose-500"}>
                            {Math.round(score * 100)}%
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))
            ) : (
              <div className="py-16 text-center text-slate-400 space-y-2">
                <Star className="w-8 h-8 mx-auto text-slate-500" />
                <p className="text-sm font-medium">You haven&apos;t posted any reviews yet.</p>
                <p className="text-xs text-slate-500">
                  Head over to any movie or series detail page to share your critique.
                </p>
              </div>
            )}
          </div>
        )}
      </section>

      {/* Edit Profile Modal */}
      {editingInfo && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm animate-fade-in">
          <div className="w-full max-w-md p-6 rounded-2xl bg-white dark:bg-midnight-elevated border border-slate-200 dark:border-white/10 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-200 dark:border-white/10">
              <h3 className="font-serif text-lg font-bold text-slate-900 dark:text-white">
                Edit Rider Profile
              </h3>
              <button
                onClick={() => setEditingInfo(false)}
                className="text-slate-400 hover:text-slate-900 dark:hover:text-white text-xs font-semibold"
              >
                Cancel
              </button>
            </div>

            <form onSubmit={handleSaveInfo} className="space-y-4">
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">
                  Display Name
                </label>
                <input
                  type="text"
                  value={editName}
                  onChange={(e) => setEditName(e.target.value)}
                  required
                  className="w-full px-3 py-2 text-sm rounded-lg bg-slate-50 dark:bg-white/5 border border-slate-200 dark:border-white/10 focus:outline-none focus:border-taxi text-slate-900 dark:text-white"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">
                  Bio / Cinematic Taste
                </label>
                <textarea
                  value={editBio}
                  onChange={(e) => setEditBio(e.target.value)}
                  rows={3}
                  placeholder="e.g. Neo-noir lover, anime enthusiast, sci-fi explorer..."
                  className="w-full px-3 py-2 text-sm rounded-lg bg-slate-50 dark:bg-white/5 border border-slate-200 dark:border-white/10 focus:outline-none focus:border-taxi text-slate-900 dark:text-white"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setEditingInfo(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-500 hover:text-slate-900 dark:hover:text-white rounded-lg transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={savingInfo}
                  className="px-5 py-2 text-xs font-bold bg-taxi hover:bg-taxi-hover text-slate-950 rounded-lg shadow transition-all disabled:opacity-50 flex items-center gap-1.5"
                >
                  {savingInfo ? (
                    <>
                      <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      <span>Saving...</span>
                    </>
                  ) : (
                    <span>Save Changes</span>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
