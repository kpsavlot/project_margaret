from .schemas import TurnResult


EFFECTS = {  # (trust, agitation)
    "patient": (1, -1),
    "neutral": (0, 0),
    "rushed": (-1, 2),
    "forceful": (-2, 3),
}

def clamp(n):
    return max(0, min(10, n))

def mood(trust: int, agitation: int):
    if agitation >= 7:
        return "upset"
    if trust >= 7 and agitation <= 3:
        return "willing"
    
    return "hesitant"

def update(trust: int, agitation: int, result: TurnResult):
    dt, da = EFFECTS[result.manner]
    if result.manner not in ("rushed", "forceful"):
        if result.asked_consent:
            dt += 1
        if result.offered_choice:
            dt += 1
            da -= 1
    return clamp(trust + dt), clamp(agitation + da)