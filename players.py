from fastapi import APIRouter, Depends
from database import SessionLocal, engine, Base
from player_models import Player
from models import MatchResult
from auth import verify_admin

Base.metadata.create_all(bind=engine)

router = APIRouter()


# -------------------------
# ADD PLAYER (ADMIN ONLY)
# -------------------------
@router.post("/players")
def add_player(
    name: str,
    admin: None = Depends(verify_admin)
):
    db = SessionLocal()

    existing = db.query(Player).filter(Player.name == name).first()
    if existing:
        db.close()
        return {"error": "Player already exists"}

    player = Player(name=name)
    db.add(player)
    db.commit()
    db.refresh(player)
    db.close()

    return {"message": "Player added", "name": name}


# -------------------------
# LIST PLAYERS
# -------------------------
@router.get("/players")
def list_players():
    db = SessionLocal()

    players = db.query(Player).all()

    db.close()

    return {
        "players": [
            {"id": p.id, "name": p.name}
            for p in players
        ]
    }


# -------------------------
# DELETE PLAYER
# -------------------------
@router.delete("/players/{player_id}")
def delete_player(
    player_id: int,
    admin: None = Depends(verify_admin)
):
    db = SessionLocal()

    player = db.query(Player).filter(Player.id == player_id).first()

    if not player:
        db.close()
        return {"error": "Player not found"}

    db.delete(player)
    db.commit()
    db.close()

    return {"message": "Player deleted", "id": player_id}


# -------------------------
# RENAME PLAYER
# -------------------------
@router.put("/players/{old_name}/rename")
def rename_player(
    old_name: str,
    new_name: str,
    admin: None = Depends(verify_admin)
):
    db = SessionLocal()

    existing = db.query(Player).filter(Player.name == new_name).first()
    if existing:
        db.close()
        return {"error": "New name already exists"}

    player = db.query(Player).filter(Player.name == old_name).first()
    if not player:
        db.close()
        return {"error": "Player not found"}

    player.name = new_name

    matches = db.query(MatchResult).filter(
        MatchResult.name == old_name
    ).all()

    for m in matches:
        m.name = new_name

    db.commit()
    db.close()

    return {
        "message": f"{old_name} renamed to {new_name}"
    }


# -------------------------
# PLAYER PROFILE
# -------------------------
@router.get("/players/{player_name}")
def get_player_profile(player_name: str):
    db = SessionLocal()

    results = db.query(MatchResult).filter(
        MatchResult.name == player_name
    ).all()

    db.close()

    if not results:
        return {"error": "Player not found or no matches played"}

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