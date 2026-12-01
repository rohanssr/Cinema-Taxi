export type MediaCategory = "all" | "movie" | "series" | "anime" | "new-releases";

export interface CastMember {
  name: string;
  character?: string;
  profile_path?: string;
}

export interface EpisodeDetail {
  episode_number: number;
  name: string;
  overview?: string;
  vote_average?: number;
}

export interface SeasonDetail {
  season_number: number;
  episode_count: number;
  avg_rating?: number;
  episodes?: EpisodeDetail[];
}

export interface WatchProvider {
  provider_id?: number;
  provider_name: string;
  logo_path?: string;
  logo_url?: string;
  watch_url?: string;
}

export interface WatchProvidersInfo {
  country: string;
  link?: string;
  flatrate: WatchProvider[];
}

export interface MediaItem {
  id: string;
  tmdb_id: number;
  media_type: "movie" | "series" | "anime";
  category?: string;
  title: string;
  overview: string;
  genres: string[];
  release_date?: string;
  poster_path?: string;
  backdrop_path?: string;
  vote_average: number;
  vote_count?: number;
  runtime_minutes?: number;
  trailer_youtube_key?: string;
  cast?: CastMember[];
  seasons?: SeasonDetail[];
  watch_providers?: WatchProvidersInfo;
  match_percentage?: number;
  similarity_score?: number;
  overlap_keywords?: string[];
}

export interface UserProfile {
  id: string;
  email: string;
  name: string;
  username?: string;
  bio?: string;
  avatar_url?: string;
  is_demo: boolean;
  onboarding_completed: boolean;
  favorite_genres?: string[];
  mood_preferences?: string[];
  taste_vector?: number[];
  created_at?: string;
}

export interface UserReviewItem extends Review {
  media_title?: string;
  media_poster?: string;
  media_type?: string;
  media_year?: string;
}

export interface UserProfileFull extends UserProfile {
  watchlist: WatchlistItem[];
  watched_history: WatchlistItem[];
  reviews: UserReviewItem[];
  stats: {
    watchlist_count: number;
    watched_count: number;
    reviews_count: number;
  };
}

export interface WatchlistItem {
  id: string;
  user_id: string;
  media_id: string;
  status: "want_to_watch" | "watching" | "watched";
  progress_season: number;
  progress_episode: number;
  updated_at?: string;
  media?: MediaItem;
}

export interface AspectSentiments {
  story: number;
  acting: number;
  cinematography: number;
  pacing: number;
}

export interface Review {
  id: string;
  user_id: string;
  user_name: string;
  media_id: string;
  rating: number;
  review_text: string;
  is_spoiler: boolean;
  spoiler_confidence: number;
  flagged_keywords?: string[];
  aspect_sentiments: AspectSentiments;
  created_at: string;
}

export interface DiscussionThread {
  id: string;
  media_id: string;
  user_id: string;
  user_name: string;
  season_episode: string;
  title: string;
  content: string;
  parent_id?: string;
  is_spoiler: boolean;
  is_gated?: boolean;
  gated_warning?: string;
  sentiment_score: number;
  created_at: string;
}

export interface EpisodeCurvePoint {
  season_number: number;
  episode_number: number;
  episode_code: string;
  community_rating: number;
  sentiment_score: number;
  discussion_count: number;
}

export interface CommunityHubResponse {
  media_id: string;
  max_episode_filter?: string;
  reviews: Review[];
  discussions: DiscussionThread[];
  episode_curve: EpisodeCurvePoint[];
}

export interface FeedResponse {
  category: string;
  rows: {
    picked_for_you: MediaItem[];
    trending: MediaItem[];
    trending_movies?: MediaItem[];
    trending_series?: MediaItem[];
    trending_anime?: MediaItem[];
    hidden_gems: MediaItem[];
  };
}

export interface MoodSearchResponse {
  query: string;
  category: string;
  results_count: number;
  results: MediaItem[];
}

export interface PlanMyRideResponse {
  time_budget_minutes: number;
  time_used_minutes: number;
  schedule_description: string;
  ranked_candidates: Array<{
    media: MediaItem;
    status: string;
    unit_minutes: number;
    episodes_fit: number;
    score: number;
    match_percentage: number;
  }>;
  suggested_schedule: Array<{
    media: MediaItem;
    status: string;
    unit_minutes: number;
    episodes_fit: number;
    score: number;
    match_percentage: number;
  }>;
}
