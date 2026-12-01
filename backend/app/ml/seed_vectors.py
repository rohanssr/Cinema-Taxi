import os
import json
import logging
from typing import List, Dict, Any, Optional
import httpx

from app.config import get_settings
from app.db.chromadb import get_media_collection
from app.ml.embedder import encode_media

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cinema_taxi.seed_vectors")

# Curated High-Quality Fallback Dataset across Movies, Series, and Anime
CURATED_SEED_DATA: List[Dict[str, Any]] = [
    # --- MOVIES ---
    {
        "id": "movie-27205",
        "tmdb_id": 27205,
        "media_type": "movie",
        "title": "Inception",
        "overview": "Cobb, a skilled thief who steals corporate secrets through dream-sharing technology, is given the inverse task of planting an idea into the mind of a CEO.",
        "genres": ["Action", "Science Fiction", "Adventure"],
        "release_date": "2010-07-15",
        "poster_path": "/oYuLEt3zVCKq57qu2F8dT7NIa6f.jpg",
        "backdrop_path": "/s3TBrRGB1iav7gFOCNx3H31MoES.jpg",
        "vote_average": 8.4,
        "vote_count": 35000,
        "runtime_minutes": 148,
        "trailer_youtube_key": "YoHD9XEInc0",
        "cast": [
            {"name": "Leonardo DiCaprio", "character": "Dom Cobb"},
            {"name": "Joseph Gordon-Levitt", "character": "Arthur"},
            {"name": "Elliot Page", "character": "Ariadne"}
        ]
    },
    {
        "id": "movie-157336",
        "tmdb_id": 157336,
        "media_type": "movie",
        "title": "Interstellar",
        "overview": "The adventures of a group of explorers who make use of a newly discovered wormhole to surpass the limitations on human space travel and conquer the vast distances involved in an interstellar voyage.",
        "genres": ["Adventure", "Drama", "Science Fiction"],
        "release_date": "2014-11-05",
        "poster_path": "/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",
        "backdrop_path": "/xJHokMbljvjADYdit5fK5VQsXEG.jpg",
        "vote_average": 8.4,
        "vote_count": 34000,
        "runtime_minutes": 169,
        "trailer_youtube_key": "zSWdZVtXT7E",
        "cast": [
            {"name": "Matthew McConaughey", "character": "Cooper"},
            {"name": "Anne Hathaway", "character": "Brand"},
            {"name": "Jessica Chastain", "character": "Murph"}
        ]
    },
    {
        "id": "movie-335984",
        "tmdb_id": 335984,
        "media_type": "movie",
        "title": "Blade Runner 2049",
        "overview": "Thirty years after the events of the first film, a new blade runner, LAPD Officer K, unearths a long-buried secret that has the potential to plunge what's left of society into chaos.",
        "genres": ["Science Fiction", "Drama", "Mystery"],
        "release_date": "2017-10-04",
        "poster_path": "/gajva2L0rPYkEWjzgFlBXCAVBE5.jpg",
        "backdrop_path": "/ilRyASDvt7v69o51q4KiFio1BfA.jpg",
        "vote_average": 7.6,
        "vote_count": 13000,
        "runtime_minutes": 164,
        "trailer_youtube_key": "gCcx85zbxz4",
        "cast": [
            {"name": "Ryan Gosling", "character": "K"},
            {"name": "Harrison Ford", "character": "Rick Deckard"},
            {"name": "Ana de Armas", "character": "Joi"}
        ]
    },
    {
        "id": "movie-155",
        "tmdb_id": 155,
        "media_type": "movie",
        "title": "The Dark Knight",
        "overview": "Batman raises the stakes in his war on crime. With the help of Lt. Jim Gordon and District Attorney Harvey Dent, Batman sets out to dismantle the remaining criminal organizations that plague the streets.",
        "genres": ["Drama", "Action", "Crime", "Thriller"],
        "release_date": "2008-07-16",
        "poster_path": "/qJ2tW6WMUDux911r6m7haRef0WH.jpg",
        "backdrop_path": "/dqK9Hag1054tghRQSqLSfrkvQnA.jpg",
        "vote_average": 8.5,
        "vote_count": 32000,
        "runtime_minutes": 152,
        "trailer_youtube_key": "EXeTwQWrcwY",
        "cast": [
            {"name": "Christian Bale", "character": "Bruce Wayne / Batman"},
            {"name": "Heath Ledger", "character": "Joker"},
            {"name": "Aaron Eckhart", "character": "Harvey Dent"}
        ]
    },
    {
        "id": "movie-496243",
        "tmdb_id": 496243,
        "media_type": "movie",
        "title": "Parasite",
        "overview": "All unemployed, Ki-taek's family takes peculiar interest in the wealthy and glamorous Parks for their livelihood until they get entangled in an unexpected incident.",
        "genres": ["Comedy", "Thriller", "Drama"],
        "release_date": "2019-05-30",
        "poster_path": "/7IiTTgloJzvGI1TAYymCfbfl3vT.jpg",
        "backdrop_path": "/hiKmpZMGZsrkA3cdce8a7Dpos1j.jpg",
        "vote_average": 8.5,
        "vote_count": 17800,
        "runtime_minutes": 133,
        "trailer_youtube_key": "5xH0hhMBcGwo",
        "cast": [
            {"name": "Song Kang-ho", "character": "Kim Ki-taek"},
            {"name": "Lee Sun-kyun", "character": "Park Dong-ik"},
            {"name": "Cho Yeo-jeong", "character": "Park Yeon-kyo"}
        ]
    },
    {
        "id": "movie-603",
        "tmdb_id": 603,
        "media_type": "movie",
        "title": "The Matrix",
        "overview": "Set in the 22nd century, The Matrix tells the story of a computer hacker who joins a group of underground insurgents fighting the vast and powerful computers who now rule the earth.",
        "genres": ["Action", "Science Fiction"],
        "release_date": "1999-03-30",
        "poster_path": "/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg",
        "backdrop_path": "/fNG7i7rqMErkcqhohV2Y6cV1Ehy.jpg",
        "vote_average": 8.2,
        "vote_count": 25000,
        "runtime_minutes": 136,
        "trailer_youtube_key": "vKQi3bBA1y8",
        "cast": [
            {"name": "Keanu Reeves", "character": "Neo"},
            {"name": "Laurence Fishburne", "character": "Morpheus"},
            {"name": "Carrie-Anne Moss", "character": "Trinity"}
        ]
    },
    {
        "id": "movie-24428",
        "tmdb_id": 24428,
        "media_type": "movie",
        "title": "The Avengers",
        "overview": "When an unexpected enemy emerges and threatens global safety and security, Nick Fury, director of the international peacekeeping agency known as S.H.I.E.L.D., finds himself in need of a team to pull the world back from the brink of disaster.",
        "genres": ["Action", "Adventure", "Science Fiction"],
        "release_date": "2012-04-25",
        "poster_path": "/RYMX2wcKCBAr24UyPD7xwmjaTn.jpg",
        "backdrop_path": "/9BBTo63ANSmhC4e6r62OJFuK2GL.jpg",
        "vote_average": 7.7,
        "vote_count": 29800,
        "runtime_minutes": 143,
        "trailer_youtube_key": "eOrNdBpGMv8",
        "cast": [
            {"name": "Robert Downey Jr.", "character": "Tony Stark / Iron Man"},
            {"name": "Chris Evans", "character": "Steve Rogers / Captain America"}
        ]
    },
    {
        "id": "movie-693134",
        "tmdb_id": 693134,
        "media_type": "movie",
        "title": "Dune: Part Two",
        "overview": "Follow the mythic journey of Paul Atreides as he unites with Chani and the Fremen while on a warpath of revenge against the conspirators who destroyed his family.",
        "genres": ["Science Fiction", "Adventure"],
        "release_date": "2024-02-27",
        "poster_path": "/1pdfLvkbY9ohJlCjQH2CZjjYVvJ.jpg",
        "backdrop_path": "/xOMo8BRK7PfcJv9JCnx7s520DRq.jpg",
        "vote_average": 8.2,
        "vote_count": 5200,
        "runtime_minutes": 166,
        "trailer_youtube_key": "Way9Dexny3w",
        "cast": [
            {"name": "Timothée Chalamet", "character": "Paul Atreides"},
            {"name": "Zendaya", "character": "Chani"},
            {"name": "Rebecca Ferguson", "character": "Lady Jessica"}
        ]
    },
    {
        "id": "movie-545611",
        "tmdb_id": 545611,
        "media_type": "movie",
        "title": "Everything Everywhere All at Once",
        "overview": "An aging Chinese immigrant is swept up in an insane adventure, where she alone can save what's important to her by connecting with the lives she could have led in other universes.",
        "genres": ["Action", "Adventure", "Science Fiction"],
        "release_date": "2022-03-24",
        "poster_path": "/w3LxiVYPqrlexP02LOVupStJuRJ.jpg",
        "backdrop_path": "/70Rm9mwhszRw8G2PfKiKa0VLVJR.jpg",
        "vote_average": 7.8,
        "vote_count": 6100,
        "runtime_minutes": 139,
        "trailer_youtube_key": "wxN1T1uxQ2g",
        "cast": [
            {"name": "Michelle Yeoh", "character": "Evelyn Wang"},
            {"name": "Ke Huy Quan", "character": "Waymond Wang"}
        ]
    },
    {
        "id": "movie-329",
        "tmdb_id": 329,
        "media_type": "movie",
        "title": "Jurassic Park",
        "overview": "A wealthy entrepreneur secretly creates a theme park featuring living dinosaurs drawn from prehistoric DNA. Before opening to the public, he invites a top team of experts to certify the safety of the park.",
        "genres": ["Adventure", "Science Fiction"],
        "release_date": "1993-06-11",
        "poster_path": "/oU7Oq2kFAAlGqbU4VoAE36g4hoI.jpg",
        "backdrop_path": "/bKxiLRPVWe2nZUCjt6f62JwIOph.jpg",
        "vote_average": 8.0,
        "vote_count": 16000,
        "runtime_minutes": 127,
        "trailer_youtube_key": "QWBKEmWWL38",
        "cast": [
            {"name": "Sam Neill", "character": "Dr. Alan Grant"},
            {"name": "Laura Dern", "character": "Dr. Ellie Sattler"}
        ]
    },

    # --- TV SERIES ---
    {
        "id": "series-1396",
        "tmdb_id": 1396,
        "media_type": "series",
        "title": "Breaking Bad",
        "overview": "Walter White, a New Mexico chemistry teacher, is diagnosed with Stage III cancer and given a prognosis of two years left to live. He enters the dangerous world of meth making and drug cartels.",
        "genres": ["Drama", "Crime"],
        "release_date": "2008-01-20",
        "poster_path": "/ztkUQFLlC19CCMYHW9o1zWhJRNq.jpg",
        "backdrop_path": "/tsRy63Mu5cu8etL1X7ZLyf7UP1M.jpg",
        "vote_average": 8.9,
        "vote_count": 14000,
        "runtime_minutes": 47,
        "trailer_youtube_key": "HhesaQXLuRY",
        "cast": [
            {"name": "Bryan Cranston", "character": "Walter White"},
            {"name": "Aaron Paul", "character": "Jesse Pinkman"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 7, "avg_rating": 8.5},
            {"season_number": 2, "episode_count": 13, "avg_rating": 8.8},
            {"season_number": 3, "episode_count": 13, "avg_rating": 8.9},
            {"season_number": 4, "episode_count": 13, "avg_rating": 9.2},
            {"season_number": 5, "episode_count": 16, "avg_rating": 9.6}
        ]
    },
    {
        "id": "series-70523",
        "tmdb_id": 70523,
        "media_type": "series",
        "title": "Dark",
        "overview": "A missing child sets four families on a frantic hunt for answers as they unearth a mind-bending mystery that spans three generations in a small German town.",
        "genres": ["Drama", "Mystery", "Science Fiction"],
        "release_date": "2017-12-01",
        "poster_path": "/apbrbWs8M9lyOpJYU5WXrpFbk1Z.jpg",
        "backdrop_path": "/3lBDg3i6nn5R2NKFCJ6oKZUvSmv.jpg",
        "vote_average": 8.4,
        "vote_count": 6200,
        "runtime_minutes": 60,
        "trailer_youtube_key": "rrwycJ08PSA",
        "cast": [
            {"name": "Louis Hofmann", "character": "Jonas Kahnwald"},
            {"name": "Oliver Masucci", "character": "Ulrich Nielsen"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 10, "avg_rating": 8.7},
            {"season_number": 2, "episode_count": 8, "avg_rating": 9.1},
            {"season_number": 3, "episode_count": 8, "avg_rating": 8.9}
        ]
    },
    {
        "id": "series-115036",
        "tmdb_id": 115036,
        "media_type": "series",
        "title": "Severance",
        "overview": "Mark leads a team of office workers whose memories have been surgically divided between their work and personal lives. When a mysterious colleague appears outside of work, it begins a journey to discover the truth about their jobs.",
        "genres": ["Drama", "Mystery", "Science Fiction"],
        "release_date": "2022-02-17",
        "poster_path": "/p0lhLE0hI7tH3e9P1b2vQG09fM.jpg",
        "backdrop_path": "/9t1cWz876h3z2e9P1b2vQG09fM.jpg",
        "vote_average": 8.4,
        "vote_count": 1600,
        "runtime_minutes": 55,
        "trailer_youtube_key": "xEQP4VVuyrY",
        "cast": [
            {"name": "Adam Scott", "character": "Mark Scout"},
            {"name": "Patricia Arquette", "character": "Harmony Cobel"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 9, "avg_rating": 8.9}
        ]
    },
    {
        "id": "series-76479",
        "tmdb_id": 76479,
        "media_type": "series",
        "title": "Succession",
        "overview": "The Roy family is known for controlling the biggest media and entertainment company in the world. However, their world changes when their aging father steps down from the company.",
        "genres": ["Drama"],
        "release_date": "2018-06-03",
        "poster_path": "/7hxHW1v707vn0C2B63r9M1b6C1b.jpg",
        "backdrop_path": "/etjA69JHXwS0qY0G66yS9pG00fM.jpg",
        "vote_average": 8.3,
        "vote_count": 1900,
        "runtime_minutes": 60,
        "trailer_youtube_key": "OzYxJV_rmE8",
        "cast": [
            {"name": "Brian Cox", "character": "Logan Roy"},
            {"name": "Jeremy Strong", "character": "Kendall Roy"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 10, "avg_rating": 8.4},
            {"season_number": 2, "episode_count": 10, "avg_rating": 9.0},
            {"season_number": 3, "episode_count": 9, "avg_rating": 9.1},
            {"season_number": 4, "episode_count": 10, "avg_rating": 9.4}
        ]
    },
    {
        "id": "series-66732",
        "tmdb_id": 66732,
        "media_type": "series",
        "title": "Stranger Things",
        "overview": "When a young boy vanishes, a small town uncovers a mystery involving secret experiments, terrifying supernatural forces and one strange little girl.",
        "genres": ["Drama", "Fantasy", "Mystery", "Science Fiction"],
        "release_date": "2016-07-15",
        "poster_path": "/49WJfeN0moxb9IPfGn8AIqMGskD.jpg",
        "backdrop_path": "/56v2KjBlU4XaOv9rVYEQypROD7P.jpg",
        "vote_average": 8.6,
        "vote_count": 17000,
        "runtime_minutes": 50,
        "trailer_youtube_key": "b9EkMc79ZSU",
        "cast": [
            {"name": "Millie Bobby Brown", "character": "Eleven"},
            {"name": "Finn Wolfhard", "character": "Mike Wheeler"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 8, "avg_rating": 8.8},
            {"season_number": 2, "episode_count": 9, "avg_rating": 8.5},
            {"season_number": 3, "episode_count": 8, "avg_rating": 8.4},
            {"season_number": 4, "episode_count": 9, "avg_rating": 9.0}
        ]
    },
    {
        "id": "series-87108",
        "tmdb_id": 87108,
        "media_type": "series",
        "title": "Chernobyl",
        "overview": "The true story of one of the worst human-made catastrophes in history: the catastrophic nuclear plant explosion in Ukraine in April 1986.",
        "genres": ["Drama", "History"],
        "release_date": "2019-05-06",
        "poster_path": "/hlLXt2tOPT6RRnjiUmoxyG9LTFi.jpg",
        "backdrop_path": "/uL6Ad12Fe4KhRKVWZyfDGFf8gjh.jpg",
        "vote_average": 8.7,
        "vote_count": 6000,
        "runtime_minutes": 65,
        "trailer_youtube_key": "s9APLXM9Ei8",
        "cast": [
            {"name": "Jared Harris", "character": "Valery Legasov"},
            {"name": "Stellan Skarsgård", "character": "Boris Shcherbina"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 5, "avg_rating": 9.4}
        ]
    },

    # --- ANIME (Animation + Japanese Origin) ---
    {
        "id": "anime-1535",
        "tmdb_id": 1535,
        "media_type": "anime",
        "title": "Death Note",
        "overview": "Light Yagami, a brilliant high school student, finds a supernatural notebook that grants him the power to kill anyone whose name he writes in it. A psychological cat-and-mouse duel begins against the enigmatic detective L.",
        "genres": ["Animation", "Mystery", "Psychological", "Thriller"],
        "release_date": "2006-10-04",
        "poster_path": "/iigTJJskR1PcjjStqyox05zeE4C.jpg",
        "backdrop_path": "/7y992f5k9v01dC1b3vQG09fM.jpg",
        "vote_average": 8.6,
        "vote_count": 4000,
        "runtime_minutes": 23,
        "trailer_youtube_key": "NlJZ-YgAt-c",
        "cast": [
            {"name": "Mamoru Miyano", "character": "Light Yagami"},
            {"name": "Kappei Yamaguchi", "character": "L"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 37, "avg_rating": 8.8}
        ]
    },
    {
        "id": "anime-1429",
        "tmdb_id": 1429,
        "media_type": "anime",
        "title": "Attack on Titan",
        "overview": "After his hometown is destroyed and his mother is killed, young Eren Jaeger vows to cleanse the earth of the giant humanoid Titans that have brought humanity to the brink of extinction.",
        "genres": ["Animation", "Action", "Drama", "Fantasy"],
        "release_date": "2013-04-07",
        "poster_path": "/hTP1DtLGFamjfu8WqjnuQdP1n4i.jpg",
        "backdrop_path": "/71Xp8jB162oX3vP1b2vQG09fM.jpg",
        "vote_average": 8.7,
        "vote_count": 6100,
        "runtime_minutes": 24,
        "trailer_youtube_key": "MGRm4IzK1SQ",
        "cast": [
            {"name": "Yuki Kaji", "character": "Eren Jaeger"},
            {"name": "Yui Ishikawa", "character": "Mikasa Ackerman"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 25, "avg_rating": 8.6},
            {"season_number": 2, "episode_count": 12, "avg_rating": 8.7},
            {"season_number": 3, "episode_count": 22, "avg_rating": 9.2},
            {"season_number": 4, "episode_count": 28, "avg_rating": 9.4}
        ]
    },
    {
        "id": "anime-30984",
        "tmdb_id": 30984,
        "media_type": "anime",
        "title": "Steins;Gate",
        "overview": "Eccentric scientist Rintaro Okabe accidentally invents a microwave that can send text messages into the past, sparking a deadly battle against an oppressive organization seeking to control the timeline.",
        "genres": ["Animation", "Science Fiction", "Psychological", "Drama"],
        "release_date": "2011-04-06",
        "poster_path": "/5Uf2k7B3g1q2r4k6l8m9p0q1r.jpg",
        "backdrop_path": "/9p0q1r2k7B3g1q2r4k6l8m9p0q.jpg",
        "vote_average": 8.8,
        "vote_count": 1800,
        "runtime_minutes": 24,
        "trailer_youtube_key": "uMYhjVwp0Fk",
        "cast": [
            {"name": "Mamoru Miyano", "character": "Rintaro Okabe"},
            {"name": "Asami Imai", "character": "Kurisu Makise"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 24, "avg_rating": 9.1}
        ]
    },
    {
        "id": "anime-129",
        "tmdb_id": 129,
        "media_type": "anime",
        "title": "Spirited Away",
        "overview": "A young girl, Chihiro, becomes trapped in a strange world of spirits and gods. After her parents undergo a mysterious transformation, she must call upon the courage she never knew she had to free herself and her family.",
        "genres": ["Animation", "Family", "Fantasy"],
        "release_date": "2001-07-20",
        "poster_path": "/39wmItIWsg5sZMyRUHLkWBcuVCM.jpg",
        "backdrop_path": "/bXNvzjYE2rvtUwyP1Y3mZ9Q4u0.jpg",
        "vote_average": 8.5,
        "vote_count": 16000,
        "runtime_minutes": 125,
        "trailer_youtube_key": "ByXuk9QqQkk",
        "cast": [
            {"name": "Rumi Hiiragi", "character": "Chihiro Ogino"},
            {"name": "Miyu Irino", "character": "Haku"}
        ]
    },
    {
        "id": "anime-105248",
        "tmdb_id": 105248,
        "media_type": "anime",
        "title": "Cyberpunk: Edgerunners",
        "overview": "A street kid trying to survive in a technology and body modification-obsessed city of the future. Having everything to lose, he chooses to stay alive by becoming an edgerunner: a mercenary outlaw.",
        "genres": ["Animation", "Action", "Science Fiction", "Cyberpunk"],
        "release_date": "2022-09-13",
        "poster_path": "/amvLE4xN31p9jC1b3vQG09fM.jpg",
        "backdrop_path": "/8xN31p9jC1b3vQG09fM2r4k6l8.jpg",
        "vote_average": 8.6,
        "vote_count": 2100,
        "runtime_minutes": 25,
        "trailer_youtube_key": "JtqIas3bYhg",
        "cast": [
            {"name": "KENN", "character": "David Martinez"},
            {"name": "Aoi Yuuki", "character": "Lucy"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 10, "avg_rating": 8.9}
        ]
    },
    {
        "id": "anime-31911",
        "tmdb_id": 31911,
        "media_type": "anime",
        "title": "Fullmetal Alchemist: Brotherhood",
        "overview": "Two brothers search for a Philosopher's Stone after an attempt to revive their deceased mother goes awry and leaves them in damaged physical forms.",
        "genres": ["Animation", "Action", "Adventure", "Fantasy"],
        "release_date": "2009-04-05",
        "poster_path": "/5ZFUEOULaVml7p1wX2KL9SpDYBG.jpg",
        "backdrop_path": "/2xN31p9jC1b3vQG09fM2r4k6l8.jpg",
        "vote_average": 8.9,
        "vote_count": 2200,
        "runtime_minutes": 24,
        "trailer_youtube_key": "Bskk_gU89Uo",
        "cast": [
            {"name": "Romi Park", "character": "Edward Elric"},
            {"name": "Rie Kugimiya", "character": "Alphonse Elric"}
        ],
        "seasons": [
            {"season_number": 1, "episode_count": 64, "avg_rating": 9.2}
        ]
    },
    {
        "id": "anime-37854",
        "tmdb_id": 37854,
        "media_type": "anime",
        "title": "Your Name.",
        "overview": "High schoolers Mitsuha and Taki are complete strangers living separate lives in Tokyo and the mountains. But one night, they suddenly switch places and awaken in each other's bodies.",
        "genres": ["Animation", "Romance", "Drama", "Supernatural"],
        "release_date": "2016-08-26",
        "poster_path": "/q719jXXEzOoYaps6qFsRwaqPY4Y.jpg",
        "backdrop_path": "/7y992f5k9v01dC1b3vQG09fM.jpg",
        "vote_average": 8.5,
        "vote_count": 11000,
        "runtime_minutes": 106,
        "trailer_youtube_key": "xU47nhruN-Q",
        "cast": [
            {"name": "Ryunosuke Kamiki", "character": "Taki Tachibana"},
            {"name": "Mone Kamishiraishi", "character": "Mitsuha Miyamizu"}
        ]
    }
]


