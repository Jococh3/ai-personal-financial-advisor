# Jetstream2 MCP service — operations and handoff

Updated November 21, 2026. This document covers the financial processing/MCP portion of our ENGR-E516 group project. It records the latest checks we actually performed; it does not claim that the complete frontend-to-model workflow has passed.

## Current deployment

- Master VM SSH host at the time of testing: `149.165.173.9`
- Master VM private IP: `10.4.36.195`
- MCP endpoint **within the Jetstream2 private network**: `http://10.4.36.195:8000/mcp`
- Master account and project directory: `exouser`, `/home/exouser/ai-financial-advisor`
- Systemd user service: `e516-mcp.service`
- Data source: local synthetic BankSim CSV at `data/bs140513_032310.csv`

IP addresses can change when VMs are reallocated. Check the active instance if connections fail. The repo's `src/mcp_http_server.py` defaults to `127.0.0.1:8000`; binding to the private IP on a new VM requires `E516_MCP_HOST=10.4.36.195` (or that VM's current private address). The running service on the original master was deployed from its working directory, **not verified as an identical checkout of the latest GitHub `main`**.

### Service health

On the master, run:

```bash
systemctl --user is-active e516-mcp.service
systemctl --user is-enabled e516-mcp.service
systemctl --user status e516-mcp.service --no-pager
sudo ss -ltnp | grep ':8000'
```

Observed November 21: `active`, `enabled`, listening at `10.4.36.195:8000`. The service uses the user's systemd manager; linger was configured earlier to support running after logout. This is *not* evidence that a full reboot/failover test has been performed.

For log inspection or recovery:

```bash
journalctl --user -u e516-mcp.service -n 80 --no-pager
systemctl --user restart e516-mcp.service
```

Only restart if necessary and tell teammates using the endpoint first. There is no need to launch another MCP server while this service is active.

## MCP tools

The server exposes two tools. BankSim values include literal single quotes around customer and category identifiers; keep those quotes when invoking the tools directly.

| Tool | JSON arguments | Response |
| --- | --- | --- |
| `get_customer_spending` | `{"customer_id":"'C1000148617'"}` | Customer ID, overall spending total, and per-category transaction count, total, and average |
| `summarize_category` | `{"category":"'es_transportation'"}` | Category, transactions, total spending, unique customer count, and synthetic-data note |

### Repeatable live tool-call check

From `/home/exouser/ai-financial-advisor` on the master:

```bash
.venv/bin/python - <<'PY'
import asyncio
from mcp import Client

async def check():
    async with Client("http://10.4.36.195:8000/mcp") as client:
        for name, arguments in [
            ("get_customer_spending", {"customer_id": "'C1000148617'"}),
            ("summarize_category", {"category": "'es_transportation'"}),
        ]:
            response = await client.call_tool(name, arguments)
            print(name, "error:", response.is_error)
            print(response.structured_content)
            assert not response.is_error, f"{name} returned an MCP error"

asyncio.run(check())
PY
```

This intentionally uses the `mcp.Client` interface and snake_case `is_error`/`structured_content` fields matching the SDK installed on the running VM. A manual `curl` GET may return HTTP 200 or appear to time out on a streaming endpoint; it does **not** replace a real tool invocation.

**November 21 live results:** Both calls returned `error: False`. Customer `'C1000148617'` returned `$4,597.04` across 10 categories. Transportation summary returned 505,119 transactions, `$13,617,092.46` total spending and 3,986 customers.

## Teammate access and security

The MCP HTTP server itself has no built-in authentication. Keep port 8000 restricted to approved Jetstream2 private-network clients; **never** open it to the public internet.

Teammates working off-network can use an SSH tunnel from their own laptop after their SSH access is provisioned:

```powershell
ssh -N -L 18000:10.4.36.195:8000 <ssh-user>@149.165.173.9
```

Their local MCP endpoint then becomes `http://127.0.0.1:18000/mcp`. The terminal stays occupied while the tunnel is active. These instructions describe the tunnel, **not** a successful tool invocation from each teammate's laptop. Confirm at least one remote user can invoke both tools before handoff.

A temporary SSH password was shared during setup. Rotate it, distribute the replacement privately, and prefer individual SSH keys over shared passwords. Do not put credentials, API tokens, or private keys in GitHub or the final report.

## Local repository checks

On Windows from a clean GitHub clone:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-integration.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

With the original BankSim CSV copied locally to `data/bs140513_032310.csv`, the November 21 test run reported **12 passed, one skipped (PySpark absent), zero failures**. The CSV is intentionally excluded from Git. **Follow-up verification (November 22 UTC / November 21 Pacific):** I ran the full test suite from the Jetstream2 GitHub clone using the existing virtual environment's PySpark 3.5.6 and a local copy of the BankSim CSV. All **13 tests passed; zero skipped and zero failures**. The Spark test executed successfully in this environment. Native Hadoop library, Pandas deprecation, and socket resource warnings appeared without failing the suite. This test checks Spark/Pandas output consistency; it is not a substitute for a multi-worker performance run.

## Before the December 1 handoff

- [x] Financial tool calculations tested with BankSim
- [x] HTTP MCP service active and enabled on master
- [x] Two live MCP calls succeeded
- [x] Twelve local tests passed
- [x] Run PySpark runtime test on Jetstream2 after syncing latest tests (13/13 passed on November 22 UTC)
- [ ] Confirm teammate tool calls through SSH tunnel or on their approved VM
- [ ] Rotate shared SSH password and distribute new access securely
- [ ] Check master VM expiration, state and post-reboot recovery
- [ ] Confirm current source on the master matches reviewed GitHub code
- [ ] Confirm Django/FastAPI/LangGraph/RAG integration end to end (team-owned)

## What is not proven by these checks

These results do not establish completed GPU/SGLang deployment, PostgreSQL persistence, live agent-connected ChromaDB retrieval, browser-to-backend integration, or a full end-to-end cloud performance benchmark. The reported frontend, API and RAG work needs its own integrated test evidence.
