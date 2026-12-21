# FormTrace

FormTrace reviews revision-controlled manufacturing documents and records the evidence behind every disposition. A BOM reviewer compares the drawing, BOM, and route. A process verifier checks the relevant geometry or process limit, retrieves the BOM review for the current revision, and issues the combined disposition. Both reviewers run explicit engineering rules. Meko supplies shared retrieval and records its native tool calls and turn traces.

The 12 synthetic cases cover document alignment and process constraints across sheet-metal fabrication, machining, molding, and assembly. All materials, drawing IDs, policies, and acceptance values are illustrative. A release applies to the synthetic document gate.

## Inspect the reference run

Open [the audit viewer](docs/index.html) or read [the Meko report](reports/meko/report.md). The machine-readable [audit](reports/meko/audit.json) contains input snapshots, rule outputs, the memory write and search receipts, and the reasoning used in the final verdict. [Meko native traces](reports/meko/meko-traces.json) preserve the originating and consuming conversations and tool calls.

**SYW-12** is the shortest demonstration. Its process check finds 0.650 mm of socket clearance against a 0.550 mm reserve. The BOM reviewer identifies revision E of the BOM against revision F of the drawing and route. The process verifier retrieves that finding from Meko, changing the disposition from a process-only release to correction. The [counterfactual run](reports/meko-counterfactual/report.md) replaces the BOM revision and its reference with F while preserving the geometry and process rule.

[Watch the captioned walkthrough](https://raimilson.github.io/formtrace/video.html) or [download the presentation](docs/FormTrace.pptx).

## Reproduce the decisions

Python 3.10+ is sufficient for the CLI and its standard-library tests. These commands run from the project directory.

```sh
python3 -m unittest discover -v
python3 contextcon.py replay reports/meko/audit.json --native-traces reports/meko/meko-traces.json
python3 contextcon.py explain reports/meko/audit.json SYW-12
python3 contextcon.py replay reports/meko-counterfactual/audit.json --native-traces reports/meko-counterfactual/meko-traces.json
```

Replay checks the audit digest and recomputes both rule outputs and the final disposition from the saved inputs and memory receipts. Its checks cover every case and tool event. It uses recorded tool receipts without contacting Meko. Run the Meko commands below to execute a fresh retrieval.

### Run with Meko

Start the pinned local server with the [Meko setup instructions](meko/README.md). The command reads `MEKO_TOKEN` from the isolated server state. Use a fresh output directory for each run.

```sh
MEKO_TOKEN="$(cat meko/.runtime/state/client.token)" \
  python3 contextcon.py run --mode meko --endpoint http://127.0.0.1:18777/mcp --output runs/meko
MEKO_TOKEN="$(cat meko/.runtime/state/client.token)" \
  python3 contextcon.py run --mode meko --endpoint http://127.0.0.1:18777/mcp \
  --cases scenarios/corrected-bom --output runs/meko-counterfactual
python3 contextcon.py replay runs/meko/audit.json --native-traces runs/meko/meko-traces.json
```

Each specialist has its own Meko conversation for each case. The run ID, case ID, and revision identify the shared finding. Retrieval is filtered by that key and checked against the digest of the saved content. Missing or inconsistent evidence yields human review. A transport or server error ends the run with an error.

### Run a local test without a Meko server

```sh
python3 contextcon.py run --mode offline --output runs/offline
python3 contextcon.py replay runs/offline/audit.json
```

Offline mode uses deterministic in-process memory with offline record IDs. It produces the engineering report and replayable audit.

## Review scope

The engineering cases use explicit formulas, tolerance bounds and policy limits with a stated scope for each process. A credible input outside that scope is routed to human review. The reviewers make deterministic decisions, with objective rationales suitable for independent checking. FormTrace makes no generative-model calls during a review.
