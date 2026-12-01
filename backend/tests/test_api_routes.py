import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

transport = ASGITransport(app=app)


@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "online"


@pytest.mark.asyncio
async def test_demo_login():
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/api/auth/demo-login")
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["user"]["email"] == "demo@cinemataxi.local"
        assert data["user"]["is_demo"] is True
        assert len(data["user"]["taste_vector"]) == 384


@pytest.mark.asyncio
async def test_register_login_and_me():
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Register
        reg_payload = {
            "email": "rider_test@cinemataxi.local",
            "password": "securepassword123",
            "name": "Test Rider"
        }
        resp = await client.post("/api/auth/register", json=reg_payload)
        assert resp.status_code == 200
        token = resp.json()["access_token"]

        # 2. Login
        login_resp = await client.post("/api/auth/login", json={
            "email": "rider_test@cinemataxi.local",
            "password": "securepassword123"
        })
        assert login_resp.status_code == 200

        # 3. Get profile
        me_resp = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me_resp.status_code == 200
        assert me_resp.json()["email"] == "rider_test@cinemataxi.local"


@pytest.mark.asyncio
async def test_onboarding():
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Register new user
        reg_payload = {
            "email": "onboard_rider@cinemataxi.local",
            "password": "password123",
            "name": "Onboarding Rider"
        }
        reg_resp = await client.post("/api/auth/register", json=reg_payload)
        token = reg_resp.json()["access_token"]

        # Complete 5-pick onboarding
        picks = ["movie-27205", "movie-157336", "series-1396", "anime-1535", "anime-105248"]
        onb_resp = await client.post(
            "/api/users/onboarding",
            json={"selected_media_ids": picks},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert onb_resp.status_code == 200
        user = onb_resp.json()["user"]
        assert user["onboarding_completed"] is True
        assert len(user["taste_vector"]) == 384


@pytest.mark.asyncio
async def test_watchlist_crud_and_optimize():
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Demo login has pre-seeded watchlist
        demo_resp = await client.post("/api/auth/demo-login")
        token = demo_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 1. Get watchlist
        wl_resp = await client.get("/api/users/watchlist", headers=headers)
        assert wl_resp.status_code == 200
        items = wl_resp.json()
        assert isinstance(items, list)
        assert len(items) >= 2
        assert "media" in items[0]

        # 2. Add item to watchlist
        add_resp = await client.post(
            "/api/users/watchlist",
            json={"media_id": "movie-603", "status": "want_to_watch"},
            headers=headers
        )
        assert add_resp.status_code == 200

        # 3. Optimize watchlist ("Plan My Ride")
        opt_resp = await client.post(
            "/api/recommend/optimize-watchlist",
            json={"time_budget_minutes": 150, "mood_query": "mind-bending sci-fi", "category": "all"},
            headers=headers
        )
        assert opt_resp.status_code == 200
        plan = opt_resp.json()
        assert "suggested_schedule" in plan
        assert "time_used_minutes" in plan
        assert plan["time_used_minutes"] <= 150

        # 4. Delete item
        del_resp = await client.delete("/api/users/watchlist/movie-603", headers=headers)
        assert del_resp.status_code == 200


@pytest.mark.asyncio
async def test_feed_and_category_filtering():
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # All categories
        resp = await client.get("/api/recommend/feed?category=all&limit=8")
        assert resp.status_code == 200
        data = resp.json()
        assert "picked_for_you" in data["rows"]
        assert "trending" in data["rows"]
        assert "hidden_gems" in data["rows"]
        assert len(data["rows"]["picked_for_you"]) > 0

        # Anime category filter
        anime_resp = await client.get("/api/recommend/feed?category=anime&limit=8")
        assert anime_resp.status_code == 200
        anime_data = anime_resp.json()
        for item in anime_data["rows"]["trending"]:
            assert item["media_type"] == "anime"


@pytest.mark.asyncio
async def test_mood_search_and_keyword_overlap():
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        payload = {
            "query": "dark psychological thriller with unreliable narrator",
            "category": "all",
            "limit": 6
        }
        resp = await client.post("/api/recommend/mood-search", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert data["results_count"] > 0
        top = data["results"][0]
        assert "match_percentage" in top
        assert "overlap_keywords" in top
        assert len(top["overlap_keywords"]) > 0


@pytest.mark.asyncio
async def test_watch_together_blend():
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        demo_resp = await client.post("/api/auth/demo-login")
        token = demo_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        resp = await client.post(
            "/api/recommend/blend",
            json={"companion_query": "wholesome friendship cooking slice of life"},
            headers=headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "rider_a" in data
        assert "recommendations" in data
        assert len(data["recommendations"]) > 0


@pytest.mark.asyncio
async def test_media_details():
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Movie
        resp = await client.get("/api/media/movie/movie-27205")
        assert resp.status_code == 200
        movie = resp.json()
        assert movie["title"] == "Inception"
        assert len(movie["cast"]) > 0
        assert movie["trailer_youtube_key"] is not None

        # Anime with seasons & episodes
        anime_resp = await client.get("/api/media/anime/anime-105248")
        assert anime_resp.status_code == 200
        anime = anime_resp.json()
        assert anime["title"] == "Cyberpunk: Edgerunners"
        assert "seasons" in anime


@pytest.mark.asyncio
async def test_community_reviews_discussions_and_curves():
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        demo_resp = await client.post("/api/auth/demo-login")
        token = demo_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        media_id = "series-115036"  # Severance

        # 1. Fetch community hub
        hub_resp = await client.get(f"/api/community/{media_id}")
        assert hub_resp.status_code == 200
        hub_data = hub_resp.json()
        assert "reviews" in hub_data
        assert "discussions" in hub_data
        assert "episode_curve" in hub_data
        assert len(hub_data["episode_curve"]) > 0

        # 2. Episode Progress Gating: user watched up to S01E04
        gated_resp = await client.get(f"/api/community/{media_id}?max_episode=S01E04")
        assert gated_resp.status_code == 200
        gated_data = gated_resp.json()
        # Find the S01E09 discussion
        s9_disc = next((d for d in gated_data["discussions"] if d.get("season_episode") == "S01E09"), None)
        if s9_disc:
            assert s9_disc["is_gated"] is True
            assert s9_disc["is_spoiler"] is True
            assert "⚠️ Contains content from S01E09" in s9_disc["gated_warning"]

        # 3. Post a Review and verify Aspect Sentiment & Dynamic Taste Update
        rev_payload = {
            "rating": 10,
            "review_text": "A stunning visual triumph! The narrative is clever and acting is brilliant, though the pace drags slightly."
        }
        rev_resp = await client.post(f"/api/community/{media_id}/reviews", json=rev_payload, headers=headers)
        assert rev_resp.status_code == 200
        rev_data = rev_resp.json()
        assert rev_data["dynamic_taste_updated"] is True
        aspects = rev_data["review"]["aspect_sentiments"]
        assert aspects["story"] > 0.5
        assert aspects["cinematography"] > 0.5

        # 4. Post a Discussion Thread
        disc_payload = {
            "title": "Macrodata Refinement Department mystery",
            "content": "Why are the numbers scary? It feels like they are sorting emotional frequencies.",
            "season_episode": "S01E05"
        }
        disc_resp = await client.post(f"/api/community/{media_id}/discussions", json=disc_payload, headers=headers)
        assert disc_resp.status_code == 200
        disc_data = disc_resp.json()
        assert disc_data["discussion"]["season_episode"] == "S01E05"
