"""Run or replay a traceable engineering document review."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from uuid import uuid4

from engineering import load_cases, review_bom, verify_process


SCHEMA = 1
PRIORITY = {"release": 0, "correct": 1, "human_review": 2}
BOM = "bom-reviewer"
PROCESS = "process-verifier"


class AuditError(ValueError):
    """An input or recorded audit failed verification."""


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def fingerprint(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


class OfflineContext:
    """In-process memory for the explicitly selected offline run."""

    def __init__(self):
        self.records = {}

    def add_memory(self, text, *, agent_id, metadata, run_id):
        key = metadata["context_key"]
        record = {"id": f"offline:{fingerprint(text)[:20]}", "text": text}
        self.records[key] = record
        return {"id": record["id"]}

    def search_memory(self, query, *, agent_id, limit, run_id):
        record = self.records.get(query)
        return [record] if record else []


class MekoContext:
    """Attach each review to a native Meko conversation for its specialist."""

    def __init__(self, adapter):
        self.adapter = adapter
        self.conversations = {}
        self.traces = {}

    def conversation(self, key, actor):
        lookup = (key, actor)
        if lookup not in self.conversations:
            self.conversations[lookup] = self.adapter.call(
                "conversation_create", {"agent_id": actor, "title": f"FormTrace {key} {actor}"}
            )["id"]
        return self.conversations[lookup]

    def add_memory(self, text, *, agent_id, metadata, run_id):
        conversation_id = self.conversation(metadata["context_key"], agent_id)
        return self.adapter.add_memory(
            text, agent_id=agent_id, metadata=metadata, conversation_id=conversation_id
        )

    def search_memory(self, query, *, agent_id, limit, run_id):
        return self.adapter.search_memory(
            query, agent_id=agent_id, limit=limit,
            conversation_id=self.conversation(query, agent_id), filters={"context_key": query},
        )

    def record(self, key, case, events):
        outcomes = {BOM: events[0]["output"], PROCESS: events[-1]["output"]}
        plans = {
            BOM: ["Read revisioned drawing, BOM and routing", "Write the BOM finding to shared memory"],
            PROCESS: ["Check process constraints", "Retrieve the same-revision BOM finding", "Decide document disposition"],
        }
        recorded = {}
        for actor, outcome in outcomes.items():
            conversation_id = self.conversation(key, actor)
            self.adapter.call("conversation_add_message", {
                "agent_id": actor,
                "conversation_id": conversation_id,
                "input": f"Review {case['id']} document revision {case['revision']}",
                "output": outcome["verdict"],
                "reasoning": outcome.get("basis") or outcome["action"],
                "plan": plans[actor],
            })
            datapack_id = self.adapter.datapack_id
            if datapack_id is None:
                datapack_id = self.adapter.call("datapack_list", {"conversation_id": conversation_id})[0]["datapack_id"]
            native = self.adapter.decision_trace(conversation_id, datapack_id=datapack_id)
            recorded[actor] = native
        self.traces[case["id"]] = recorded


def context_message(run_id, case, bom):
    key = f"contextcon::{run_id}::{case['id']}::{case['revision']}"
    return key, f"{key}\n{canonical(bom)}"


def decide(process, recovered_bom, context_status):
    if recovered_bom is None:
        return {
            "verdict": "human_review",
            "basis": f"Required BOM context {context_status}; hold the document package.",
            "process_only": process["verdict"],
            "context_influenced_verdict": process["verdict"] != "human_review",
        }
    process_verdict = process["verdict"]
    bom_verdict = recovered_bom["verdict"]
    verdict = max((process_verdict, bom_verdict), key=PRIORITY.__getitem__)
    return {
        "verdict": verdict,
        "basis": (
            f"Process check returned {process_verdict}; same-revision BOM review "
            f"returned {bom_verdict}. The more restrictive verdict governs."
        ),
        "process_only": process_verdict,
        "context_influenced_verdict": verdict != process_verdict,
    }


def recover(records, key, expected_digest):
    """Read matching tool evidence, requiring the written content to survive retrieval."""
    matching = [
        record for record in records
        if isinstance(record.get("text"), str)
        and record["text"].partition("\n")[0] == key
    ]
    if not matching:
        return None, "was missing"
    if any(fingerprint(record["text"]) != expected_digest for record in matching):
        return None, "was inconsistent with the recorded write"
    return json.loads(matching[0]["text"].partition("\n")[2]), "was verified"


def trace(actor, tool, tool_input, output):
    return {"actor": actor, "tool": tool, "input": tool_input, "output": output}


def checked_cases(cases):
    cases = list(cases)
    ids = [case.get("id") for case in cases]
    if not cases or any(not isinstance(case_id, str) or not case_id for case_id in ids):
        raise AuditError("Every run requires cases with nonempty string IDs.")
    if len(set(ids)) != len(ids):
        raise AuditError("Case IDs must be unique within a run.")
    for case in cases:
        if not isinstance(case.get("revision"), str) or not case["revision"]:
            raise AuditError(f"Case {case['id']} requires a nonempty revision.")
    return cases


def run_review(cases, memory, *, mode, run_id):
    reviews = []
    for case in checked_cases(cases):
        bom = review_bom(case)
        key, message = context_message(run_id, case, bom)
        digest = fingerprint(message)
        metadata = {"context_key": key, "case_id": case["id"], "revision": case["revision"]}
        write = memory.add_memory(message, agent_id=BOM, metadata=metadata, run_id=run_id)
        events = [
            trace(BOM, "review_bom", {"case_digest": fingerprint(case)}, bom),
            trace(
                BOM, "add_memory",
                {"text": message, "content_digest": digest, "metadata": metadata},
                write,
            ),
        ]
        reviews.append((case, key, digest, events))

    decisions = []
    for case, key, digest, events in reviews:
        process = verify_process(case)
        found = memory.search_memory(key, agent_id=PROCESS, limit=5, run_id=run_id)
        recovered, status = recover(found, key, digest)
        decision = decide(process, recovered, status)
        events.extend([
            trace(PROCESS, "verify_process", {"case_digest": fingerprint(case)}, process),
            trace(PROCESS, "search_memory", {"query": key, "limit": 5}, found),
            trace(
                PROCESS, "decide",
                {"process": process, "recovered_bom": recovered, "context_status": status},
                decision,
            ),
        ])
        if isinstance(memory, MekoContext):
            memory.record(key, case, events)
        decisions.append({"case": case, "events": events})
    audit = {"schema": SCHEMA, "mode": mode, "run_id": run_id, "decisions": decisions}
    return {**audit, "audit_digest": fingerprint(audit)}


def replay(audit):
    if audit.get("schema") != SCHEMA or audit.get("mode") not in {"offline", "meko"}:
        raise AuditError("Unsupported audit schema or mode.")
    body = {key: value for key, value in audit.items() if key != "audit_digest"}
    if fingerprint(body) != audit.get("audit_digest"):
        raise AuditError("Audit contents do not match the recorded digest.")
    checked_cases(entry["case"] for entry in audit["decisions"])
    for entry in audit["decisions"]:
        case = entry["case"]
        events = entry["events"]
        if len(events) != 5:
            raise AuditError(f"{case['id']}: expected five events.")
        _, write, _, search, _ = (event["output"] for event in events)
        key, message = context_message(audit["run_id"], case, review_bom(case))
        recorded_memory = ReplayContext(write, search)
        expected = run_review([case], recorded_memory, mode=audit["mode"], run_id=audit["run_id"])
        if expected["decisions"][0] != entry:
            raise AuditError(f"{case['id']}: tools, context, or decision differ from replay for {key}.")
    return len(audit["decisions"])


def verify_native_traces(audit, native_traces):
    """Match native Meko write and retrieval IDs to the recorded app events."""
    for entry in audit["decisions"]:
        case_id = entry["case"]["id"]
        bom, write, _, search, final = entry["events"]
        for actor, tool, expected in (
            (BOM, "memory_add", bom["output"]["verdict"]),
            (PROCESS, "memory_search", final["output"]["verdict"]),
        ):
            conversation = native_traces[case_id][actor]["data"]["conversation"]
            turns = conversation["thread"]
            if conversation["agent_id"] != actor or len(turns) != 1:
                raise AuditError(f"{case_id}: invalid native conversation for {actor}.")
            turn = turns[0]
            calls = [call for call in turn["calls"] if call["tool"] == tool and call["ok"]]
            if turn["output"] != expected or len(calls) != 1:
                raise AuditError(f"{case_id}: unverified native {tool} call or outcome.")
            if actor == BOM:
                expected_ids = {write["output"]["id"]}
                observed_ids = set(turn["memory_ids"])
            else:
                expected_ids = {item["id"] for item in search["output"]}
                observed_ids = {ident for step in calls[0]["steps"] for ident in step.get("ids", [])}
            if observed_ids != expected_ids:
                raise AuditError(f"{case_id}: native {tool} IDs differ from the app audit.")
    return len(audit["decisions"])


class ReplayContext:
    """Supply tool receipts captured in the audit for an offline replay."""

    def __init__(self, write, search):
        self.write = write
        self.search = search

    def add_memory(self, *args, **kwargs):
        return self.write

    def search_memory(self, *args, **kwargs):
        return self.search


def render_case(entry):
    case = entry["case"]
    bom, write, process, search, final = entry["events"]
    outcome = final["output"]
    retained = search["output"]
    write_id = write["output"].get("id", write["output"].get("memory_id", "unavailable"))
    memory_ids = [str(record.get("id", record.get("memory_id", "unavailable"))) for record in retained]
    lines = [
        f"### {case['id']} · {case['title']}",
        "",
        f"Document revision **{case['revision']}**. Final verdict **{outcome['verdict']}**.",
        "",
        f"- BOM reviewer · **{bom['output']['verdict']}**. {bom['output']['action']}",
        *[f"  - {item}" for item in bom["output"]["evidence"]],
        f"- Process verifier · **{process['output']['verdict']}**. {process['output']['action']}",
        *[f"  - {item}" for item in process["output"]["evidence"]],
        f"- Shared context · wrote `{write_id}`, retrieved {', '.join(f'`{item}`' for item in memory_ids) or 'zero records'}.",
        f"- Decision · {outcome['basis']}",
    ]
    return "\n".join(lines)


def render_report(audit):
    entries = audit["decisions"]
    changed = sum(entry["events"][-1]["output"]["context_influenced_verdict"] for entry in entries)
    lines = [
        "# Engineering document review",
        "",
        f"Run `{audit['run_id']}` · mode **{audit['mode']}** · {len(entries)} decisions.",
        "",
        f"Shared context changed {changed} verdict{'s' if changed != 1 else ''} relative to the process check alone.",
        "",
        "A release verdict applies to this synthetic document review. Manufacturing approval requires its own review.",
        "",
        f"Audit digest `{audit['audit_digest']}`.",
        "",
        "| Case | Revision | BOM | Process only | Final |",
        "| --- | --- | --- | --- | --- |",
    ]
    for entry in entries:
        case = entry["case"]
        bom = entry["events"][0]["output"]
        outcome = entry["events"][-1]["output"]
        lines.append(
            f"| {case['id']} | {case['revision']} | {bom['verdict']} "
            f"| {outcome['process_only']} | {outcome['verdict']} |"
        )
    return "\n".join(lines + [""] + [render_case(entry) + "\n" for entry in entries])


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="generate a complete audit and Markdown report")
    run.add_argument("--mode", required=True, choices=["offline", "meko"])
    run.add_argument("--cases", type=Path)
    run.add_argument("--output", type=Path, required=True)
    run.add_argument("--run-id", help="unique run identifier, defaults to a UUID")
    run.add_argument("--endpoint", help="Meko MCP endpoint")
    run.add_argument("--datapack-id", help="Meko datapack shared by both reviewers")
    verify = commands.add_parser("replay", help="recompute all recorded decisions")
    verify.add_argument("audit", type=Path)
    verify.add_argument("--native-traces", type=Path, help="also verify a Meko native trace file")
    explain = commands.add_parser("explain", help="replay the audit and print one decision")
    explain.add_argument("audit", type=Path)
    explain.add_argument("case_id")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        if args.command == "run":
            run_id = args.run_id or uuid4().hex
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", run_id):
                raise AuditError("Run ID must contain 1–80 letters, digits, underscores or hyphens.")
            if args.mode == "meko":
                from meko_adapter import MekoAdapter

                if not args.endpoint:
                    raise AuditError("--endpoint is required in Meko mode.")
                memory = MekoContext(MekoAdapter(
                    args.endpoint, token=os.getenv("MEKO_TOKEN"), datapack_id=args.datapack_id
                ))
            else:
                if args.endpoint or args.datapack_id:
                    raise AuditError("Meko options require --mode meko.")
                memory = OfflineContext()
            audit = run_review(load_cases(args.cases), memory, mode=args.mode, run_id=run_id)
            args.output.mkdir(parents=True, exist_ok=True)
            (args.output / "audit.json").write_text(
                json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            (args.output / "report.md").write_text(render_report(audit), encoding="utf-8")
            if isinstance(memory, MekoContext):
                (args.output / "meko-traces.json").write_text(
                    json.dumps(memory.traces, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )
            count = len(audit["decisions"])
            print(f"Recorded {count} {args.mode} decision{'s' if count != 1 else ''} in {args.output}.")
        else:
            audit = json.loads(args.audit.read_text(encoding="utf-8"))
            count = replay(audit)
            if args.command == "replay":
                native_count = 0
                if args.native_traces:
                    if audit["mode"] != "meko":
                        raise AuditError("Native traces require a Meko audit.")
                    native = json.loads(args.native_traces.read_text(encoding="utf-8"))
                    native_count = verify_native_traces(audit, native)
                print(f"Replayed {count} {audit['mode']} decision{'s' if count != 1 else ''} and verified the recorded audit.")
                if native_count:
                    print(f"Verified native Meko memory calls for {native_count} case{'s' if native_count != 1 else ''}.")
            else:
                entry = next(
                    (item for item in audit["decisions"] if item["case"]["id"] == args.case_id),
                    None,
                )
                if entry is None:
                    raise AuditError(f"Unknown case {args.case_id}.")
                print(render_case(entry))
    except (ValueError, OSError, RuntimeError, TypeError, KeyError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
