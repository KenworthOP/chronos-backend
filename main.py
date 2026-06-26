from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from scoring import calculate_score
from database import engine, Base, SessionLocal
from models import MatchResult, GameCounter

from players import router as players_router
from leaderboards import router as leaderboard_router

from fastapi import FastAPI, Depends
from auth import verify_admin

app = FastAPI()

# -------------------------
# CORS
# -------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# create tables
Base.metadata.create_all(bind=engine)

# routers
app.include_router(players_router)
app.include_router(leaderboard_router)


# -------------------------
# PLAYER RESULT SCHEMA
# -------------------------
class PlayerResult(BaseModel):
    name: str
    placement: int
    kills: int
    players: int


# -------------------------
# MATCH EDIT SCHEMA (STEP 1 ADDITION)
# -------------------------
class MatchEdit(BaseModel):
    match_id: str
    name: str
    placement: int | None = None
    kills: int | None = None


# -------------------------
# HEALTH CHECK
# -------------------------
@app.get("/")
def home():
    return {"status": "Chronos API running"}

@app.get("/admin/check")
def admin_check(admin: None = Depends(verify_admin)):
    return {"message": "Admin verified"}

# -------------------------
# SCORE MATCH (FIXED CORE ENGINE)
# -------------------------
@app.post("/score")
def score_match(
    results: list[PlayerResult],
    admin: None = Depends(verify_admin)
):
    db = SessionLocal()

    counter = db.query(GameCounter).first()

    if not counter:
        counter = GameCounter(count=1)
        db.add(counter)
    else:
        counter.count += 1

    db.commit()
    db.refresh(counter)

    match_id = f"Game {counter.count}"

    output = []

    for r in results:
        score = calculate_score(r.placement, r.kills, r.players)

        entry = MatchResult(
            match_id=match_id,
            name=r.name,
            placement=r.placement,
            kills=r.kills,
            players=r.players,
            score=score
        )

        db.add(entry)

        output.append({
            "name": r.name,
            "placement": r.placement,
            "kills": r.kills,
            "score": round(score, 2)
        })

    db.commit()
    db.close()

    return {
        "message": "Match saved",
        "match_id": match_id,
        "results": output
    }


# -------------------------
# MATCH HISTORY (ALL MATCHES)
# -------------------------
@app.get("/matches")
def get_matches():
    db = SessionLocal()

    results = db.query(MatchResult).all()

    db.close()

    matches = []

    for r in results:
        matches.append({
            "match_id": r.match_id,
            "name": r.name,
            "placement": r.placement,
            "kills": r.kills,
            "players": r.players,
            "score": r.score if r.score is not None else 0
        })

    return {"matches": matches}


# -------------------------
# SINGLE MATCH HISTORY
# -------------------------
@app.get("/history/{match_id}")
def get_game_history(match_id: str):
    db = SessionLocal()

    results = db.query(MatchResult).filter(
        MatchResult.match_id == match_id
    ).all()

    db.close()

    return {
        "match_id": match_id,
        "results": [
            {
                "name": r.name,
                "placement": r.placement,
                "kills": r.kills,
                "players": r.players,
                "score": r.score
            }
            for r in results
        ]
    }


# -------------------------
# DELETE MATCH
# -------------------------
@app.delete("/matches/{match_id}")
def delete_match(
    match_id: str,
    admin: None = Depends(verify_admin)
):
    db = SessionLocal()

    results = db.query(MatchResult).filter(
        MatchResult.match_id == match_id
    ).all()

    if not results:
        db.close()
        return {"error": "Match not found"}

    for r in results:
        db.delete(r)

    db.commit()
    db.close()

    return {"message": f"{match_id} deleted"}


# -------------------------
# RESET ALL
# -------------------------
@app.post("/reset-all")
def reset_all(
    admin: None = Depends(verify_admin)
):
    db = SessionLocal()

    counter = db.query(GameCounter).first()
    if counter:
        counter.count = 0

    db.query(MatchResult).delete()

    db.commit()
    db.close()

    return {"message": "full reset complete"}


# -------------------------
# PLAYER STATS
# -------------------------
@app.get("/players/{name}/stats")
def player_stats(name: str):
    db = SessionLocal()

    matches = db.query(MatchResult).filter(
        MatchResult.name == name
    ).all()

    db.close()

    if not matches:
        return {"error": "Player not found"}

    total_matches = len(matches)
    total_kills = sum(m.kills for m in matches)
    avg_kills = total_kills / total_matches
    avg_placement = sum(m.placement for m in matches) / total_matches
    best_score = max(m.score for m in matches)
    total_wins = sum(1 for m in matches if m.placement == 1)
    win_rate = total_wins / total_matches

    return {
    "name": name,
    "total_matches": total_matches,
    "total_kills": total_kills,
    "avg_kills": avg_kills,
    "avg_placement": avg_placement,
    "best_score": best_score,

    "total_wins": total_wins,
    "win_rate": win_rate,

    # ✅ ADD THESE (frontend expects them)
    "avg_score": sum(m.score for m in matches) / total_matches,
    "avg_score_last10": sum(m.score for m in matches[-10:]) / min(10, total_matches),

    "history": [
        {
            "match_id": m.match_id,
            "placement": m.placement,
	    "players": m.players,
            "kills": m.kills,
            "score": m.score
        }
        for m in matches[-10:]
    ]
}


# -------------------------
# LEADERBOARD
# -------------------------
@app.get("/leaderboard")
def leaderboard():
    db = SessionLocal()

    players = db.query(MatchResult.name).distinct().all()

    results = []

    for (name,) in players:
        matches = db.query(MatchResult).filter(MatchResult.name == name).all()

        total = len(matches)
        avg_score = sum(m.score for m in matches) / total
        total_kills = sum(m.kills for m in matches)
        wins = len([m for m in matches if m.placement == 1])

        results.append({
    		"name": name,
    		"avg_score": avg_score,
    		"avg_score_last10": sum(m.score for m in matches[-10:]) / min(10, total),
    		"total_kills": total_kills,
    		"matches": total,
    		"avg_placement": sum(m.placement for m in matches) / total,
    		"win_rate": wins / total
	})

    results.sort(key=lambda x: x["avg_score"], reverse=True)

    db.close()

    return {"leaderboard": results}


# -------------------------
# MATCH EDIT ENDPOINT (STEP 2 ADDITION)
# -------------------------
@app.put("/matches/edit")
def edit_match(
    data: MatchEdit,
    admin: None = Depends(verify_admin)
):
    db = SessionLocal()

    entry = db.query(MatchResult).filter(
        MatchResult.match_id == data.match_id,
        MatchResult.name == data.name
    ).first()

    if not entry:
        db.close()
        return {"error": "Match entry not found"}

    if data.placement is not None:
        entry.placement = data.placement

    if data.kills is not None:
        entry.kills = data.kills

    entry.score = calculate_score(
        entry.placement,
        entry.kills,
        entry.players
    )

    db.commit()
    db.close()

    return {
        "message": "match entry updated",
        "match_id": data.match_id,
        "name": data.name
    }