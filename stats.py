from sqlalchemy.orm import Session
from models import MatchResult
from player_models import Player


# -------------------------
# PLAYER STATS CALCULATOR
# -------------------------
def get_player_stats(db: Session, player_name: str):
    results = db.query(MatchResult).filter(
        MatchResult.name == player_name
    ).all()

    if not results:
        return None

    games_played = len(results)
    total_kills = sum(r.kills for r in results)
    kills_per_game = total_kills / games_played

    avg_placement = sum(r.placement for r in results) / games_played

    avg_rating = sum(r.score for r in results) / games_played

    last_10 = results[-10:]
    last_10_rating = sum(r.score for r in last_10) / len(last_10)

    return {
        "player": player_name,
        "games_played": games_played,
        "total_kills": total_kills,
        "kills_per_game": round(kills_per_game, 2),
        "avg_placement": round(avg_placement, 2),
        "chronos_rating_all_time": round(avg_rating, 2),
        "chronos_rating_last_10": round(last_10_rating, 2)
    }