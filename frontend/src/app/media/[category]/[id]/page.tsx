"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import {
  Star,
  Play,
  Bookmark,
  Check,
  Eye,
  EyeOff,
  AlertTriangle,
  MessageSquare,
  Clock,
  Calendar,
  Send,
  Loader2,
  Tv,
  Film,
  Sparkles,
  ExternalLink
} from "lucide-react";
import { api } from "@/lib/api";
import { MediaItem, CommunityHubResponse, Review, DiscussionThread } from "@/lib/types";
import { TrailerModal } from "@/components/TrailerModal";
import { AspectBars } from "@/components/AspectBars";
import { EpisodeCurveChart } from "@/components/EpisodeCurveChart";
import { toast } from "@/components/ToastProvider";

function buildProviderWatchUrl(
  providerName: string,
  title: string,
  fallbackLink?: string | null
): string {
  const encodedTitle = encodeURIComponent((title || "").trim());
  const pLower = (providerName || "").toLowerCase().trim();

  if (pLower.includes("netflix")) {
    return `https://www.netflix.com/search?q=${encodedTitle}`;
  } else if (pLower.includes("prime") || pLower.includes("amazon")) {
    return `https://www.primevideo.com/search/ref=atv_nb_sr?phrase=${encodedTitle}`;
  } else if (pLower.includes("hotstar") || pLower.includes("disney")) {
    return `https://www.hotstar.com/in/explore?search_query=${encodedTitle}`;
  } else if (pLower.includes("jiocinema") || pLower.includes("jio cinema")) {
    return `https://www.jiocinema.com/search/${encodedTitle}`;
  } else if (pLower.includes("crunchyroll")) {
    return `https://www.crunchyroll.com/search?q=${encodedTitle}`;
  } else if (pLower.includes("apple")) {
    return `https://tv.apple.com/in/search?term=${encodedTitle}`;
  } else if (pLower.includes("sonyliv") || pLower.includes("sony")) {
    return `https://www.sonyliv.com/search/${encodedTitle}`;
  } else if (pLower.includes("zee5") || pLower.includes("zee")) {
    return `https://www.zee5.com/search?q=${encodedTitle}`;
  } else if (pLower.includes("youtube")) {
    return `https://www.youtube.com/results?search_query=${encodedTitle}`;
  } else if (fallbackLink && fallbackLink.startsWith("http")) {
    return fallbackLink;
  } else {
    return `https://www.justwatch.com/in/search?q=${encodedTitle}`;
  }
}

