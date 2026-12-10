**Software Requirements Specification (SRS) — LiveCase**

- **Project**: LiveCase (interactive case-study delivery and live classroom polling)
- **Repository root**: [SRS.MD](SRS.MD)
- **Key source files**: [backend/app.py](backend/app.py), [backend/agent.py](backend/agent.py), [backend/db.py](backend/db.py), [backend/live_realtime.py](backend/live_realtime.py), [backend/faculty_live/service.py](backend/faculty_live/service.py), [frontend/app.jsx](frontend/app.jsx)

**1. Purpose & Scope**
- **Purpose**: Describe the functional and non-functional requirements, architecture, deployment and operational constraints for the LiveCase project so stakeholders can evaluate, deploy, and scale the system.
- **Scope**: Backend API + real-time engine, frontend single-page app, lightweight persistence (SQLite), and developer-friendly tunnelling for exposing local service (Cloudflare Tunnel). Document covers current implementation, assumptions, scalability to 50–60 students, security implications, and recommended improvements.

**2. System Overview**
- **High level**: A Flask-based backend exposing REST APIs and a Socket.IO real-time layer for live sessions; a client-side React-based frontend (single HTML/JS bundle) that connects to Socket.IO and REST endpoints.
- **Runtime**: Single-process Python app launched via `socketio.run(app, host=0.0.0.0, port=5050)` in [backend/app.py](backend/app.py).
- **Persistence**: Local SQLite database `livecase.db` managed by [backend/db.py](backend/db.py) and [backend/live_realtime.py](backend/live_realtime.py) for sessions, questions, and responses.
- **AI agent**: [backend/agent.py](backend/agent.py) integrates with Groq (or configured LLM provider) to generate case documents; it uses environment keys and rotates among them.
- **Local exposure for demos**: Tunnel URL read from `TUNNEL_URL.txt` by [backend/live_realtime.py](backend/live_realtime.py) to build student join links; intended for use with Cloudflare Tunnel or equivalent.

**3. Actors & Users**
- **Faculty (teacher)**: creates sessions, composes/generates case documents, pushes questions live, locks/reveals results, ends sessions.
- **Student**: joins via join URL or QR, answers questions, views results.
- **Admin/Dev**: deploys, configures secrets (LLM keys), and monitors the service.

**4. Functional Requirements**
- FR-1: Health check endpoint: `/api/health` (responds with service status).
- FR-2: Case management: create, list, fetch cases through `/api/cases` endpoints; generation via `/api/cases/<id>/generate` using `run_case_generation` in [backend/agent.py](backend/agent.py).
- FR-3: Live session lifecycle: create sessions (`/api/live/sessions`), retrieve session details, maintain in-memory `ACTIVE_SESSIONS` and persist session/questions/responses to SQLite on specific lifecycle events.
- FR-4: Real-time interactions: Socket.IO events for `join_session`, `teacher_new_question`, `submit_answer`, `teacher_lock_question`, `teacher_reveal_results`, `teacher_end_session` (implemented in [backend/live_realtime.py](backend/live_realtime.py)).
- FR-5: Join URL generation that prefers configured `FRONTEND_BASE_URL`, `TUNNEL_URL.txt`, or request origin.

**5. Non-Functional Requirements (NFRs)**
- NFR-1: Availability — service should be reachable during class hours; defaults to single-host availability.
- NFR-2: Performance — real-time latency for Socket.IO messages should be under 250ms in normal network conditions.
- NFR-3: Scalability — support at least 50–60 concurrent students per session; guidelines and limits discussed in Section 8.
- NFR-4: Security — secrets must not be committed; TLS termination expected at edge (Cloudflare or host); inputs validated server-side.
- NFR-5: Maintainability — codebase is small and modular; tests and CI are recommended.

**6. Data Model (high level)**
- Cases: stored in `cases` table in `livecase.db` with `id`, `status`, `draft_json` and `created_at` ([backend/db.py](backend/db.py)).
- Case versions: `case_versions` table stores generated content (JSON) with `id`, `case_id`, `content_json`, `created_at`.
- Live sessions: `sessions`, `questions`, `responses` tables created by `init_live_tables()` in [backend/live_realtime.py](backend/live_realtime.py).
- In-memory model: `ACTIVE_SESSIONS` holds session state and participants during live activity and is the source of truth for real-time messaging until persisted on events.