# TMDB Genre Map for resolving genre IDs to human-readable names
TMDB_GENRE_MAP: Dict[int, str] = {
    12: "Adventure",
    14: "Fantasy",
    16: "Animation",
    18: "Drama",
    27: "Horror",
    28: "Action",
    35: "Comedy",
    36: "History",
    37: "Western",
    53: "Thriller",
    80: "Crime",
    99: "Documentary",
    878: "Science Fiction",
    9648: "Mystery",
    10402: "Music",
    10749: "Romance",
    10751: "Family",
    10752: "War",
    10770: "TV Movie",
    10759: "Action & Adventure",
    10762: "Kids",
    10763: "News",
    10764: "Reality",
    10765: "Sci-Fi & Fantasy",
    10766: "Soap",
    10767: "Talk",
    10768: "War & Politics",
}


def resolve_genres(item: Dict[str, Any], is_anime_item: bool = False) -> List[str]:
    """Resolve genre IDs or objects to a list of readable genre names."""
    genres: List[str] = []
    if "genres" in item and isinstance(item["genres"], list):
        for g in item["genres"]:
            if isinstance(g, dict) and "name" in g:
                genres.append(g["name"])
            elif isinstance(g, str):
                genres.append(g)
    if "genre_ids" in item and isinstance(item["genre_ids"], list):
        for gid in item["genre_ids"]:
            name = TMDB_GENRE_MAP.get(gid)
            if name and name not in genres:
                genres.append(name)
    if is_anime_item:
        if "Animation" not in genres:
            genres.insert(0, "Animation")
        if "Anime" not in genres:
            genres.append("Anime")
    if not genres:
        genres = ["Drama", "Cinema"]
    return genres