export default function MediaDetailPage() {
  const params = useParams();
  const category = params.category as string;
  const id = params.id as string;

  const [media, setMedia] = useState<MediaItem | null>(null);
  const [hub, setHub] = useState<CommunityHubResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [showTrailer, setShowTrailer] = useState(false);
  const [isWatchlisted, setIsWatchlisted] = useState(false);
  const [posterError, setPosterError] = useState(false);

  // Episode Progress Filter
  const [maxEpisodeFilter, setMaxEpisodeFilter] = useState<string>("");

  // Review form state
  const [reviewRating, setReviewRating] = useState<number>(9);
  const [reviewText, setReviewText] = useState("");
  const [submittingReview, setSubmittingReview] = useState(false);
  const [tasteNotice, setTasteNotice] = useState(false);

  // Discussion form state
  const [discTitle, setDiscTitle] = useState("");
  const [discContent, setDiscContent] = useState("");
  const [discEpisode, setDiscEpisode] = useState("S01E01");
  const [submittingDisc, setSubmittingDisc] = useState(false);

  // Spoiler unveil tracking (ids of revealed spoilers)
  const [revealedSpoilers, setRevealedSpoilers] = useState<Set<string>>(new Set());

  useEffect(() => {
    loadData();
  }, [category, id, maxEpisodeFilter]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [mediaData, hubData] = await Promise.all([
        api.getMediaDetail(category, id),
        api.getCommunityHub(id, maxEpisodeFilter || undefined)
      ]);
      setMedia(mediaData);
      setHub(hubData);
    } catch (err: any) {
      console.error("Error loading detail:", err);
    } finally {
      setLoading(false);
    }
  };

  const toggleWatchlist = async () => {
    if (!media) return;
    try {
      if (isWatchlisted) {
        await api.removeFromWatchlist(media.id);
        setIsWatchlisted(false);
        toast.info(`Removed "${media.title}" from watchlist.`);
      } else {
        await api.addToWatchlist(media.id, "want_to_watch");
        setIsWatchlisted(true);
        toast.success(`Saved "${media.title}" to your watchlist!`);
      }
    } catch (err: any) {
      toast.info(err.message || "Sign in or click 1-Click Demo Ride to save to your watchlist");
    }
  };

  const handleReviewSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!reviewText.trim() || !media) return;

    try {
      setSubmittingReview(true);
      const res = await api.createReview(media.id, reviewRating, reviewText);
      if (res.dynamic_taste_updated) {
        setTasteNotice(true);
        setTimeout(() => setTasteNotice(false), 5000);
      }
      setReviewText("");
      toast.success("Review submitted! AI sentiment analysis complete.");
      // Reload hub
      const updatedHub = await api.getCommunityHub(media.id, maxEpisodeFilter || undefined);
      setHub(updatedHub);
    } catch (err: any) {
      toast.error("Failed to submit review: " + err.message);
    } finally {
      setSubmittingReview(false);
    }
  };

  const handleDiscussionSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!discTitle.trim() || !discContent.trim() || !media) return;

    try {
      setSubmittingDisc(true);
      await api.createDiscussion(media.id, {
        title: discTitle,
        content: discContent,
        season_episode: discEpisode
      });
      setDiscTitle("");
      setDiscContent("");
      toast.success("Discussion thread posted!");
      // Reload hub
      const updatedHub = await api.getCommunityHub(media.id, maxEpisodeFilter || undefined);
      setHub(updatedHub);
    } catch (err: any) {
      toast.error("Failed to post discussion: " + err.message);
    } finally {
      setSubmittingDisc(false);
    }
  };

  const toggleReveal = (commentId: string) => {
    const next = new Set(revealedSpoilers);
    if (next.has(commentId)) {
      next.delete(commentId);
    } else {
      next.add(commentId);
    }
    setRevealedSpoilers(next);
  };

  if (loading || !media) {
    return (
      <div className="min-h-[60vh] flex flex-col items-center justify-center text-slate-400 gap-3">
        <Loader2 className="w-8 h-8 animate-spin text-taxi" />
        <span className="text-xs">Navigating media details & episode curve...</span>
      </div>
    );
  }

  const posterUrl = media.poster_path
    ? (media.poster_path.startsWith("http")
        ? media.poster_path
        : `https://image.tmdb.org/t/p/w500${media.poster_path}`)
    : null;

  const backdropUrl = media.backdrop_path
    ? (media.backdrop_path.startsWith("http")
        ? media.backdrop_path
        : `https://image.tmdb.org/t/p/original${media.backdrop_path}`)
    : null;

  // Aggregate aggregate aspect scores from reviews or fallback
  const aspectTotals = hub?.reviews?.length
    ? hub.reviews.reduce(
        (acc, r) => ({
          story: acc.story + r.aspect_sentiments.story,
          acting: acc.acting + r.aspect_sentiments.acting,
          cinematography: acc.cinematography + r.aspect_sentiments.cinematography,
          pacing: acc.pacing + r.aspect_sentiments.pacing
        }),
        { story: 0, acting: 0, cinematography: 0, pacing: 0 }
      )
    : null;

  const avgAspects = aspectTotals && hub?.reviews?.length
    ? {
        story: aspectTotals.story / hub.reviews.length,
        acting: aspectTotals.acting / hub.reviews.length,
        cinematography: aspectTotals.cinematography / hub.reviews.length,
        pacing: aspectTotals.pacing / hub.reviews.length
      }
    : {
        story: 0.88,
        acting: 0.82,
        cinematography: 0.94,
        pacing: 0.78
      };

  return (
    <div className="space-y-12 pb-20 animate-fade-in">
      
      {/* Hero Backdrop Banner */}
      <div className="relative w-full h-[380px] sm:h-[460px] overflow-hidden bg-slate-950">
        {backdropUrl && (
          <img
            src={backdropUrl}
            alt={media.title}
            className="w-full h-full object-cover opacity-35 filter blur-[1px] scale-105"
          />
        )}
        <div className="absolute inset-0 bg-gradient-to-t from-matinee via-matinee/60 to-transparent dark:from-midnight dark:via-midnight/60 dark:to-transparent" />

        {/* Hero Content Overlay */}
        <div className="absolute bottom-0 inset-x-0 max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pb-8 flex flex-col sm:flex-row items-end sm:items-center gap-6">
          
          {/* Floating Poster */}
          <div className="w-28 sm:w-44 aspect-[2/3] rounded-2xl overflow-hidden shadow-2xl border-2 border-white/20 dark:border-midnight-border shrink-0 bg-slate-900 hidden xs:block">
            {posterUrl && !posterError ? (
              <img
                src={posterUrl}
                alt={media.title}
                className="w-full h-full object-cover"
                onError={() => setPosterError(true)}
              />
            ) : (
              <div className="w-full h-full flex flex-col items-center justify-center p-4 text-center bg-gradient-to-br from-slate-900 via-slate-950 to-black text-slate-300">
                <Film className="w-10 h-10 text-taxi mb-2" />
                <span className="text-xs font-bold text-white line-clamp-2">{media.title}</span>
              </div>
            )}
          </div>

          {/* Titles & Meta */}
          <div className="flex-1 space-y-2.5 text-slate-900 dark:text-white">
            <div className="flex flex-wrap items-center gap-2">
              <span className="px-2.5 py-0.5 rounded-md text-xs font-black uppercase tracking-wider bg-taxi text-slate-950">
                {media.media_type}
              </span>
              {media.genres?.map((g, i) => (
                <span
                  key={i}
                  className="px-2.5 py-0.5 rounded-md text-xs font-semibold bg-white/60 dark:bg-midnight-card/80 border border-matinee-border dark:border-midnight-border"
                >
                  {g}
                </span>
              ))}
            </div>

            <h1 className="font-serif text-2xl sm:text-4xl lg:text-5xl font-bold tracking-tight leading-tight">
              {media.title}
            </h1>

            <div className="flex flex-wrap items-center gap-4 text-xs font-semibold text-slate-600 dark:text-slate-300">
              <span className="flex items-center gap-1 text-amber-500 font-bold">
                <Star className="w-4 h-4 fill-amber-500" />
                {media.vote_average ? media.vote_average.toFixed(1) : "N/A"} / 10
              </span>
              {media.runtime_minutes && (
                <span className="flex items-center gap-1">
                  <Clock className="w-3.5 h-3.5" />
                  {media.runtime_minutes} mins {media.media_type !== "movie" && "/ episode"}
                </span>
              )}
              {media.release_date && (
                <span className="flex items-center gap-1">
                  <Calendar className="w-3.5 h-3.5" />
                  {media.release_date.split("-")[0]}
                </span>
              )}
            </div>

            {/* Actions */}
            <div className="flex flex-wrap items-center gap-3 pt-2">
              {media.trailer_youtube_key && (
                <button
                  onClick={() => setShowTrailer(true)}
                  className="flex items-center gap-2 px-4 py-2 bg-cinema hover:bg-cinema-hover text-white font-bold text-xs rounded-xl shadow-lg cinema-glow transition-all active:scale-95"
                >
                  <Play className="w-4 h-4 fill-white" />
                  Watch Trailer
                </button>
              )}

              <button
                onClick={toggleWatchlist}
                className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold border transition-all active:scale-95 ${
                  isWatchlisted
                    ? "bg-emerald-500 text-white border-emerald-500"
                    : "bg-white dark:bg-midnight-elevated text-slate-900 dark:text-white border-matinee-border dark:border-midnight-border hover:border-taxi"
                }`}
              >
                {isWatchlisted ? (
                  <>
                    <Check className="w-4 h-4" />
                    In Watchlist
                  </>
                ) : (
                  <>
                    <Bookmark className="w-4 h-4 text-taxi" />
                    Add to Watchlist
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Grid: Overview, Aspect Sentiment & Episode Curve */}
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left 2 Cols: Synopsis, Seasons, Episode Curve Chart */}
        <div className="lg:col-span-2 space-y-8">
          
          {/* Synopsis */}
          <div className="space-y-2">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400">
              Synopsis
            </h3>
            <p className="text-sm sm:text-base text-slate-700 dark:text-slate-300 leading-relaxed">
              {media.overview}
            </p>
          </div>

          {/* Cast */}
          {media.cast && media.cast.length > 0 && (
            <div className="space-y-3">
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400">
                Top Cast & Performers
              </h3>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                {media.cast.slice(0, 6).map((c, i) => (
                  <div
                    key={i}
                    className="p-2.5 rounded-xl bg-white dark:bg-midnight-card border border-matinee-border dark:border-midnight-border flex items-center gap-2.5"
                  >
                    <div className="w-8 h-8 rounded-full bg-slate-200 dark:bg-midnight-elevated overflow-hidden shrink-0 flex items-center justify-center font-bold text-xs text-slate-500">
                      {c.name[0]}
                    </div>
                    <div className="truncate">
                      <div className="text-xs font-bold text-slate-900 dark:text-white truncate">
                        {c.name}
                      </div>
                      {c.character && (
                        <div className="text-[10px] text-slate-400 truncate">
                          as {c.character}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Interactive Episode Rating & Sentiment Curve Chart */}
          {media.media_type !== "movie" && hub?.episode_curve && (
            <div className="space-y-3">
              <EpisodeCurveChart data={hub.episode_curve} />
            </div>
          )}

          {/* Episode Progress Gate Filter */}
          {media.media_type !== "movie" && (
            <div className="p-4 rounded-xl bg-slate-100 dark:bg-midnight-card border border-matinee-border dark:border-midnight-border flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-taxi shrink-0" />
                <div>
                  <span className="text-xs font-bold text-slate-900 dark:text-white">
                    AI Spoiler Shield & Episode Gate
                  </span>
                  <p className="text-[11px] text-slate-500 dark:text-slate-400">
                    Filter discussion threads beyond your current episode watch progress.
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-2">
                <span className="text-xs font-semibold text-slate-500 shrink-0">Watched to:</span>
                <select
                  value={maxEpisodeFilter}
                  onChange={(e) => setMaxEpisodeFilter(e.target.value)}
                  className="px-3 py-1.5 rounded-lg text-xs font-bold bg-white dark:bg-midnight-elevated border border-matinee-border dark:border-midnight-border text-slate-900 dark:text-white focus:outline-none focus:border-taxi"
                >
                  <option value="">Show All (No Gate)</option>
                  <option value="S01E02">Season 1, Ep 2 (S01E02)</option>
                  <option value="S01E04">Season 1, Ep 4 (S01E04)</option>
                  <option value="S01E08">Season 1, Ep 8 (S01E08)</option>
                  <option value="S02E01">Season 2, Ep 1 (S02E01)</option>
                </select>
              </div>
            </div>
          )}

          {/* Episode-Tagged Discussions */}
          <div className="space-y-4 pt-4 border-t border-matinee-border dark:border-midnight-border">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <MessageSquare className="w-4 h-4 text-taxi" />
                Episode Discussions ({hub?.discussions?.length || 0})
              </h3>
            </div>

            {/* Post Discussion Form */}
            <form onSubmit={handleDiscussionSubmit} className="p-4 rounded-xl bg-white dark:bg-midnight-card border border-matinee-border dark:border-midnight-border space-y-3">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">
                Start an Episode Discussion Thread
              </h4>
              <div className="grid grid-cols-1 sm:grid-cols-4 gap-2">
                <input
                  type="text"
                  required
                  value={discTitle}
                  onChange={(e) => setDiscTitle(e.target.value)}
                  placeholder="Thread topic or theory..."
                  className="sm:col-span-3 px-3 py-2 text-xs rounded-lg border border-matinee-border dark:border-midnight-border bg-slate-50 dark:bg-midnight-elevated text-slate-900 dark:text-white focus:outline-none focus:border-taxi"
                />
                <input
                  type="text"
                  value={discEpisode}
                  onChange={(e) => setDiscEpisode(e.target.value)}
                  placeholder="e.g. S01E04"
                  className="px-3 py-2 text-xs rounded-lg border border-matinee-border dark:border-midnight-border bg-slate-50 dark:bg-midnight-elevated text-slate-900 dark:text-white focus:outline-none focus:border-taxi text-center font-bold"
                />
              </div>
              <textarea
                rows={2}
                required
                value={discContent}
                onChange={(e) => setDiscContent(e.target.value)}
                placeholder="Share your thoughts on this episode (AI will auto-shield spoilers)..."
                className="w-full px-3 py-2 text-xs rounded-lg border border-matinee-border dark:border-midnight-border bg-slate-50 dark:bg-midnight-elevated text-slate-900 dark:text-white focus:outline-none focus:border-taxi"
              />
              <div className="flex justify-end">
                <button
                  type="submit"
                  disabled={submittingDisc}
                  className="flex items-center gap-1.5 px-4 py-1.5 bg-taxi hover:bg-taxi-hover text-slate-950 font-bold text-xs rounded-lg transition-all active:scale-95 disabled:opacity-50"
                >
                  <Send className="w-3 h-3" />
                  {submittingDisc ? "Posting..." : "Post Thread"}
                </button>
              </div>
            </form>

            {/* Discussion Threads List */}
            <div className="space-y-3">
              {hub?.discussions?.map((disc) => {
                const isRevealed = revealedSpoilers.has(disc.id);
                const shouldBlur = disc.is_spoiler && !isRevealed;

                return (
                  <div
                    key={disc.id}
                    className="p-4 rounded-xl bg-white dark:bg-midnight-card border border-matinee-border dark:border-midnight-border space-y-2 relative overflow-hidden"
                  >
                    {/* Top Meta */}
                    <div className="flex items-center justify-between text-xs">
                      <div className="flex items-center gap-2">
                        <span className="font-extrabold px-2 py-0.5 rounded bg-taxi text-slate-950 text-[10px]">
                          {disc.season_episode || "GENERAL"}
                        </span>
                        <span className="font-bold text-slate-900 dark:text-white">
                          {disc.user_name}
                        </span>
                        {disc.gated_warning && (
                          <span className="text-[10px] text-amber-500 font-semibold flex items-center gap-1">
                            <AlertTriangle className="w-3 h-3" />
                            {disc.gated_warning}
                          </span>
                        )}
                      </div>

                      {disc.is_spoiler && (
                        <button
                          onClick={() => toggleReveal(disc.id)}
                          className="flex items-center gap-1 text-[11px] font-bold text-cinema hover:underline"
                        >
                          {isRevealed ? <EyeOff className="w-3 h-3" /> : <Eye className="w-3 h-3" />}
                          {isRevealed ? "Hide Spoiler" : "Reveal Spoiler"}
                        </button>
                      )}
                    </div>

                    <h4 className="font-bold text-sm text-slate-900 dark:text-white">
                      {disc.title}
                    </h4>

                    {/* Content (with blur protection) */}
                    <p
                      className={`text-xs text-slate-600 dark:text-slate-300 leading-relaxed transition-all ${
                        shouldBlur
                          ? "filter blur-[6px] select-none opacity-60 cursor-pointer"
                          : ""
                      }`}
                      onClick={() => shouldBlur && toggleReveal(disc.id)}
                    >
                      {disc.content}
                    </p>

                    {shouldBlur && (
                      <div
                        onClick={() => toggleReveal(disc.id)}
                        className="cursor-pointer inline-flex items-center gap-1 px-2.5 py-1 rounded bg-cinema/15 text-cinema text-[10px] font-bold border border-cinema/30"
                      >
                        ⚠️ Spoiler Shield Active — Click to reveal
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Right Col: Aspect Breakdown & Reviews */}
        <div className="space-y-8">
          
          {/* Where to Watch (OTT Streaming Availability) */}
          <div className="p-5 rounded-2xl bg-white dark:bg-midnight-card border border-slate-200/80 dark:border-white/10 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Tv className="w-4 h-4 text-taxi" />
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-white">
                  Where to Watch
                </h3>
              </div>
              <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-slate-100 dark:bg-midnight-elevated text-slate-600 dark:text-slate-300 border border-slate-200/80 dark:border-white/10">
                {media.watch_providers?.country === "IN" ? "🇮🇳 Streaming in India" : `Stream in ${media.watch_providers?.country || "IN"}`}
              </span>
            </div>

            {media.watch_providers?.flatrate && media.watch_providers.flatrate.length > 0 ? (
              <div className="flex flex-wrap items-center gap-2.5">
                {media.watch_providers.flatrate.map((provider, i) => {
                  const watchUrl =
                    provider.watch_url ||
                    buildProviderWatchUrl(
                      provider.provider_name,
                      media.title,
                      media.watch_providers?.link
                    );

                  return (
                    <a
                      key={i}
                      href={watchUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="group/ott relative flex items-center gap-2.5 px-3 py-2 rounded-xl bg-slate-50 dark:bg-midnight-elevated border border-slate-200/80 dark:border-white/10 hover:border-taxi hover:bg-slate-100 dark:hover:bg-white/10 transition-all duration-200 shadow-sm hover:shadow-md hover:-translate-y-0.5"
                      title={`Watch "${media.title}" on ${provider.provider_name}`}
                    >
                      {provider.logo_url ? (
                        <img
                          src={provider.logo_url}
                          alt={provider.provider_name}
                          className="w-5 h-5 rounded-md object-cover shadow-sm group-hover/ott:scale-105 transition-transform shrink-0"
                        />
                      ) : (
                        <div className="w-5 h-5 rounded-md bg-taxi/20 text-taxi flex items-center justify-center font-bold text-[10px] shrink-0">
                          {provider.provider_name[0]}
                        </div>
                      )}
                      <div className="flex flex-col min-w-0">
                        <span className="text-xs font-semibold text-slate-900 dark:text-white group-hover/ott:text-taxi transition-colors truncate">
                          {provider.provider_name}
                        </span>
                        <span className="text-[9px] font-medium text-slate-400 group-hover/ott:text-taxi transition-colors flex items-center gap-0.5">
                          <span>Watch now</span>
                          <ExternalLink className="w-2.5 h-2.5" />
                        </span>
                      </div>
                    </a>
                  );
                })}
              </div>
            ) : (
              <div className="space-y-3 py-1">
                <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                  Direct flatrate streaming has not been indexed yet for this title.
                </p>
                <a
                  href={`https://www.justwatch.com/in/search?q=${encodeURIComponent(media.title.trim())}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-taxi hover:bg-taxi-hover text-slate-950 font-bold text-xs shadow transition-all active:scale-95"
                >
                  <span>Find Streaming Options</span>
                  <ExternalLink className="w-3.5 h-3.5" />
                </a>
              </div>
            )}

            {media.watch_providers?.link && media.watch_providers.flatrate && media.watch_providers.flatrate.length > 0 && (
              <div className="pt-2.5 border-t border-slate-200/80 dark:border-white/10 flex items-center justify-between text-[11px]">
                <span className="text-slate-400">
                  Powered by JustWatch & TMDB
                </span>
                <a
                  href={media.watch_providers.link}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 font-semibold text-slate-500 hover:text-taxi dark:text-slate-400 dark:hover:text-taxi transition-colors"
                >
                  <span>All providers</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              </div>
            )}
          </div>

          {/* Aspect Sentiment Bars */}
          <AspectBars aspects={avgAspects} />

          {/* Dynamic Taste Update Alert */}
          {tasteNotice && (
            <div className="p-3.5 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-600 dark:text-emerald-400 text-xs flex items-center gap-2 animate-bounce">
              <Sparkles className="w-4 h-4 text-emerald-500 shrink-0" />
              <span>
                <strong>Dynamic Taste Learning:</strong> Your 384-dim taste vector shifted toward {media.title}!
              </span>
            </div>
          )}

          {/* Write a Review Card */}
          <form
            onSubmit={handleReviewSubmit}
            className="p-4 rounded-xl bg-white dark:bg-midnight-card border border-matinee-border dark:border-midnight-border space-y-3"
          >
            <h3 className="font-bold text-sm text-slate-900 dark:text-white">
              Write an Aspect Review
            </h3>

            {/* Rating Selector */}
            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-500 font-semibold">Score:</span>
              <div className="flex items-center gap-1">
                {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((star) => (
                  <button
                    key={star}
                    type="button"
                    onClick={() => setReviewRating(star)}
                    className={`text-xs p-1 rounded font-bold transition-all ${
                      reviewRating >= star
                        ? "text-amber-500 bg-amber-500/10"
                        : "text-slate-400 hover:text-slate-600"
                    }`}
                  >
                    ★
                  </button>
                ))}
              </div>
              <span className="text-xs font-bold text-amber-500">{reviewRating}/10</span>
            </div>

            <textarea
              rows={3}
              required
              value={reviewText}
              onChange={(e) => setReviewText(e.target.value)}
              placeholder="Break down the story, acting, animation, and pacing..."
              className="w-full px-3 py-2 text-xs rounded-lg border border-matinee-border dark:border-midnight-border bg-slate-50 dark:bg-midnight-elevated text-slate-900 dark:text-white focus:outline-none focus:border-taxi"
            />

            <button
              type="submit"
              disabled={submittingReview}
              className="w-full py-2 bg-taxi hover:bg-taxi-hover text-slate-950 font-bold text-xs rounded-lg transition-all active:scale-95 disabled:opacity-50"
            >
              {submittingReview ? "Analyzing Aspect Sentiment..." : "Submit Review"}
            </button>
          </form>

          {/* Existing Community Reviews */}
          <div className="space-y-3">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400">
              Rider Reviews ({hub?.reviews?.length || 0})
            </h3>

            {hub?.reviews?.map((r) => {
              const isRevealed = revealedSpoilers.has(r.id);
              const shouldBlur = r.is_spoiler && !isRevealed;

              return (
                <div
                  key={r.id}
                  className="p-3.5 rounded-xl bg-white dark:bg-midnight-card border border-matinee-border dark:border-midnight-border space-y-2"
                >
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold text-slate-900 dark:text-white">
                      {r.user_name}
                    </span>
                    <span className="flex items-center gap-1 font-bold text-amber-500">
                      ★ {r.rating} / 10
                    </span>
                  </div>

                  <p
                    className={`text-xs text-slate-600 dark:text-slate-300 leading-relaxed ${
                      shouldBlur ? "filter blur-[6px] select-none opacity-60" : ""
                    }`}
                    onClick={() => shouldBlur && toggleReveal(r.id)}
                  >
                    {r.review_text}
                  </p>

                  {r.is_spoiler && (
                    <button
                      onClick={() => toggleReveal(r.id)}
                      className="text-[10px] font-bold text-cinema hover:underline flex items-center gap-1"
                    >
                      {isRevealed ? "Hide Spoiler" : "⚠️ Spoiler Detected — Click to unveil"}
                    </button>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Trailer Modal */}
      {showTrailer && media.trailer_youtube_key && (
        <TrailerModal
          youtubeKey={media.trailer_youtube_key}
          title={media.title}
          onClose={() => setShowTrailer(false)}
        />
      )}
    </div>
  );
}
