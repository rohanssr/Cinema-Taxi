"use client";

import { useEffect, useState, useRef, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import {
  Search,
  ArrowRight,
  Loader2,
  ChevronLeft,
  ChevronRight
} from "lucide-react";
import { MediaCard } from "@/components/MediaCard";
import { api } from "@/lib/api";
import { MediaItem, FeedResponse, MediaCategory } from "@/lib/types";
import { toast } from "@/components/ToastProvider";

const QUICK_VIBES = [
  "Psychological Thriller",
  "Cyberpunk Noir",
  "Studio Ghibli Comfort",
  "Time Loop Sci-Fi",
  "Delhi Crime Drama",
  "Dark Satirical Comedy"
];

const FALLBACK_BACKDROP =
  "https://images.unsplash.com/photo-1536440136628-849c177e76a1?auto=format&fit=crop&w=2000&q=80";

interface CarouselRowProps {
  tracker: string;
  title: string;
  subtitle: string;
  items: MediaItem[];
}

function CarouselRow({ tracker, title, subtitle, items }: CarouselRowProps) {
  const rowRef = useRef<HTMLDivElement>(null);
  const [canScrollLeft, setCanScrollLeft] = useState(false);
  const [canScrollRight, setCanScrollRight] = useState(true);

  const checkScroll = () => {
    if (!rowRef.current) return;
    const { scrollLeft, scrollWidth, clientWidth } = rowRef.current;
    setCanScrollLeft(scrollLeft > 10);
    setCanScrollRight(scrollLeft < scrollWidth - clientWidth - 10);
  };

  useEffect(() => {
    checkScroll();
  }, [items]);

  const scroll = (direction: "left" | "right") => {
    if (!rowRef.current) return;
    const scrollAmount = rowRef.current.clientWidth * 0.75;
    rowRef.current.scrollBy({
      left: direction === "left" ? -scrollAmount : scrollAmount,
      behavior: "smooth",
    });
    setTimeout(checkScroll, 350);
  };

  if (!items || items.length === 0) return null;

  return (
    <section className="space-y-3.5 relative group/carousel">
      {/* Row Header */}
      <div className="flex items-end justify-between border-b border-slate-200/80 dark:border-white/10 pb-2.5">
        <div>
          <span className="text-[10px] sm:text-[11px] font-semibold tracking-widest uppercase text-taxi block">
            {tracker}
          </span>
          <h3 className="font-serif text-xl sm:text-2xl font-bold text-slate-900 dark:text-white tracking-tight mt-0.5">
            {title}
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            {subtitle}
          </p>
        </div>

        {/* Carousel Arrow Controls */}
        <div className="flex items-center gap-1.5">
          <button
            onClick={() => scroll("left")}
            disabled={!canScrollLeft}
            aria-label={`Scroll ${title} left`}
            className="p-2 rounded-full border border-slate-200 dark:border-white/15 bg-white/80 dark:bg-black/50 backdrop-blur-md text-slate-700 dark:text-white hover:bg-slate-100 dark:hover:bg-white/20 transition-all disabled:opacity-20 disabled:cursor-not-allowed shadow-sm"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <button
            onClick={() => scroll("right")}
            disabled={!canScrollRight}
            aria-label={`Scroll ${title} right`}
            className="p-2 rounded-full border border-slate-200 dark:border-white/15 bg-white/80 dark:bg-black/50 backdrop-blur-md text-slate-700 dark:text-white hover:bg-slate-100 dark:hover:bg-white/20 transition-all disabled:opacity-20 disabled:cursor-not-allowed shadow-sm"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Horizontal Carousel Track */}
      <div
        ref={rowRef}
        onScroll={checkScroll}
        className="flex items-stretch gap-4 sm:gap-5 overflow-x-auto scrollbar-none scroll-smooth pb-3 pt-1 -mx-4 px-4 sm:-mx-6 sm:px-6 lg:-mx-8 lg:px-8"
      >
        {items.map((item) => (
          <div key={item.id} className="w-[155px] sm:w-[185px] md:w-[205px] flex-shrink-0">
            <MediaCard item={item} />
          </div>
        ))}
      </div>
    </section>
  );
}

