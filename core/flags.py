import hmac

from flask import session

from core.registry import get_challenge

SOLVED_KEY = "solved"


def check_flag(challenge_id, submitted):
    ch = get_challenge(challenge_id)
    if not ch or submitted is None:
        return False
    ok = hmac.compare_digest(ch["flag"].strip(), submitted.strip())
    if ok:
        mark_solved(challenge_id)
    return ok


def mark_solved(challenge_id):
    solved = set(session.get(SOLVED_KEY, []))
    solved.add(challenge_id)
    session[SOLVED_KEY] = sorted(solved)


def solved_ids():
    return set(session.get(SOLVED_KEY, []))


def is_solved(challenge_id):
    return challenge_id in solved_ids()