def is_anime(item: Dict[str, Any]) -> bool:
    """Check if item matches Animation genre (16) and Japanese origin."""
    genre_ids = item.get("genre_ids", [])
    genres = item.get("genres", [])
    has_anim_id = 16 in genre_ids
    has_anim_name = any(
        (isinstance(g, dict) and g.get("id") == 16) or
        (isinstance(g, dict) and g.get("name", "").lower() == "animation") or
        (isinstance(g, str) and g.lower() == "animation")
        for g in genres
    )
    is_animation = has_anim_id or has_anim_name

    orig_lang = item.get("original_language", "")
    origin_country = item.get("origin_country", [])
    if isinstance(origin_country, str):
        origin_country = [origin_country]
    elif not isinstance(origin_country, list):
        origin_country = []

    is_japanese = (orig_lang == "ja") or ("JP" in origin_country)
    return is_animation and is_japanese


async def fetch_tmdb_catalog(read_token: str) -> List[Dict[str, Any]]:
    """
    Fetch live popular and top-rated catalog across Global and Indian Movies,
    TV/Web Series, and Japanese Anime directly from TMDB API.
    """
    settings = get_settings()
    headers = {
        "Authorization": f"Bearer {read_token}",
        "Accept": "application/json"
    }
    base_url = settings.TMDB_API_BASE_URL
    results: List[Dict[str, Any]] = []
    seen_ids = set()

    async with httpx.AsyncClient(headers=headers, timeout=15.0) as client:
        # 1. Movies (Global + Indian Popular, Top-Rated & Highly Voted)
        movie_endpoints = [
            f"{base_url}/movie/popular?page=1",
            f"{base_url}/movie/top_rated?page=1",
            # Indian Cinema (Acclaimed & Popular)
            f"{base_url}/discover/movie?with_origin_country=IN&sort_by=popularity.desc&page=1",
            f"{base_url}/discover/movie?with_origin_country=IN&sort_by=vote_average.desc&vote_count.gte=150&page=1",
            f"{base_url}/discover/movie?with_origin_country=IN&sort_by=vote_average.desc&vote_count.gte=150&page=2",
            f"{base_url}/discover/movie?with_origin_country=IN&sort_by=vote_count.desc&page=1"
        ]
        for url in movie_endpoints:
            try:
                resp = await client.get(url)
                if resp.status_code == 200:
                    data = resp.json()
                    for item in data.get("results", []):
                        tmdb_id = item["id"]
                        title = item.get("title") or item.get("original_title") or "Untitled Movie"
                        # Filter out non-cinematic live concert items
                        if "Tour - Live" in title or "Taylor Swift" in title:
                            continue

                        item_is_anime = is_anime(item)
                        media_type = "anime" if item_is_anime else "movie"
                        item_id = f"{media_type}-{tmdb_id}"
                        if item_id in seen_ids:
                            continue
                        seen_ids.add(item_id)

                        genres = resolve_genres(item, is_anime_item=item_is_anime)
                        vote_avg = round(float(item.get("vote_average", 7.0)), 1)
                        results.append({
                            "id": item_id,
                            "tmdb_id": tmdb_id,
                            "media_type": media_type,
                            "title": title,
                            "overview": item.get("overview", ""),
                            "genres": genres,
                            "release_date": item.get("release_date", ""),
                            "poster_path": item.get("poster_path", ""),
                            "backdrop_path": item.get("backdrop_path", ""),
                            "vote_average": vote_avg,
                            "vote_count": int(item.get("vote_count", 100)),
                            "runtime_minutes": 135 if media_type == "movie" else 24,
                            "trailer_youtube_key": "dQw4w9WgXcQ"
                        })
            except Exception as e:
                logger.warning("Error fetching TMDB movies from %s: %s", url, e)

        # 2. TV Series (Global + Indian Prestige Web Series & Shows)
        tv_endpoints = [
            f"{base_url}/tv/popular?page=1",
            f"{base_url}/tv/top_rated?page=1",
            # Indian Web Series & TV
            f"{base_url}/discover/tv?with_origin_country=IN&sort_by=popularity.desc&page=1",
            f"{base_url}/discover/tv?with_origin_country=IN&sort_by=vote_average.desc&vote_count.gte=50&page=1",
            f"{base_url}/discover/tv?with_origin_country=IN&sort_by=vote_count.desc&page=1"
        ]
        for url in tv_endpoints:
            try:
                resp = await client.get(url)
                if resp.status_code == 200:
                    data = resp.json()
                    for item in data.get("results", []):
                        tmdb_id = item["id"]
                        item_is_anime = is_anime(item)
                        media_type = "anime" if item_is_anime else "series"
                        item_id = f"{media_type}-{tmdb_id}"
                        if item_id in seen_ids:
                            continue
                        seen_ids.add(item_id)

                        genres = resolve_genres(item, is_anime_item=item_is_anime)
                        vote_avg = round(float(item.get("vote_average", 7.5)), 1)
                        title = item.get("name") or item.get("original_name") or "Untitled Series"
                        results.append({
                            "id": item_id,
                            "tmdb_id": tmdb_id,
                            "media_type": media_type,
                            "title": title,
                            "overview": item.get("overview", ""),
                            "genres": genres,
                            "release_date": item.get("first_air_date", ""),
                            "poster_path": item.get("poster_path", ""),
                            "backdrop_path": item.get("backdrop_path", ""),
                            "vote_average": vote_avg,
                            "vote_count": int(item.get("vote_count", 100)),
                            "runtime_minutes": 24 if media_type == "anime" else 45,
                            "trailer_youtube_key": "dQw4w9WgXcQ",
                            "seasons": [
                                {"season_number": 1, "episode_count": 8 if "IN" in item.get("origin_country", []) else 12, "avg_rating": vote_avg}
                            ]
                        })
            except Exception as e:
                logger.warning("Error fetching TMDB TV series from %s: %s", url, e)

        # 3. Dedicated Japanese Anime (TV & Movies, Popular & Top-Rated)
        anime_endpoints = [
            f"{base_url}/discover/tv?with_genres=16&with_original_language=ja&sort_by=popularity.desc&page=1",
            f"{base_url}/discover/tv?with_genres=16&with_original_language=ja&sort_by=vote_average.desc&vote_count.gte=200&page=1",
            f"{base_url}/discover/movie?with_genres=16&with_original_language=ja&sort_by=vote_average.desc&vote_count.gte=100&page=1"
        ]
        for url in anime_endpoints:
            try:
                resp = await client.get(url)
                if resp.status_code == 200:
                    data = resp.json()
                    for item in data.get("results", []):
                        tmdb_id = item["id"]
                        item_id = f"anime-{tmdb_id}"
                        if item_id in seen_ids:
                            continue
                        seen_ids.add(item_id)

                        genres = resolve_genres(item, is_anime_item=True)
                        vote_avg = round(float(item.get("vote_average", 8.0)), 1)
                        title = item.get("name") or item.get("title") or item.get("original_name") or item.get("original_title") or "Untitled Anime"
                        rel_date = item.get("first_air_date") or item.get("release_date") or ""
                        results.append({
                            "id": item_id,
                            "tmdb_id": tmdb_id,
                            "media_type": "anime",
                            "title": title,
                            "overview": item.get("overview", ""),
                            "genres": genres,
                            "release_date": rel_date,
                            "poster_path": item.get("poster_path", ""),
                            "backdrop_path": item.get("backdrop_path", ""),
                            "vote_average": vote_avg,
                            "vote_count": int(item.get("vote_count", 150)),
                            "runtime_minutes": 24,
                            "trailer_youtube_key": "dQw4w9WgXcQ",
                            "seasons": [
                                {"season_number": 1, "episode_count": 12, "avg_rating": vote_avg}
                            ]
                        })
            except Exception as e:
                logger.warning("Error fetching TMDB Anime from %s: %s", url, e)

    logger.info("Fetched %d raw unique items from TMDB across Movies, TV Series, and Anime.", len(results))
    return results