function HomeContent() {
  const searchParams = useSearchParams();
  const category = (searchParams.get("category") as MediaCategory) || "all";

  const [feed, setFeed] = useState<FeedResponse | null>(null);
  const [loadingFeed, setLoadingFeed] = useState(true);
  const [newReleases, setNewReleases] = useState<MediaItem[] | null>(null);
  const [newReleasesFilter, setNewReleasesFilter] = useState<"all" | "movie" | "series" | "anime">("all");

  // Mood Search state
  const [moodQuery, setMoodQuery] = useState("");
  const [searchResults, setSearchResults] = useState<MediaItem[] | null>(null);
  const [searching, setSearching] = useState(false);

  useEffect(() => {
    loadFeed(category);
  }, [category]);

  const loadFeed = async (cat: MediaCategory) => {
    try {
      setLoadingFeed(true);
      if (cat === "new-releases") {
        const [nrData, feedData] = await Promise.all([
          api.getNewReleases(42).catch(() => ({ count: 0, items: [] })),
          api.getFeed("new-releases", 18).catch(() => null)
        ]);
        if (nrData?.items && nrData.items.length > 0) {
          setNewReleases(nrData.items);
        } else if (feedData?.rows?.trending) {
          setNewReleases(feedData.rows.trending);
        }
        if (feedData) setFeed(feedData);
      } else {
        const data = await api.getFeed(cat, 18);
        setFeed(data);
        setNewReleases(null);
      }
    } catch (err: any) {
      console.error("Feed error:", err);
    } finally {
      setLoadingFeed(false);
    }
  };

  const handleMoodSearch = async (e?: React.FormEvent, customQuery?: string) => {
    if (e) e.preventDefault();
    const q = customQuery || moodQuery;
    if (!q.trim()) return;

    try {
      setSearching(true);
      if (customQuery) setMoodQuery(customQuery);
      const res = await api.moodSearch(q, category);
      setSearchResults(res.results);
      
      // Scroll to results
      const resultsEl = document.getElementById("search-results");
      if (resultsEl) resultsEl.scrollIntoView({ behavior: "smooth" });
    } catch (err: any) {
      toast.error("Mood Search failed: " + err.message);
    } finally {
      setSearching(false);
    }
  };

  const clearSearch = () => {
    setSearchResults(null);
    setMoodQuery("");
  };

  // Derive high-resolution backdrop from top featured item
  const topFeatured =
    (category === "new-releases" && newReleases?.[0]) ||
    feed?.rows?.picked_for_you?.[0] ||
    feed?.rows?.trending?.[0];
  const backdropUrl = topFeatured?.backdrop_path
    ? topFeatured.backdrop_path.startsWith("http")
      ? topFeatured.backdrop_path
      : `https://image.tmdb.org/t/p/original${topFeatured.backdrop_path}`
    : FALLBACK_BACKDROP;

  const activeNewReleases =
    newReleases && newReleases.length > 0
      ? newReleases
      : feed?.rows?.picked_for_you || feed?.rows?.trending || [];

  const filteredNewReleases = activeNewReleases.filter((item) => {
    if (newReleasesFilter === "all") return true;
    return item.media_type === newReleasesFilter || item.category === newReleasesFilter;
  });

  // Derive category slices if not provided directly
  const trendingMovies =
    feed?.rows?.trending_movies ||
    feed?.rows?.trending?.filter((i) => i.media_type === "movie") ||
    [];

  const trendingSeries =
    feed?.rows?.trending_series ||
    feed?.rows?.trending?.filter((i) => i.media_type === "series") ||
    [];

  const trendingAnime =
    feed?.rows?.trending_anime ||
    feed?.rows?.trending?.filter((i) => i.media_type === "anime") ||
    [];

  return (
    <div className="space-y-12 pb-20">
      
      {/* Full-Bleed Cinematic Backdrop Hero */}
      <section className="relative -mt-14 pt-28 pb-14 px-4 sm:px-6 lg:px-8 overflow-hidden border-b border-slate-200/80 dark:border-white/10">
        
        {/* Ambient Cinema Backdrop Image with multi-stop masks */}
        <div className="absolute inset-0 pointer-events-none z-0 overflow-hidden">
          <img
            src={backdropUrl}
            alt="Cinematic backdrop"
            className="w-full h-full object-cover object-center opacity-30 dark:opacity-20 filter blur-[0.5px] scale-105 transition-opacity duration-1000"
            onError={(e) => {
              if (e.currentTarget.src !== FALLBACK_BACKDROP) {
                e.currentTarget.src = FALLBACK_BACKDROP;
              }
            }}
          />
          {/* Multi-stop linear and radial gradients ensuring 100% legibility */}
          <div className="absolute inset-0 bg-gradient-to-t from-matinee via-matinee/90 to-matinee/40 dark:from-[#0D0F12] dark:via-[#0D0F12]/85 dark:to-[#0D0F12]/30" />
          <div className="absolute inset-0 bg-gradient-to-b from-matinee/40 via-transparent to-matinee dark:from-[#0D0F12]/40 dark:via-transparent dark:to-[#0D0F12]" />
          {/* 35mm film grain overlay */}
          <div className="absolute inset-0 film-grain pointer-events-none opacity-60" />
        </div>

        {/* Hero Content */}
        <div className="relative z-10 max-w-6xl mx-auto">
          <div className="flex flex-col items-center text-center mx-auto max-w-4xl space-y-4">
            
            {/* Human Curated Badge */}
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-slate-900/40 dark:bg-white/[0.06] backdrop-blur-md border border-slate-200/50 dark:border-white/10 text-[11px] font-semibold text-slate-700 dark:text-slate-300 shadow-sm">
              <span className="w-1.5 h-1.5 rounded-full bg-taxi animate-pulse" />
              <span>Curated around your mood and watch history</span>
            </div>

            {/* Editorial Serif Display Headline */}
            <h1 className="font-serif text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-slate-900 dark:text-white leading-[1.08]">
              What are you <span className="italic font-normal text-taxi">watching</span> tonight?
            </h1>

            <p className="text-sm sm:text-base text-slate-600 dark:text-slate-300 leading-relaxed max-w-2xl">
              Describe your mood, atmospheric vibe, or plot twist cravings. Cinema Taxi navigates cinema, prestige series, and anime for you.
            </p>

            {/* Translucent Glass Search Dock */}
            <form
              id="mood-search"
              onSubmit={(e) => handleMoodSearch(e)}
              className="pt-2 w-full max-w-3xl mx-auto"
            >
              <div className="flex items-center gap-2 p-2 rounded-2xl backdrop-blur-xl bg-white/70 dark:bg-white/[0.06] border border-slate-200 dark:border-white/15 shadow-2xl focus-within:border-taxi/70 dark:focus-within:border-taxi/70 transition-all text-left">
                <Search className="w-4 h-4 text-slate-400 dark:text-slate-400 ml-2.5 shrink-0" />
                <input
                  type="text"
                  value={moodQuery}
                  onChange={(e) => setMoodQuery(e.target.value)}
                  placeholder="e.g. moody neo-noir thrillers with rainy neon streets and existential anti-heroes..."
                  className="w-full bg-transparent px-2 py-1.5 text-sm sm:text-base text-slate-900 dark:text-white placeholder-slate-400 dark:placeholder-slate-500 focus:outline-none"
                />
                <button
                  type="submit"
                  disabled={searching}
                  className="px-5 py-2.5 bg-taxi hover:bg-taxi-hover text-slate-950 font-bold text-xs rounded-xl shadow-lg transition-all active:scale-95 disabled:opacity-50 shrink-0 flex items-center gap-1.5"
                >
                  {searching ? (
                    <>
                      <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      <span>Finding...</span>
                    </>
                  ) : (
                    <>
                      <span>Hail Watch</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </>
                  )}
                </button>
              </div>
            </form>

            {/* Quick Vibe Text Links */}
            <div className="flex flex-wrap items-center justify-center gap-x-2 gap-y-1 text-xs text-slate-500 dark:text-slate-400 pt-1">
              <span className="font-medium text-slate-700 dark:text-slate-300">Try:</span>
              {QUICK_VIBES.map((vibe, idx) => (
                <span key={vibe} className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => handleMoodSearch(undefined, vibe)}
                    className="hover:text-slate-950 dark:hover:text-white underline-offset-4 hover:underline transition-colors"
                  >
                    {vibe}
                  </button>
                  {idx < QUICK_VIBES.length - 1 && (
                    <span className="text-slate-300 dark:text-white/20 select-none">·</span>
                  )}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Search Results Section (If active) */}
      {searchResults && (
        <section id="search-results" className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 space-y-4 animate-fade-in">
          <div className="flex items-center justify-between border-b border-slate-200/80 dark:border-white/10 pb-3">
            <div>
              <span className="text-[10px] sm:text-[11px] font-semibold tracking-widest uppercase text-taxi block">
                SEMANTIC MATCHES
              </span>
              <h2 className="font-serif text-xl sm:text-2xl font-bold text-slate-900 dark:text-white mt-0.5">
                Results for &ldquo;{moodQuery}&rdquo;
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                {searchResults.length} titles matched via vector similarity
              </p>
            </div>
            <button
              onClick={clearSearch}
              className="text-xs font-medium text-slate-500 hover:text-slate-900 dark:hover:text-white transition-colors"
            >
              Clear Search
            </button>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
            {searchResults.map((item) => (
              <MediaCard key={item.id} item={item} />
            ))}
          </div>
        </section>
      )}

      {/* Main Curated Streaming Rows */}
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
        
        {loadingFeed ? (
          <div className="py-24 flex flex-col items-center justify-center gap-3 text-slate-400">
            <Loader2 className="w-8 h-8 animate-spin text-taxi" />
            <span className="text-xs font-medium">Curating your cinematic feed...</span>
          </div>
        ) : (feed || (category === "new-releases" && filteredNewReleases.length > 0)) ? (
          <>
            {category === "new-releases" ? (
              <section className="space-y-6 animate-fade-in">
                {/* Crisp New Releases Header */}
                <div className="flex flex-col sm:flex-row sm:items-end justify-between border-b border-slate-200/80 dark:border-white/10 pb-4 gap-4">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 rounded-full bg-taxi animate-pulse" />
                      <span className="text-[10px] sm:text-[11px] font-bold tracking-widest uppercase text-taxi">
                        FRESH IN THEATERS &amp; STREAMING RIGHT NOW
                      </span>
                    </div>
                    <h2 className="font-serif text-2xl sm:text-3xl font-bold text-slate-900 dark:text-white">
                      New Releases
                    </h2>
                    <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400">
                      Fresh in theaters &amp; streaming right now across movies, series, and anime.
                    </p>
                  </div>

                  {/* Sub-filter pills: All, Movies, Series, Anime */}
                  <div className="flex items-center gap-1.5 p-1 rounded-lg bg-slate-100 dark:bg-white/[0.05] border border-slate-200/80 dark:border-white/10 self-start sm:self-auto">
                    {(["all", "movie", "series", "anime"] as const).map((sub) => {
                      const active = newReleasesFilter === sub;
                      const subLabels = {
                        all: "All Fresh",
                        movie: "Movies",
                        series: "Series",
                        anime: "Anime",
                      };
                      return (
                        <button
                          key={sub}
                          onClick={() => setNewReleasesFilter(sub)}
                          className={`px-3 py-1 text-xs font-medium rounded-md transition-all ${
                            active
                              ? "bg-white dark:bg-white/15 text-slate-950 dark:text-white font-semibold shadow-sm"
                              : "text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
                          }`}
                        >
                          {subLabels[sub]}
                        </button>
                      );
                    })}
                  </div>
                </div>

                {/* Responsive Media Grid */}
                {filteredNewReleases.length > 0 ? (
                  <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
                    {filteredNewReleases.map((item) => (
                      <MediaCard key={item.id} item={item} />
                    ))}
                  </div>
                ) : (
                  <div className="py-16 text-center text-slate-400 text-sm">
                    No new releases found in this category.
                  </div>
                )}
              </section>
            ) : (
              <>
                {/* Carousel 1: Picked for Your Ride */}
                <CarouselRow
                  tracker="CURATED FOR YOUR RIDE"
                  title="Picked for Your Ride"
                  subtitle="Curated around your mood, taste profile, and watch history."
                  items={feed?.rows?.picked_for_you || []}
                />

                {/* Carousel 2: Trending Movies */}
                {(category === "all" || category === "movie") && trendingMovies.length > 0 && (
                  <CarouselRow
                    tracker="NOW TRENDING"
                    title="Trending Movies"
                    subtitle="High-engagement cinematic features passengers are watching across the globe."
                    items={trendingMovies}
                  />
                )}

                {/* Carousel 3: Must-Watch Series */}
                {(category === "all" || category === "series") && trendingSeries.length > 0 && (
                  <CarouselRow
                    tracker="BINGE-WORTHY"
                    title="Must-Watch Series"
                    subtitle="Gripping multi-episode sagas, crime dramas, and prestige television."
                    items={trendingSeries}
                  />
                )}

                {/* Carousel 4: Acclaimed Anime */}
                {(category === "all" || category === "anime") && trendingAnime.length > 0 && (
                  <CarouselRow
                    tracker="JAPANESE ANIMATION"
                    title="Acclaimed Anime"
                    subtitle="Celebrated feature films and series from premier animation studios."
                    items={trendingAnime}
                  />
                )}

                {/* Carousel 5: Cult Favorites & Hidden Gems */}
                {feed?.rows?.hidden_gems && feed.rows.hidden_gems.length > 0 && (
                  <CarouselRow
                    tracker="CRITICS' VAULT"
                    title="Cult Favorites & Hidden Gems"
                    subtitle="Critically celebrated masterpieces with high rating scores (≥ 8.2)."
                    items={feed.rows.hidden_gems}
                  />
                )}
              </>
            )}
          </>
        ) : (
          <div className="text-center py-16 text-slate-500 text-sm">
            Could not connect to backend service. Ensure backend is running at http://127.0.0.1:8000.
          </div>
        )}
      </div>
    </div>
  );
}

export default function HomePage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen py-24 flex flex-col items-center justify-center gap-3 text-slate-400">
          <Loader2 className="w-8 h-8 animate-spin text-taxi" />
          <span className="text-xs font-medium">Hailing Cinema Taxi feed...</span>
        </div>
      }
    >
      <HomeContent />
    </Suspense>
  );
}
