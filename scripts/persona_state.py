#!/usr/bin/env python3
"""Track processed Bee conversations and the latest persona profile."""

import argparse
import fcntl
import json
import os
import sys
import tempfile
from datetime import date
from pathlib import Path


DEFAULT_STATE = Path.home() / "Documents" / "Codex" / "bee-persona" / "state.json"


def read_state(path):
    if not path.exists():
        return {"version": 1, "revision": 0, "sources": {}, "feedback": [], "profile": ""}
    state = json.loads(path.read_text(encoding="utf-8"))
    if state["version"] != 1:
        raise ValueError("Unsupported state file version.")
    return state


def is_id(value):
    return isinstance(value, str) and value.isascii() and value.isdecimal() and int(value) > 0


def is_text(value, length):
    return isinstance(value, str) and 0 < len(value.strip()) <= length


def validate_evidence(evidence):
    fields = {"utterance_ids", "kind", "observation", "confidence"}
    if not isinstance(evidence, dict) or set(evidence) != fields:
        raise ValueError("Each evidence item requires utterance IDs, kind, observation and confidence.")
    ids = evidence["utterance_ids"]
    if not isinstance(ids, list) or not ids or not all(map(is_id, ids)):
        raise ValueError("Evidence needs at least one Bee utterance ID as a numeric string.")
    if evidence["kind"] not in ("style", "decision"):
        raise ValueError("Evidence kind must be style or decision.")
    if evidence["confidence"] not in ("supported", "tentative"):
        raise ValueError("Evidence confidence must be supported or tentative.")
    if not is_text(evidence["observation"], 300):
        raise ValueError("Evidence observation must be nonempty and at most 300 characters.")


def validate_source(conversation_id, source):
    if not is_id(conversation_id) or not isinstance(source, dict):
        raise ValueError("Sources require a Bee conversation ID and an object.")
    fields = {
        "used": {"date", "status", "evidence"},
        "excluded": {"date", "status", "reason"},
        "holdout": {"date", "status"},
    }
    status = source.get("status")
    if not isinstance(status, str) or status not in fields or set(source) != fields[status]:
        raise ValueError(f"Invalid fields for conversation {conversation_id}.")
    if date.fromisoformat(source["date"]).isoformat() != source["date"]:
        raise ValueError("Conversation date must use YYYY-MM-DD.")
    if status == "used":
        evidence = source["evidence"]
        if not isinstance(evidence, list) or not evidence:
            raise ValueError("A used conversation requires evidence.")
        for item in evidence:
            validate_evidence(item)
    if status == "excluded" and not is_text(source["reason"], 300):
        raise ValueError("An excluded conversation requires a short reason.")


def merge(state, batch, revise):
    if not isinstance(batch, dict) or not batch or set(batch) - {"sources", "feedback", "profile"}:
        raise ValueError("A batch accepts sources, feedback and profile only.")
    sources = batch.get("sources", {})
    feedback = batch.get("feedback", [])
    profile = batch.get("profile", state["profile"])
    if not isinstance(sources, dict):
        raise ValueError("Sources must be keyed by conversation ID.")
    if not isinstance(feedback, list) or not all(is_text(item, 500) for item in feedback):
        raise ValueError("Feedback must be a list of short, nonempty strings.")
    if not isinstance(profile, str):
        raise ValueError("Profile must be Markdown text.")

    for conversation_id, source in sources.items():
        validate_source(conversation_id, source)
        previous = state["sources"].get(conversation_id)
        if previous is None or previous == source:
            continue
        if not revise:
            raise ValueError(f"Conversation {conversation_id} already has a different entry.")
        if previous["status"] == "holdout" or source["status"] == "holdout":
            raise ValueError(f"Conversation {conversation_id} cannot change its evaluation split.")

    changes_evidence = any(
        source != state["sources"].get(conversation_id)
        and (
            source["status"] == "used"
            or state["sources"].get(conversation_id, {}).get("status") == "used"
        )
        for conversation_id, source in sources.items()
    )
    if changes_evidence and "profile" not in batch:
        raise ValueError("Supply the revised profile with evidence changes.")

    return {
        **state,
        "sources": state["sources"] | sources,
        "feedback": list(dict.fromkeys(state["feedback"] + feedback)),
        "profile": profile,
    }


def write_state(path, state):
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=".state-", delete=False
    ) as temp:
        temp_path = Path(temp.name)
        try:
            json.dump(state, temp, ensure_ascii=False, indent=2)
            temp.write("\n")
            temp.flush()
            os.fsync(temp.fileno())
            temp.close()
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)


def commit(path, batch, base_revision, revise):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock_path = path.with_suffix(path.suffix + ".lock")
    lock_fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    with os.fdopen(lock_fd, "r+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = read_state(path)
        if state["revision"] != base_revision:
            raise ValueError(f"State is at revision {state['revision']}; reread it before merging.")
        updated = merge(state, batch, revise)
        if updated != state:
            updated["revision"] += 1
            write_state(path, updated)
        return updated["revision"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("read", help="Print the current snapshot as JSON.")
    commands.add_parser("profile", help="Print the latest profile as Markdown.")
    commit_parser = commands.add_parser("commit", help="Merge a JSON batch from stdin.")
    commit_parser.add_argument("--base-revision", type=int, required=True)
    commit_parser.add_argument("--revise", action="store_true")
    args = parser.parse_args()
    path = args.state.expanduser()

    try:
        if args.command == "commit":
            revision = commit(path, json.load(sys.stdin), args.base_revision, args.revise)
            print(json.dumps({"revision": revision}))
        else:
            state = read_state(path)
            if args.command == "read":
                print(json.dumps(state, ensure_ascii=False, indent=2))
            elif state["profile"]:
                print(state["profile"])
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