def merge_catalogs(existing: List[Dict[str, Any]], fetched: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Merge fetched TMDB items with existing seed cache, preserving enriched curated fields."""
    merged: Dict[str, Dict[str, Any]] = {}

    # First add all existing items
    for item in existing:
        merged[item["id"]] = dict(item)

    # Then merge or add fetched items
    for item in fetched:
        item_id = item["id"]
        if item_id in merged:
            curr = merged[item_id]
            # Preserve rich curated fields (cast, trailer, multi-season breakdowns)
            if "cast" in curr and curr["cast"]:
                item["cast"] = curr["cast"]
            if "trailer_youtube_key" in curr and curr["trailer_youtube_key"] and curr["trailer_youtube_key"] != "dQw4w9WgXcQ":
                item["trailer_youtube_key"] = curr["trailer_youtube_key"]
            if "seasons" in curr and len(curr["seasons"]) > 1:
                item["seasons"] = curr["seasons"]
            curr.update(item)
        else:
            merged[item_id] = item

    merged_list = list(merged.values())
    movies = [x for x in merged_list if x.get("media_type") == "movie"]
    series = [x for x in merged_list if x.get("media_type") == "series"]
    anime = [x for x in merged_list if x.get("media_type") == "anime"]

    logger.info(
        "Merged catalog: %d total items (Movies: %d, TV Series: %d, Anime: %d)",
        len(merged_list), len(movies), len(series), len(anime)
    )
    return merged_list


def get_cache_save_paths() -> List[str]:
    """Find all potential locations for seed_cache.json in the repo."""
    paths = [
        os.path.abspath("seed_cache.json"),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "seed_cache.json")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "seed_cache.json"))
    ]
    if os.path.exists("backend"):
        paths.append(os.path.abspath("backend/seed_cache.json"))
    return list(dict.fromkeys(paths))


def save_seed_cache(items: List[Dict[str, Any]], filepath: Optional[str] = None):
    """Save items list to local JSON cache across all relevant repo paths."""
    target_paths = [filepath] if filepath else get_cache_save_paths()
    for path in target_paths:
        try:
            parent_dir = os.path.dirname(path)
            if parent_dir and not os.path.exists(parent_dir):
                os.makedirs(parent_dir, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(items, f, indent=2, ensure_ascii=False)
            logger.info("Saved %d items to seed cache at %s", len(items), path)
        except Exception as e:
            logger.warning("Failed saving cache to %s: %s", path, e)


def load_seed_cache(filepath: str = "seed_cache.json") -> List[Dict[str, Any]]:
    """Load cached items from disk or fallback to built-in curated data."""
    candidate_paths = [
        filepath,
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "seed_cache.json")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "seed_cache.json")),
        "backend/seed_cache.json"
    ]
    for path in candidate_paths:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and len(data) > 0:
                        logger.info("Loaded %d items from %s", len(data), path)
                        return data
            except Exception as e:
                logger.warning("Failed to read %s: %s", path, e)
    return CURATED_SEED_DATA


def seed_chromadb(items: List[Dict[str, Any]]) -> int:
    """Populate ChromaDB collection with vector embeddings for all media items."""
    collection = get_media_collection()
    logger.info("Generating embeddings and populating ChromaDB for %d items...", len(items))

    ids = []
    embeddings = []
    metadatas = []
    documents = []

    for item in items:
        item_id = str(item.get("id", item.get("tmdb_id")))
        title = item.get("title", "")
        overview = item.get("overview", "")
        genres = item.get("genres", [])
        media_type = item.get("media_type", "movie")
        vote_avg = float(item.get("vote_average", 0.0))
        runtime = int(item.get("runtime_minutes", 100))

        # Vectorize using CPU model
        vec = encode_media(title, overview, genres, media_type)

        doc_text = f"{title}. {media_type.title()}. {', '.join(genres)}. {overview}"
        metadata = {
            "tmdb_id": int(item.get("tmdb_id", 0)),
            "media_type": media_type,
            "title": title,
            "genres": ", ".join(genres),
            "vote_average": vote_avg,
            "runtime_minutes": runtime,
            "poster_path": item.get("poster_path", "")
        }

        ids.append(item_id)
        embeddings.append(vec)
        metadatas.append(metadata)
        documents.append(doc_text)

    # Upsert into ChromaDB
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        metadatas=metadatas,
        documents=documents
    )
    logger.info("Successfully seeded %d items into ChromaDB collection '%s'.", len(ids), collection.name)
    return len(ids)


async def run_seeding(force_refresh: bool = False) -> int:
    """Main orchestrator for vector seeding."""
    settings = get_settings()

    # Always load existing cached items first
    base_items = load_seed_cache()

    # When TMDB_READ_TOKEN is present in .env, fetch live catalog and merge
    if settings.TMDB_READ_TOKEN:
        logger.info("TMDB_READ_TOKEN detected. Fetching live popular & top-rated catalog directly from TMDB...")
        try:
            live_items = await fetch_tmdb_catalog(settings.TMDB_READ_TOKEN)
            if live_items:
                items = merge_catalogs(base_items, live_items)
            else:
                logger.warning("No items returned from TMDB API. Retaining base catalog.")
                items = base_items
        except Exception as exc:
            logger.error("Error during live TMDB fetch: %s. Retaining base catalog.", exc)
            items = base_items
    else:
        logger.info("No TMDB_READ_TOKEN configured. Using local seed data.")
        items = base_items

    # Persist the merged catalog to seed cache files
    save_seed_cache(items)

    # Vectorize and seed into ChromaDB
    count = seed_chromadb(items)
    return count


if __name__ == "__main__":
    import asyncio
    asyncio.run(run_seeding())
