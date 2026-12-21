# Run FormTrace with local Meko

The pinned release is [Meko 1.20261215.0](https://github.com/yugabyte/meko/releases/tag/meko-v1.20261215.0). It bundles its embedding and reranking models. FormTrace connects over MCP to the local server and reads conversation traces from its local REST API. The workflow needs no hosted model, payment card or Meko account.

Use Python 3.10 or newer and the upstream release's supported platform (macOS 14+ on Apple Silicon, or Linux x64/ARM64). The initial download requires GitHub access, `curl`, `tar`, `shasum` and OpenSSL 3 or newer. If required, pass `OPENSSL` with the path to OpenSSL 3+. The launcher verifies the pinned upstream signing key, signed checksum manifest and package digest before extracting the release.

From the FormTrace repository root, start the server in one terminal:

```sh
./meko/start-local.sh
```

Once the log says `context engine said hello`, run the smoke test and FormTrace in a second terminal:

```sh
python3 -m meko.probe
MEKO_TOKEN="$(cat meko/.runtime/state/client.token)" \
  python3 contextcon.py run --mode meko \
  --endpoint http://127.0.0.1:18777/mcp --output runs/meko
python3 contextcon.py replay runs/meko/audit.json --native-traces runs/meko/meko-traces.json
```

The probe saves a synthetic memory, retrieves it across two agents and checks the same ID in Meko's native trace. It also checks that a different synthetic context key has zero results. Keep the runtime directory out of version control. The generated client token stays in the local runtime directory and is passed only to FormTrace's process. The launcher leaves global settings, shell profiles and login services alone. It disables scheduled updates and usage reports. On macOS the process sandbox permits loopback access and Meko's private Unix sockets while blocking ordinary outbound IP traffic. The Linux launcher uses the same loopback configuration and offline models without the macOS process sandbox.

Stop the isolated server with Ctrl+C in its terminal or run:

```sh
./meko/stop-local.sh
```

Use a short project path on macOS if the runtime reports a Unix socket path length error. To select a different unused port, set `MEKO_LOCAL_PORT` for the launcher and probe and use that port in the FormTrace command.