**7. API & Events (summary)**
- REST endpoints (see [backend/app.py](backend/app.py)): `/api/health`, `/api/cases`, `/api/cases/<id>`, `/api/cases/<id>/generate`, `/api/sessions`, `/api/sessions/<id>`, `/api/questions`, `/api/analytics`.
- Socket.IO events (see [backend/live_realtime.py](backend/live_realtime.py)): `connect`, `disconnect`, `join_session`, `teacher_new_question`, `submit_answer`, `teacher_lock_question`, `teacher_reveal_results`, `teacher_end_session`, and various emitted events like `session_snapshot`, `new_question`, `answer_submitted`, `answer_received`, `results_revealed`, `session_ended`.

**8. Deployment and Cloudflare Tunnel Explanation**
- What Cloudflare Tunnel (cloudflared) does:
  - Establishes an outbound, authenticated tunnel from your local host to Cloudflare's edge network.
  - Cloudflare assigns a stable public hostname (or a random subdomain) which proxies traffic to the local service over the persistent tunnel connection.
  - TLS is terminated at Cloudflare's edge; your local app receives proxied requests via the tunnel.
  - Advantages: easily expose local servers without firewall/port forwarding, TLS by default, can integrate with Access/Gateway for auth.
  - Caveats: Cloudflare Tunnel is not a production load-balancer: it terminates at a single origin (your machine or a single host) unless you front multiple origins with a load balancing setup. The tunnel itself does not horizontally scale your app.
- How this repo uses a tunnel:
  - `TUNNEL_URL.txt` is read by the server ([backend/live_realtime.py](backend/live_realtime.py)) to populate join links given the tunnel's public hostname.
  - Developer flow: run `cloudflared tunnel --url http://localhost:5050` (or `cloudflared tunnel run <name>`) and save the public URL into `TUNNEL_URL.txt` so join links point to the accessible host.
- Production recommendation:
  - For production, prefer hosting on a cloud provider (containers, PaaS) behind a proper load balancer and a managed TLS certificate rather than relying on a single Cloudflare Tunnel from a developer machine.
  - If using Cloudflare Tunnels for production, set up multiple origin instances, Cloudflare Load Balancer, and health checks.

**9. Scalability Analysis — Is it ready for 50–60 students? (Honest assessment)**
- Current design: single-process Flask app with Flask-SocketIO and in-memory session store (`ACTIVE_SESSIONS`) and SQLite persistence.
- For 50–60 concurrent students in one session (one teacher + ~60 student sockets):
  - Socket connections: 60 concurrent WebSocket clients is modest; a single healthy VM/container can handle this if CPU/memory resources are adequate and the Socket.IO server uses an appropriate async worker (eventlet/gevent or an ASGI stack).
  - Message throughput: typical classroom interactions are low-bandwidth (join, submit answer, broadcast small events). Latency should be acceptable for 50–60 users on a single host.
  - Persistence (SQLite): The app mostly keeps responses in-memory and writes responses in bulk when teacher locks the question. SQLite allows low-volume concurrent reads but can be a bottleneck on frequent concurrent writes; at 50–60 users it may be okay if writes are batched, but it is not robust under heavier concurrent write or multi-process use.
  - LLM/Agent usage: `run_case_generation` in [backend/agent.py](backend/agent.py) may block or consume CPU/network while contacting external LLM endpoints. If many teachers generate cases concurrently, the host will be limited by API rate limits and local concurrency settings.
- Conclusion (short): For classroom demo and sessions with 50–60 students, the current setup is likely to work in a single-host deployment if:
  - You run a single instance on a moderately sized VM (e.g., 1–2 vCPU, 2–4GB RAM) and an async worker (eventlet or gevent) is used for Socket.IO.
  - LLM generation is used sparingly or offloaded (because each generation is heavy).
  - You accept single-node availability and manual scaling. SQLite is acceptable for small scale but not recommended for production concurrency.

