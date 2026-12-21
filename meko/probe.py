"""Verify shared semantic memory and native audit trails with synthetic data only."""

import json
import os
from pathlib import Path
from uuid import uuid4

from meko_adapter import MekoAdapter


def main():
    token_path = Path(__file__).parent / ".runtime" / "state" / "client.token"
    port = os.environ.get("MEKO_LOCAL_PORT", "18777")
    m = MekoAdapter(f"http://127.0.0.1:{port}/mcp", token=token_path.read_text().strip())
    run = uuid4().hex
    writer, reader = "fixture-writer", "release-verifier"
    writer_id, reader_id = (
        m.call("conversation_create", {"agent_id": agent, "title": f"Synthetic probe: {agent}"})["id"]
        for agent in (writer, reader)
    )
    datapack = next(
        row["datapack_id"]
        for row in m.call("datapack_list", {"conversation_id": writer_id, "agent_id": writer})
        if row["datapack_name"] == "default"
    )
    m.datapack_id = datapack
    text = "A synthetic bracket release record specifies revision C and a 14 newton-meter torque."
    saved = m.add_memory(text, agent_id=writer, conversation_id=writer_id, metadata={"probe": run})
    query = "Which revision and tightening torque does the bracket require?"
    hits = m.search_memory(query, agent_id=reader, conversation_id=reader_id, filters={"probe": run})
    assert len(hits) == 1 and hits[0]["id"] == saved["id"] and hits[0]["text"] == text
    assert hits[0]["agent_id"] == writer
    assert hits[0]["raw_similarity_score"] > 0
    for conversation, agent, prompt, output, reason in (
        (writer_id, writer, "Record synthetic release data", text, "Store the source fixture unchanged."),
        (reader_id, reader, query, "Revision C, 14 N·m", "The shared release record names both values."),
    ):
        m.call("conversation_add_message", {
            "agent_id": agent,
            "conversation_id": conversation,
            "input": prompt,
            "output": output,
            "reasoning": reason,
            "plan": ["Use the synthetic release record.", "Record the decision rationale."],
        })
    writer_turn = m.decision_trace(writer_id)["data"]["conversation"]["thread"][-1]
    reader_turn = m.decision_trace(reader_id)["data"]["conversation"]["thread"][-1]
    assert any(call["tool"] == "memory_add" and call["ok"] for call in writer_turn["calls"])
    search = next(call for call in reader_turn["calls"] if call["tool"] == "memory_search")
    assert search["ok"] and saved["id"] in search["steps"][0]["ids"]
    assert reader_turn["plan"] and reader_turn["reasoning"]
    missing = m.search_memory(
        query, agent_id=reader, conversation_id=reader_id, filters={"probe": uuid4().hex}
    )
    assert missing == []
    print(json.dumps({
        "server": m.server_info["version"],
        "same_memory_id": True,
        "cross_agent_retrieval": True,
        "cosine": round(hits[0]["raw_similarity_score"], 4),
        "native_trace": ["memory_add", "memory_search"],
        "unmatched_filter_results": len(missing),
    }, indent=2))


if __name__ == "__main__":
    main()
