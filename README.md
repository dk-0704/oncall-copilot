# OnCall Copilot: Requirements

## Functional (what it must do)
1. Read an alert and the related logs.
2. Find the most likely root cause, not just the symptoms.
3. Show the evidence: quote the exact log lines.
4. Suggest the next step (e.g. "consider rolling back v2.3.1").
5. Say "I don't know" when the evidence isn't there.
6. Never take an action (restart, rollback) without human approval.

## Non-functional (how well it must do it)
- Fast: an answer in under 1 minute (it's 3 AM, every minute costs money).
- Cheap: under $0.05 per incident.
- Safe: read-only by default; risky actions need approval.
- Private: no passwords or customer data sent to the AI.
- Reliable: still useful if one data source is down.
- Honest: no made-up root causes.