**10. Bottlenecks & Risks**
- Single-process: no horizontal scaling; if the process crashes, live sessions drop.
- In-memory sessions: `ACTIVE_SESSIONS` means session state is lost on restart unless persisted more aggressively.
- SQLite concurrency: limited write concurrency and file locking issues with multiple processes.
- Socket.IO broker: currently no external message queue (e.g., Redis) configured; scaling across multiple backend instances will not broadcast between instances without a message queue.
- Secrets & keys: API keys for LLMs are read from environment; ensure not checked in. Agent rotates keys but storage/rotation policy should be hardened.

**11. Recommendations to make the system production-ready and scale to many classes**
- Short-term (fast wins):
  - Switch Flask-SocketIO to use an async worker (install `eventlet` or `gevent`) and run with that worker for better concurrency.
  - Move from SQLite to PostgreSQL for durability and concurrency. Minimal code changes: update connection logic and SQL dialect handling.
  - Add a message broker (Redis) and configure `SocketIO(message_queue='redis://...')` so multiple backend instances can coordinate real-time events.
  - Persist session state periodically (or on change) to DB so restarts don’t lose active state; optionally implement snapshot restore for `ACTIVE_SESSIONS`.
  - Limit LLM concurrency and queue generation requests; show progress UI to user; implement timeouts and graceful failures.
- Medium-term:
  - Containerize (`Dockerfile`) and deploy behind a load balancer (Kubernetes, ECS, or App Service). Use autoscaling policies based on CPU and connection counts.
  - Add TLS + domain (Cloudflare is fine as CDN/edge); for real-time scale use dedicated origins rather than a dev tunnel.
  - Add authentication (short-lived tokens), rate limiting, input sanitization.
  - Implement monitoring (Prometheus/Grafana or cloud provider metrics), structured logging, and Sentry for errors.
- Long-term:
  - Use managed LLM inference or implement request multiplexing and caching for repeated generation tasks.
  - Architect for multi-tenancy if you expect many concurrent classrooms across different instructors: isolate sessions per instance pool, shard databases, and add operational runbooks.

**12. Security Considerations**
- Store secrets in environment variables or a secrets manager (Azure Key Vault, AWS Secrets Manager). Do not commit keys.
- Add authentication for faculty endpoints to avoid unauthorized session creation/control.
- Sanitize user inputs before storing or forwarding to LLMs.
- Enforce HTTPS (Cloudflare or host-provided TLS).
- Limit CORS to trusted origins in production (the server currently allows `cors_allowed_origins='*'`).

**13. Testing & Validation**
- Unit tests for API endpoints and Socket.IO handlers.
- Integration tests that exercise session lifecycle (create session → students join → teacher pushes question → students answer → lock → results).
- Load testing: simulate 100+ concurrent WebSocket clients using `artillery` or `locust` to validate latency and resource usage.

**14. Operational runbook (minimal)**
- Start backend (dev):

```powershell
# from repo root
cd backend
python app.py
```

- Start Cloudflare Tunnel (dev):

```powershell
cloudflared tunnel --url http://localhost:5050
# save the public URL to TUNNEL_URL.txt for join links
```

- Run frontend (dev):

```bash
cd frontend
npm install
npm run dev
```

**15. Assumptions**
- Single instructor sessions; student clients are web browsers connecting via Socket.IO.
- LLM key(s) provided in environment for case generation.
- Demo/teaching usage patterns (low rate of writes; most activity is in-memory message passing).

**16. Appendix — Suggested immediate changes (actionable)**
- Replace SQLite with PostgreSQL (or at least provide a migration path).
- Configure Socket.IO with Redis message queue for multi-instance scaling.
- Add persistence/restore for `ACTIVE_SESSIONS`.
- Add basic auth for faculty endpoints; consider short-lived JWTs for students.
- Add a Dockerfile and simple deployment manifest.

**17. Final Verdict (concise)**
- The current codebase is a well-arranged prototype suitable for small classroom demos. It will probably handle 50–60 students in a single live session on a single host if LLM use is limited and the host has reasonable resources.
- For reliable production use, make the recommended changes above (DB, Socket.IO broker, containerized deployment, auth). These changes are modest and the codebase is organized to allow them.

---
If you want, I can:
- Produce a `Dockerfile` and `docker-compose.yml` to run the backend + Redis + Postgres locally.
- Add a short load-testing script to simulate 60–200 student sockets.
- Create a checklist PR implementing the short-term recommendations.

Which of those should I do next?