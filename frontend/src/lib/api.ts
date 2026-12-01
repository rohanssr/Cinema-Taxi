import {
  FeedResponse,
  MoodSearchResponse,
  MediaItem,
  CommunityHubResponse,
  PlanMyRideResponse,
  WatchlistItem,
  UserProfile,
  UserProfileFull,
  MediaCategory
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getAuthHeader(): Record<string, string> {
  if (typeof window === "undefined") return {};
  const token = localStorage.getItem("cinema_taxi_token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const headers = {
    "Content-Type": "application/json",
    ...getAuthHeader(),
    ...options.headers,
  };

  const res = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let errorMsg = "API request failed";
    try {
      const errData = await res.json();
      errorMsg = errData.detail || errData.message || errorMsg;
    } catch {
      // ignore
    }

    if (res.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("cinema_taxi_token");
      localStorage.removeItem("cinema_taxi_user");
      window.dispatchEvent(
        new CustomEvent("cinema_taxi_unauthorized", {
          detail: {
            message: "Sign in or click 1-Click Demo Ride to save to your watchlist"
          }
        })
      );
    }

    throw new Error(errorMsg);
  }

  return res.json();
}

export const api = {
  // --- AUTH ---
  async demoLogin(): Promise<{ access_token: string; user: UserProfile }> {
    const data = await request<{ access_token: string; user: UserProfile }>("/api/auth/demo-login", {
      method: "POST",
    });
    if (typeof window !== "undefined") {
      localStorage.setItem("cinema_taxi_token", data.access_token);
      localStorage.setItem("cinema_taxi_user", JSON.stringify(data.user));
    }
    return data;
  },

  async login(email: string, password: string): Promise<{ access_token: string; user: UserProfile }> {
    const data = await request<{ access_token: string; user: UserProfile }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    if (typeof window !== "undefined") {
      localStorage.setItem("cinema_taxi_token", data.access_token);
      localStorage.setItem("cinema_taxi_user", JSON.stringify(data.user));
    }
    return data;
  },

  async register(email: string, password: string, name: string): Promise<{ access_token: string; user: UserProfile }> {
    const data = await request<{ access_token: string; user: UserProfile }>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, name }),
    });
    if (typeof window !== "undefined") {
      localStorage.setItem("cinema_taxi_token", data.access_token);
      localStorage.setItem("cinema_taxi_user", JSON.stringify(data.user));
    }
    return data;
  },

  async getMe(): Promise<UserProfile> {
    return request<UserProfile>("/api/auth/me");
  },

  async getUserProfile(): Promise<UserProfileFull> {
    return request<UserProfileFull>("/api/users/profile");
  },

  async updateUserProfile(data: {
    name?: string;
    bio?: string;
    favorite_genres?: string[];
    mood_preferences?: string[];
  }): Promise<UserProfileFull> {
    const updated = await request<UserProfileFull>("/api/users/profile", {
      method: "PUT",
      body: JSON.stringify(data),
    });
    if (typeof window !== "undefined" && updated) {
      const cur = api.getCurrentUser();
      if (cur) {
        localStorage.setItem("cinema_taxi_user", JSON.stringify({ ...cur, ...updated }));
      }
    }
    return updated;
  },

  logout() {
    if (typeof window !== "undefined") {
      localStorage.removeItem("cinema_taxi_token");
      localStorage.removeItem("cinema_taxi_user");
      window.dispatchEvent(new Event("cinema_taxi_logout"));
      window.dispatchEvent(new Event("storage"));
    }
  },

  getCurrentUser(): UserProfile | null {
    if (typeof window === "undefined") return null;
    const raw = localStorage.getItem("cinema_taxi_user");
    try {
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  },

  // --- DISCOVERY & RECOMMENDATIONS ---
  async getFeed(category: MediaCategory = "all", limit: number = 18): Promise<FeedResponse> {
    return request<FeedResponse>(`/api/recommend/feed?category=${category}&limit=${limit}`);
  },

  async getNewReleases(limit: number = 36): Promise<{ count: number; items: MediaItem[] }> {
    return request<{ count: number; items: MediaItem[] }>(`/api/media/new-releases?limit=${limit}`);
  },

  async moodSearch(query: string, category: MediaCategory = "all"): Promise<MoodSearchResponse> {
    return request<MoodSearchResponse>("/api/recommend/mood-search", {
      method: "POST",
      body: JSON.stringify({ query, category, limit: 12 }),
    });
  },

  async blendRide(params: { companion_email?: string; companion_query?: string; category?: MediaCategory }) {
    return request<any>("/api/recommend/blend", {
      method: "POST",
      body: JSON.stringify(params),
    });
  },

  async optimizeWatchlist(params: {
    time_budget_minutes: number;
    mood_query?: string;
    category?: MediaCategory;
  }): Promise<PlanMyRideResponse> {
    return request<PlanMyRideResponse>("/api/recommend/optimize-watchlist", {
      method: "POST",
      body: JSON.stringify(params),
    });
  },

  // --- MEDIA ---
  async getMediaDetail(category: string, id: string): Promise<MediaItem> {
    return request<MediaItem>(`/api/media/${category}/${id}`);
  },

  async listMedia(category: MediaCategory = "all", genre?: string): Promise<{ count: number; items: MediaItem[] }> {
    const q = new URLSearchParams({ category });
    if (genre) q.append("genre", genre);
    return request<{ count: number; items: MediaItem[] }>(`/api/media?${q.toString()}`);
  },

  // --- COMMUNITY & REVIEWS ---
  async getCommunityHub(mediaId: string, maxEpisode?: string): Promise<CommunityHubResponse> {
    const q = maxEpisode ? `?max_episode=${encodeURIComponent(maxEpisode)}` : "";
    return request<CommunityHubResponse>(`/api/community/${mediaId}${q}`);
  },

  async createReview(mediaId: string, rating: number, review_text: string) {
    return request<any>(`/api/community/${mediaId}/reviews`, {
      method: "POST",
      body: JSON.stringify({ rating, review_text }),
    });
  },

  async createDiscussion(mediaId: string, data: { title: string; content: string; season_episode?: string; parent_id?: string }) {
    return request<any>(`/api/community/${mediaId}/discussions`, {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  // --- ONBOARDING & WATCHLIST ---
  async completeOnboarding(selectedIds: string[]): Promise<{ message: string; user: UserProfile }> {
    const data = await request<{ message: string; user: UserProfile }>("/api/users/onboarding", {
      method: "POST",
      body: JSON.stringify({ selected_media_ids: selectedIds }),
    });
    if (typeof window !== "undefined" && data.user) {
      localStorage.setItem("cinema_taxi_user", JSON.stringify(data.user));
    }
    return data;
  },

  async getWatchlist(): Promise<WatchlistItem[]> {
    return request<WatchlistItem[]>("/api/users/watchlist");
  },

  async addToWatchlist(mediaId: string, status: string = "want_to_watch", progress_season = 1, progress_episode = 1) {
    if (typeof window !== "undefined" && !localStorage.getItem("cinema_taxi_token")) {
      window.dispatchEvent(
        new CustomEvent("cinema_taxi_unauthorized", {
          detail: {
            message: "Sign in or click 1-Click Demo Ride to save to your watchlist"
          }
        })
      );
      throw new Error("Sign in or click 1-Click Demo Ride to save to your watchlist");
    }
    return request<any>("/api/users/watchlist", {
      method: "POST",
      body: JSON.stringify({ media_id: mediaId, status, progress_season, progress_episode }),
    });
  },

  async removeFromWatchlist(mediaId: string) {
    if (typeof window !== "undefined" && !localStorage.getItem("cinema_taxi_token")) {
      window.dispatchEvent(
        new CustomEvent("cinema_taxi_unauthorized", {
          detail: {
            message: "Sign in or click 1-Click Demo Ride to manage your watchlist"
          }
        })
      );
      throw new Error("Sign in or click 1-Click Demo Ride to manage your watchlist");
    }
    return request<any>(`/api/users/watchlist/${mediaId}`, {
      method: "DELETE",
    });
  },
};
