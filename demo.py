"""Writes a made-up Claude Code session, for screenshots and for trying CarryCost safely."""
import json
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

SID = "00000000-0000-4000-8000-000000000001"
CWD = "/home/dev/acme-shop"


def write_demo():
    root = Path(tempfile.mkdtemp(prefix="carrycost-demo-"))
    proj = root / "projects" / "-home-dev-acme-shop"
    subdir = proj / SID / "subagents"
    subdir.mkdir(parents=True)
    start = datetime.now(timezone.utc) - timedelta(minutes=14)
    counter = [0]

    def stamp(sec):
        return (start + timedelta(seconds=sec)).isoformat().replace("+00:00", "Z")

    def prompt(sec, text):
        return {"type": "user", "cwd": CWD, "timestamp": stamp(sec), "message": {"content": text}}

    def turn(sec, model, tool=None, inp=None, size=0, error=False, text=None, effort="high", took=6, tool_id=None):
        counter[0] += 1
        n = counter[0]
        tool_id = tool_id or f"toolu_{n}"
        content = [{"type": "tool_use", "id": tool_id, "name": tool, "input": inp}] if tool else [{"type": "text", "text": text}]
        usage = {"input_tokens": 900, "output_tokens": 700 + n * 13 % 900, "cache_read_input_tokens": 18000 + n * 2300,
                 "cache_creation_input_tokens": 3500}
        rows = [{"type": "assistant", "cwd": CWD, "timestamp": stamp(sec), "effort": effort,
                 "message": {"id": f"msg_{n}", "model": model, "usage": usage, "content": content,
                             "stop_reason": "tool_use" if tool else "end_turn"}}]
        if tool and size:
            body = error if isinstance(error, str) else "x" * size
            rows.append({"type": "user", "cwd": CWD, "timestamp": stamp(sec + took), "message": {"content": [
                {"type": "tool_result", "tool_use_id": tool_id, "is_error": bool(error), "content": body}]}})
        return rows

    opus, sonnet, haiku = "claude-opus-5-6", "claude-sonnet-5-6", "claude-haiku-5-5"
    failure = "FAILED tests/test_checkout.py::test_coupon - AssertionError: 90 != 81 " * 60
    read = lambda f: {"file_path": f"{CWD}/{f}"}

    main = [prompt(0, "Coupons are applied twice at checkout. Find the cause, fix it and add a test.")]
    main += turn(8, opus, "Read", read("src/checkout/cart.py"), 34000)
    main += turn(25, opus, "Agent", {"subagent_type": "Explore", "description": "Trace coupon code paths",
                                     "prompt": "Find every place a coupon discount is applied."}, tool_id="toolu_explore")
    main.append({"type": "user", "cwd": CWD, "timestamp": stamp(190), "message": {"content": [
        {"type": "tool_result", "tool_use_id": "toolu_explore", "content": "Applied in cart.py and pricing.py."}]},
        "toolUseResult": {"agentId": "explore1", "status": "completed", "totalDurationMs": 160000}})
    main += turn(200, opus, "Read", read("src/checkout/pricing.py"), 21000)
    main += turn(230, opus, "Bash", {"command": "pytest -q"}, 64000, error=failure, took=30)
    main += turn(280, opus, "Edit", read("src/checkout/pricing.py"), 400)
    main += turn(300, opus, "Bash", {"command": "pytest -q"}, 64000, error=failure, took=30)
    main += turn(345, opus, "Agent", {"subagent_type": "worker", "description": "Add regression test",
                                      "prompt": "Add a test proving a coupon applies once."}, tool_id="toolu_worker")
    main.append({"type": "user", "cwd": CWD, "timestamp": stamp(560), "message": {"content": [
        {"type": "tool_result", "tool_use_id": "toolu_worker", "content": "Test added and passing."}]},
        "toolUseResult": {"agentId": "worker1", "status": "completed", "totalDurationMs": 215000}})
    main += turn(575, opus, "Read", read("src/checkout/cart.py"), 34000)
    main += turn(600, opus, "Grep", {"pattern": "apply_coupon", "path": f"{CWD}/src"}, 2600)
    main += turn(640, opus, "Edit", read("src/checkout/cart.py"), 400)
    main += turn(680, opus, "Bash", {"command": "pytest -q"}, 3200, took=25)
    for i in range(5):
        main += turn(720 + i * 12, opus, "Grep", {"pattern": f"coupon_{i}", "path": f"{CWD}/src"}, 1800)
    main += turn(800, opus, text="Fixed: the discount was applied in both cart.py and pricing.py. It now applies once.")

    subs = {
        "explore1": ("Explore", "toolu_explore", "Trace coupon code paths",
                     [prompt(30, "Find every place a coupon discount is applied.")]
                     + turn(40, haiku, "Grep", {"pattern": "coupon"}, 9000, effort="low")
                     + turn(70, haiku, "Read", read("src/checkout/cart.py"), 34000, effort="low")
                     + turn(110, haiku, "Read", read("src/checkout/pricing.py"), 21000, effort="low")
                     + turn(180, haiku, text="Applied in cart.py and pricing.py.", effort="low")),
        "worker1": ("worker", "toolu_worker", "Add regression test",
                    [prompt(350, "Add a test proving a coupon applies once.")]
                    + turn(360, sonnet, "Read", read("tests/test_checkout.py"), 26000, effort="medium")
                    + turn(420, sonnet, "Edit", read("tests/test_checkout.py"), 400, effort="medium")
                    + turn(460, sonnet, "Bash", {"command": "pytest tests/test_checkout.py"}, 5200, effort="medium")
                    + turn(550, sonnet, text="Test added and passing.", effort="medium")),
    }

    def dump(path, rows):
        path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    dump(proj / f"{SID}.jsonl", main)
    for agent_id, (kind, tool_id, desc, rows) in subs.items():
        dump(subdir / f"agent-{agent_id}.jsonl", rows)
        (subdir / f"agent-{agent_id}.meta.json").write_text(
            json.dumps({"agentType": kind, "toolUseId": tool_id, "description": desc}), encoding="utf-8")
    return str(root)
