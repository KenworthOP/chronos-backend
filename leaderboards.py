from fastapi import APIRouter
from database import SessionLocal
from models import MatchResult

router = APIRouter()


# -------------------------
# LEADERBOARD #1: AVERAGE RATING
# -------------------------
@router.get("/leaderboard/rating")
def leaderboard_rating():
    db = SessionLocal()
    results = db.query(MatchResult).all()
    db.close()

    player_data = {}

    for r in results:
        if r.name not in player_data:
            player_data[r.name] = {
                "total_score": 0,
                "games": 0
            }

        player_data[r.name]["total_score"] += r.score
        player_data[r.name]["games"] += 1

    leaderboard = []

    for name, data in player_data.items():
        avg_rating = data["total_score"] / data["games"]

        leaderboard.append({
            "name": name,
            "average_rating": round(avg_rating, 2),
            "games_played": data["games"]
        })

    leaderboard.sort(key=lambda x: x["average_rating"], reverse=True)

    return {"leaderboard": leaderboard}


# -------------------------
# LEADERBOARD #2: KILLS PER GAME
# -------------------------
@router.get("/leaderboard/kills_per_game")
def leaderboard_kills_per_game():
    db = SessionLocal()
    results = db.query(MatchResult).all()
    db.close()

    player_data = {}

    for r in results:
        if r.name not in player_data:
            player_data[r.name] = {
                "kills": 0,
                "games": 0
            }

        player_data[r.name]["kills"] += r.kills
        player_data[r.name]["games"] += 1

    leaderboard = []

    for name, data in player_data.items():
        kpg = data["kills"] / data["games"]

        leaderboard.append({
            "name": name,
            "kills_per_game": round(kpg, 2),
            "total_kills": data["kills"],
            "games_played": data["games"]
        })

    leaderboard.sort(key=lambda x: x["kills_per_game"], reverse=True)

    return {"leaderboard": leaderboard}


# -------------------------
# LEADERBOARD #3: AVG PLACEMENT
# -------------------------
@router.get("/leaderboard/avg_placement")
def leaderboard_avg_placement():
    db = SessionLocal()
    results = db.query(MatchResult).all()
    db.close()

    player_data = {}

    for r in results:
        if r.name not in player_data:
            player_data[r.name] = {
                "placement_sum": 0,
                "games": 0
            }

        player_data[r.name]["placement_sum"] += r.placement
        player_data[r.name]["games"] += 1

    leaderboard = []

    for name, data in player_data.items():
        avg_place = data["placement_sum"] / data["games"]

        leaderboard.append({
            "name": name,
            "average_placement": round(avg_place, 2),
            "games_played": data["games"]
        })

    # lower is better (1st place is best)
    leaderboard.sort(key=lambda x: x["average_placement"])

    return {"leaderboard": leaderboard}