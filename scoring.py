import math

def calculate_score(placement: int, kills: int, players: int) -> float:
    base = 85 - ((placement - 1) / (players - 1)) * 35
    kill_bonus = 15.34 * (1 - math.exp(-kills / 9))
    score = base + kill_bonus
    return max(50.0, min(99.9, score))