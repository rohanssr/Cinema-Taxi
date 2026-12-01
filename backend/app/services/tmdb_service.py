import time
import logging
import urllib.parse
from datetime import date
from typing import List, Dict, Any, Optional
import httpx

from app.config import get_settings
from app.ml.seed_vectors import load_seed_cache, is_anime, resolve_genres

logger = logging.getLogger("cinema_taxi.tmdb")


def build_provider_watch_url(provider_name: str, title: str, fallback_link: Optional[str] = None) -> str:
    """
    Generate direct deep-link search/watch URL for major OTT platforms using URL-encoded title.
    Falls back to fallback_link or JustWatch if the platform is unrecognized.
    """
    encoded_title = urllib.parse.quote_plus(title.strip()) if title else ""
    p_lower = (provider_name or "").lower().strip()

    if "netflix" in p_lower:
        return f"https://www.netflix.com/search?q={encoded_title}"
    elif "prime" in p_lower or "amazon" in p_lower:
        return f"https://www.primevideo.com/search/ref=atv_nb_sr?phrase={encoded_title}"
    elif "hotstar" in p_lower or "disney" in p_lower:
        return f"https://www.hotstar.com/in/explore?search_query={encoded_title}"
    elif "jiocinema" in p_lower or "jio cinema" in p_lower:
        return f"https://www.jiocinema.com/search/{encoded_title}"
    elif "crunchyroll" in p_lower:
        return f"https://www.crunchyroll.com/search?q={encoded_title}"
    elif "apple" in p_lower:
        return f"https://tv.apple.com/in/search?term={encoded_title}"
    elif "sonyliv" in p_lower or "sony liv" in p_lower or "sony" in p_lower:
        return f"https://www.sonyliv.com/search/{encoded_title}"
    elif "zee5" in p_lower or "zee" in p_lower:
        return f"https://www.zee5.com/search?q={encoded_title}"
    elif "youtube" in p_lower:
        return f"https://www.youtube.com/results?search_query={encoded_title}"
    elif fallback_link and fallback_link.startswith("http"):
        return fallback_link
    else:
        return f"https://www.justwatch.com/in/search?q={encoded_title}"


POPULAR_FALLBACK_PROVIDERS = {
    "netflix": {
        "provider_id": 8,
        "provider_name": "Netflix",
        "logo_path": "/pbpMk2JmcoNnQwx5JGpXngfoWtp.jpg",
        "logo_url": "https://image.tmdb.org/t/p/original/pbpMk2JmcoNnQwx5JGpXngfoWtp.jpg"
    },
    "prime": {
        "provider_id": 119,
        "provider_name": "Amazon Prime Video",
        "logo_path": "/emthp39XA2GUNqUwRwhZXZJcHuv.jpg",
        "logo_url": "https://image.tmdb.org/t/p/original/emthp39XA2GUNqUwRwhZXZJcHuv.jpg"
    },
    "hotstar": {
        "provider_id": 122,
        "provider_name": "Disney+ Hotstar",
        "logo_path": "/7rwgEs15tFwyR9NPQ5vpzxTj19Q.jpg",
        "logo_url": "https://image.tmdb.org/t/p/original/7rwgEs15tFwyR9NPQ5vpzxTj19Q.jpg"
    },
    "jiocinema": {
        "provider_id": 220,
        "provider_name": "JioCinema",
        "logo_path": "/hPmy3UvXb4r38cQo2V2f3w2jQjF.jpg",
        "logo_url": "https://image.tmdb.org/t/p/original/hPmy3UvXb4r38cQo2V2f3w2jQjF.jpg"
    },
    "crunchyroll": {
        "provider_id": 283,
        "provider_name": "Crunchyroll",
        "logo_path": "/8z7rC8uIDaTM91X0ZPtEkoYlihi.jpg",
        "logo_url": "https://image.tmdb.org/t/p/original/8z7rC8uIDaTM91X0ZPtEkoYlihi.jpg"
    },
    "appletv": {
        "provider_id": 350,
        "provider_name": "Apple TV+",
        "logo_path": "/2E03TNUVvtVvqnTC6rVv2DRnzJr.jpg",
        "logo_url": "https://image.tmdb.org/t/p/original/2E03TNUVvtVvqnTC6rVv2DRnzJr.jpg"
    }
}


