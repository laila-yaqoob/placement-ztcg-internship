#!/usr/bin/env python3
"""Generate synthetic auth/HTTP telemetry (JSON Lines) for security training."""
import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

USERS = ["alice", "bob", "carol", "dave", "erin", "frank"]
PATHS = ["/", "/login", "/dashboard", "/api/profile", "/api/orders"]
ADMIN_PATHS = ["/admin", "/admin/users", "/api/admin/roles", "/api/admin/export"]
NORMAL_IPS = [f"192.0.2.{i}" for i in range(1, 51)]        # documentation ranges
ATTACK_IPS = [f"203.0.113.{i}" for i in range(1, 11)]
START = datetime(2026, 1, 1, tzinfo=timezone.utc)


def event(ts, kind, user, ip, method, path, status, label):
    return {"timestamp": ts, "type": kind, "user": user, "src_ip": ip,
            "method": method, "path": path, "status": status, "label": label}


def normal(rng, ts):
    user, ip = rng.choice(USERS), rng.choice(NORMAL_IPS)
    if rng.random() < 0.3:
        status = 200 if rng.random() < 0.95 else 401
        return event(ts, "auth", user, ip, "POST", "/login", status, "normal")
    return event(ts, "http", user, ip, "GET", rng.choice(PATHS),
                 rng.choice([200] * 18 + [304, 404]), "normal")


def brute_force(rng, ts):
    user, ip = rng.choice(USERS), rng.choice(ATTACK_IPS)
    return [event(ts + timedelta(seconds=i), "auth", user, ip, "POST", "/login",
                  401, "brute_force") for i in range(rng.randint(30, 60))]


def priv_esc(rng, ts):
    user, ip = rng.choice(USERS), rng.choice(ATTACK_IPS)
    return [event(ts + timedelta(seconds=i * 3), "http", user, ip,
                  rng.choice(["GET", "POST"]), path, 403, "privilege_escalation")
            for i, path in enumerate(ADMIN_PATHS)]


def generate(total=10_000, seed=42, bursts=12, probes=25):
    rng = random.Random(seed)
    span = 24 * 3600

    def when():
        return START + timedelta(seconds=rng.randrange(span))

    events = []
    for _ in range(bursts):
        events += brute_force(rng, when())
    for _ in range(probes):
        events += priv_esc(rng, when())
    if len(events) > total:
        raise ValueError("total is too small for the requested attacks")
    events += [normal(rng, when()) for _ in range(total - len(events))]
    events.sort(key=lambda e: e["timestamp"])
    for e in events:
        e["timestamp"] = e["timestamp"].isoformat()
    return events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--count", type=int, default=10_000)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--out", default="logs/synthetic.jsonl")
    a = p.parse_args()
    events = generate(a.count, a.seed)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(e) + "\n" for e in events))
    print(f"Wrote {len(events)} events to {out}")


if __name__ == "__main__":
    main()
