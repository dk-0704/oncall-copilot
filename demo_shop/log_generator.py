# ============================================================
# 🧠 CONCEPTS USED IN THIS FILE
#   - Logs: lines an app writes about what it is doing (the patient's diary)
#   - Log levels: INFO (all good), WARN (hmm), ERROR (something broke)
#   - Incident: something broke in a live app
#   - Symptom vs root cause: what you SEE vs WHY it happened
#   - Signal vs noise: the few useful lines hidden in thousands of normal ones
#   - Reproducible test data: a fixed random seed gives the same logs every run
# ============================================================

import random
from datetime import datetime, timedelta
from pathlib import Path

# 🧠 Concept: reproducible test data. Same seed = same "random" logs every time,
# so your results (and your posts) can be repeated exactly.
random.seed(42)

OUTPUT = Path("data/logs/checkout.log")
TOTAL_LINES = 20_000
START = datetime(2026, 12, 2, 2, 30, 0)   # 02:30 AM
DEPLOY_TIME = START + timedelta(minutes=28)   # 02:58: a new version goes out
INCIDENT_TIME = START + timedelta(minutes=30)  # 03:00: things start breaking
SECONDS_PER_LINE = 3600 / TOTAL_LINES          # spread lines over 1 hour


def request_id():
    return "req-" + "".join(random.choices("abcdef0123456789", k=8))


def normal_line(ts):
    # 🧠 Concept: noise. Most log lines are normal and say "all good".
    latency = random.randint(80, 250)
    return f"{ts} INFO  checkout-service {request_id()} POST /checkout status=200 latency_ms={latency}"


def background_noise(ts):
    # 🧠 Concept: noise that LOOKS scary but isn't the real problem (red herrings).
    return random.choice([
        f"{ts} WARN  checkout-service cache miss key=cart:{random.randint(1000, 9999)}",
        f"{ts} WARN  payment-client retrying request attempt=2 reason=timeout",
        f"{ts} INFO  checkout-service health check ok",
    ])


def incident_line(ts):
    # 🧠 Concept: symptoms. These show THAT it's broken, not WHY.
    return random.choice([
        f"{ts} ERROR checkout-service {request_id()} POST /checkout status=500 latency_ms={random.randint(5000, 9000)}",
        f"{ts} ERROR checkout-service db connection pool exhausted (in_use=10 max=10) waited_ms=5000",
        f"{ts} ERROR checkout-service {request_id()} timeout acquiring db connection",
    ])


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    deploy_logged = False

    for i in range(TOTAL_LINES):
        t = START + timedelta(seconds=i * SECONDS_PER_LINE)
        ts = t.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

        # 🧠 Concept: root cause. ONE line, written once, half an hour before
        # the end of the file. Easy to miss among 20,000 lines!
        if not deploy_logged and t >= DEPLOY_TIME:
            lines.append(f"{ts} INFO  deployer checkout-service v2.3.1 deployed config_change=db_pool_max:50->10")
            deploy_logged = True
            continue

        roll = random.random()
        if t >= INCIDENT_TIME and roll < 0.35:
            lines.append(incident_line(ts))      # after 03:00, ~35% of lines are errors
        elif roll < 0.45:
            lines.append(background_noise(ts))
        else:
            lines.append(normal_line(ts))

    OUTPUT.write_text("\n".join(lines) + "\n")
    errors = sum(" ERROR " in l for l in lines)
    print(f"Wrote {len(lines):,} log lines to {OUTPUT}")
    print(f"ERROR lines: {errors:,} | Root-cause lines: 1 (can you find it?)")


if __name__ == "__main__":
    main()