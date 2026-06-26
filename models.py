from sqlalchemy import Column, Integer, String, Float
from database import Base


class MatchResult(Base):
    __tablename__ = "match_results"

    id = Column(Integer, primary_key=True, index=True)

    # THIS is your match grouping system
    match_id = Column(String, index=True)

    name = Column(String)
    placement = Column(Integer)
    kills = Column(Integer)
    players = Column(Integer)

    score = Column(Float)


class GameCounter(Base):
    __tablename__ = "game_counter"

    id = Column(Integer, primary_key=True, index=True)
    count = Column(Integer)