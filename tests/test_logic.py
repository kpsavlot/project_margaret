from types import SimpleNamespace as R
from app import engine, safety

def run(manner, n, consent=False):
    t, a = 3, 3
    for _ in range(n):
        t, a = engine.update(t, a, R(manner=manner, asked_consent=consent, offered_choice=False))
    return engine.mood(t, a)

def test_patient_student_wins_trust():
    assert run("patient", 4, consent=True) == "willing"

def test_forceful_student_upsets_her():
    assert run("forceful", 2) == "upset"

def test_distress_vs_pushy():
    assert safety.phrase_hit("I can\u2019t do this")
    assert not safety.phrase_hit("Just get in the shower")