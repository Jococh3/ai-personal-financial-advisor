# Project readiness and remaining integration work

**Snapshot:** November 21, 2026 — prepared for ENGR-E516 final handoff.

Our team has progressed from separate components toward integration. This page distinguishes demonstrated functionality from work we still need to verify. I have used first person only for the financial processing and cloud tasks I carried out; group milestones are described as our team's work.

## Verified financial processing and cloud results

I implemented Pandas and PySpark aggregation for the synthetic BankSim transactions. We evaluated 10,000, 100,000 and 1,000,000 rows, with five recorded runs per configuration. The results below come from the committed JSON benchmarks; we did not rerun the distributed benchmarks for this status update.

| Rows | Pandas mean | Spark one-worker mean | Spark two-worker mean |
| ---: | ---: | ---: | ---: |
| 10,000 | 0.01520 s | 1.37816 s | 1.33351 s |
| 100,000 | 0.04160 s | 1.63450 s | 1.54681 s |
| 1,000,000 | 0.23449 s | 2.56072 s | 2.25436 s |

For one million rows, the two-worker Spark run was about **1.14x faster** than the one-worker run. Pandas was faster for all three of these workloads. Dataset loading was excluded, but Spark timing includes distributed scheduling and collected results, whereas Pandas uses local in-process materialization. The measurements describe application-level behavior, **not** a hardware-normalized comparison or proof Spark scales better for these data sizes. See `benchmarks/benchmark_comparison_jetstream2.md` and the raw JSON results.

I also deployed the financial tools via an HTTP MCP endpoint. On November 21, we confirmed that the service was active and enabled, and both `get_customer_spending` and `summarize_category` returned successful live results. The detailed command and responses are documented in `docs/mcp_service_handoff.md`.

The Windows clone passed 12 tests; one PySpark-only runtime test was skipped because PySpark was not installed there. **Follow-up (November 22 UTC / November 21 Pacific):** After syncing the GitHub clone and copying the ignored local BankSim CSV, I ran the entire suite with PySpark 3.5.6 on the Jetstream2 master: **13 tests passed, zero skipped, zero failures**, including the Spark runtime comparison. The test also emitted non-fatal native Hadoop, Pandas deprecation and socket-resource warnings.

## Team components and evidence boundaries

- **Agent / orchestration (Matthew):** The merged `src/agent.py`, `src/tasks.py` and `src/tools.py` implement the initial LangGraph and Celery/Redis pathway. The agent's current `src/rules.py` is keyword lookup, and fraud analysis still reads the local CSV directly. Previously reported simulated-model load tests are summarized in `README-agents.md`.
- **Frontend and RAG (Du):** Du reported a Django/Bootstrap interface, budgeting/debt/investing knowledge documents, persistent ChromaDB and tested semantic retrieval. He also reported SSH tunnel access to the MCP endpoint. Those later files were **not present in the GitHub `main` snapshot reviewed on November 21**, so the team's full RAG-to-agent connection remains unverified.
- **FastAPI application layer (Anish):** Anish reported a local job-submission API, result polling, four worker threads and seven passing API tests using synthetic data and a fake model. The later API implementation was **not present in GitHub `main`** at the time of this review. PostgreSQL, real GPU inference and final Django connection remain pending verification.

## Hand-off priorities

1. Get teammate branches and commits into an agreed integration branch without overwriting existing work. Review the interface contracts before merging.
2. Test a complete question from Django through FastAPI, agent, MCP and ChromaDB, capturing the actual response and service logs. Validate data isolation between customers.
3. Replace simulated LLM calls with the intended SGLang deployment and measure latency, error rate and multi-user behavior. Record model/hardware configuration.
4. Confirm durable job-result storage and queue behavior. Anish's reported local API used in-memory results and a four-thread pool; that is separate from Celery/Redis until wired together.
5. Assemble the group report with each member's verified results, remaining limitations and reproducibility steps.

**Course timeline in the syllabus:** final presentations December 9–10; final project report December 11, subject to any Canvas updates. The final report is a *group* deliverable, so these financial-processing notes are a contribution, not a claim of completion of the entire report.