class TMDBService:
    def __init__(self):
        self.settings = get_settings()
        self.base_url = self.settings.TMDB_API_BASE_URL
        self.read_token = self.settings.TMDB_READ_TOKEN
        self._new_releases_cache: Optional[Dict[str, Any]] = None

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.read_token}",
            "Accept": "application/json"
        }

    async def get_watch_providers(
        self,
        tmdb_id: int,
        media_type: str = "movie",
        title: str = "",
        genres: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Fetch watch providers prioritizing India (IN) with fallback to US, and smart offline fallbacks."""
        endpoint_type = "tv" if media_type in ["series", "anime"] else "movie"
        country = "IN"
        link = f"https://www.themoviedb.org/{endpoint_type}/{tmdb_id}/watch?locale=IN"
        flatrate: List[Dict[str, Any]] = []

        if self.read_token:
            try:
                async with httpx.AsyncClient(headers=self._headers(), timeout=5.0) as client:
                    resp = await client.get(f"{self.base_url}/{endpoint_type}/{tmdb_id}/watch/providers")
                    if resp.status_code == 200:
                        data = resp.json().get("results", {})
                        in_info = data.get("IN")
                        us_info = data.get("US")

                        # Prioritize IN if it has flatrate providers, otherwise check US
                        if in_info and in_info.get("flatrate"):
                            country = "IN"
                            link = in_info.get("link", link)
                            for p in in_info.get("flatrate", []):
                                logo_path = p.get("logo_path")
                                provider_name = p.get("provider_name") or ""
                                flatrate.append({
                                    "provider_id": p.get("provider_id"),
                                    "provider_name": provider_name,
                                    "logo_path": logo_path,
                                    "logo_url": f"https://image.tmdb.org/t/p/original{logo_path}" if logo_path else None,
                                    "watch_url": build_provider_watch_url(provider_name, title, link)
                                })
                        elif us_info and us_info.get("flatrate"):
                            country = "US"
                            link = us_info.get("link", f"https://www.themoviedb.org/{endpoint_type}/{tmdb_id}/watch?locale=US")
                            for p in us_info.get("flatrate", []):
                                logo_path = p.get("logo_path")
                                provider_name = p.get("provider_name") or ""
                                flatrate.append({
                                    "provider_id": p.get("provider_id"),
                                    "provider_name": provider_name,
                                    "logo_path": logo_path,
                                    "logo_url": f"https://image.tmdb.org/t/p/original{logo_path}" if logo_path else None,
                                    "watch_url": build_provider_watch_url(provider_name, title, link)
                                })
                        elif in_info and in_info.get("link"):
                            link = in_info.get("link")
            except Exception as exc:
                logger.warning("Error fetching TMDB watch providers for %s %s: %s", endpoint_type, tmdb_id, exc)

        # If flatrate is still empty, provide realistic curated fallback OTT badges
        if not flatrate:
            title_lower = (title or "").lower()
            if media_type == "anime":
                fallback_keys = ["crunchyroll", "netflix"]
            elif any(k in title_lower for k in ["mirzapur", "panchayat", "family man", "farzi", "made in heaven"]):
                fallback_keys = ["prime"]
            elif any(k in title_lower for k in ["sacred games", "delhi crime", "stranger things", "squid game", "kota factory"]):
                fallback_keys = ["netflix"]
            elif any(k in title_lower for k in ["scam 1992", "gullak", "rocket boys"]):
                fallback_keys = ["hotstar", "prime"]
            else:
                fallback_keys = ["netflix", "prime", "hotstar"]

            for k in fallback_keys:
                prov = dict(POPULAR_FALLBACK_PROVIDERS[k])
                prov["watch_url"] = build_provider_watch_url(prov["provider_name"], title, link)
                flatrate.append(prov)

        return {
            "country": country,
            "link": link,
            "flatrate": flatrate
        }

    async def get_details(self, tmdb_id: int, media_type: str = "movie") -> Optional[Dict[str, Any]]:
        """Fetch full details from TMDB with automatic seed_cache fallback."""
        endpoint_type = "tv" if media_type in ["series", "anime"] else "movie"

        if self.read_token:
            try:
                async with httpx.AsyncClient(headers=self._headers(), timeout=5.0) as client:
                    resp = await client.get(
                        f"{self.base_url}/{endpoint_type}/{tmdb_id}?append_to_response=credits,videos"
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        cast = [
                            {"name": c.get("name"), "character": c.get("character"), "profile_path": c.get("profile_path")}
                            for c in data.get("credits", {}).get("cast", [])[:6]
                        ]
                        videos = data.get("videos", {}).get("results", [])
                        trailer_key = None
                        for v in videos:
                            if v.get("site") == "YouTube" and v.get("type") in ["Trailer", "Teaser"]:
                                trailer_key = v.get("key")
                                break

                        genres = [g.get("name") for g in data.get("genres", [])]
                        
                        # Anime classification check
                        m_type = media_type
                        if endpoint_type == "tv" and is_anime(data):
                            m_type = "anime"

                        return {
                            "id": f"{m_type}-{tmdb_id}",
                            "tmdb_id": tmdb_id,
                            "media_type": m_type,
                            "title": data.get("title") or data.get("name", "Untitled"),
                            "overview": data.get("overview", ""),
                            "genres": genres,
                            "release_date": data.get("release_date") or data.get("first_air_date", ""),
                            "poster_path": data.get("poster_path", ""),
                            "backdrop_path": data.get("backdrop_path", ""),
                            "vote_average": data.get("vote_average", 0.0),
                            "vote_count": data.get("vote_count", 0),
                            "runtime_minutes": data.get("runtime") or (data.get("episode_run_time") or [45])[0],
                            "trailer_youtube_key": trailer_key,
                            "cast": cast
                        }
            except Exception as e:
                logger.warning("TMDB API request failed: %s. Using seed cache fallback.", e)

        # Fallback to local seed cache
        cache = load_seed_cache()
        for item in cache:
            if item.get("tmdb_id") == tmdb_id:
                return item

        return None

    async def get_new_releases(self, limit: int = 36) -> List[Dict[str, Any]]:
        """
        Fetch fresh current releases from TMDB:
        - /movie/now_playing (region IN & US)
        - /tv/on_the_air
        - /discover/tv?with_genres=16&with_original_language=ja (recent anime)
        Normalizes into Cinema Taxi standard format and sorts by release_date descending.
        Includes in-memory TTL caching and offline fallback to seed_cache.json.
        """
        now = time.time()
        if self._new_releases_cache and (now - self._new_releases_cache.get("timestamp", 0) < 300):
            cached = self._new_releases_cache.get("items", [])
            if cached:
                return cached[:limit]

        items_map: Dict[str, Dict[str, Any]] = {}

        if self.read_token:
            try:
                today = date.today().isoformat()
                endpoints = [
                    (f"{self.base_url}/movie/now_playing?region=IN&page=1", "movie"),
                    (f"{self.base_url}/movie/now_playing?region=US&page=1", "movie"),
                    (f"{self.base_url}/tv/on_the_air?page=1", "series"),
                    (f"{self.base_url}/discover/tv?with_genres=16&with_original_language=ja&first_air_date.lte={today}&sort_by=first_air_date.desc&page=1", "anime"),
                ]
                async with httpx.AsyncClient(headers=self._headers(), timeout=6.0) as client:
                    for url, default_type in endpoints:
                        try:
                            resp = await client.get(url)
                            if resp.status_code == 200:
                                data = resp.json().get("results", [])
                                for raw in data:
                                    title = raw.get("title") or raw.get("name")
                                    poster = raw.get("poster_path")
                                    if not title or not poster:
                                        continue

                                    tid = raw.get("id")
                                    if not tid:
                                        continue

                                    is_anime_item = (default_type == "anime") or (default_type == "series" and is_anime(raw))
                                    cat = "anime" if is_anime_item else default_type
                                    key = f"{cat}-{tid}"

                                    if key in items_map:
                                        continue

                                    rel_date = raw.get("release_date") or raw.get("first_air_date") or ""
                                    genres = resolve_genres(raw, is_anime_item)
                                    vote_avg = round(float(raw.get("vote_average", 0.0)), 1)
                                    vote_cnt = int(raw.get("vote_count", 0))

                                    items_map[key] = {
                                        "id": key,
                                        "tmdb_id": int(tid),
                                        "title": title,
                                        "category": cat,
                                        "media_type": cat,
                                        "poster_path": poster,
                                        "backdrop_path": raw.get("backdrop_path") or "",
                                        "vote_average": vote_avg,
                                        "vote_count": vote_cnt,
                                        "release_date": rel_date,
                                        "genres": genres,
                                        "overview": raw.get("overview") or "",
                                        "runtime_minutes": 110 if cat == "movie" else 45
                                    }
                        except Exception as ep_err:
                            logger.warning("Error fetching new releases endpoint %s: %s", url, ep_err)
            except Exception as e:
                logger.warning("Failed to fetch live new releases from TMDB: %s. Using fallback.", e)

        items_list = list(items_map.values())

        # Fallback to seed_cache.json if TMDB returned insufficient items
        if len(items_list) < 12:
            cache = load_seed_cache()
            sorted_cache = sorted(
                cache,
                key=lambda x: str(x.get("release_date") or ""),
                reverse=True
            )
            for item in sorted_cache:
                key = str(item.get("id", item.get("tmdb_id")))
                if key not in items_map:
                    item_copy = dict(item)
                    item_copy["category"] = item_copy.get("media_type", "movie")
                    items_map[key] = item_copy
                if len(items_map) >= limit:
                    break
            items_list = list(items_map.values())

        # Sort all by release_date descending
        items_list.sort(key=lambda x: str(x.get("release_date") or ""), reverse=True)

        self._new_releases_cache = {
            "timestamp": now,
            "items": items_list
        }

        return items_list[:limit]
