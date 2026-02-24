.PHONY: install dev backend frontend build docker clean

# ── Full install ───────────────────────────────────────
install:
	cd backend  && python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
	cd frontend && pnpm install

# ── Run both servers (open two terminals) ──────────────
dev: backend frontend

backend:
	cd backend && uvicorn app.main:app --reload --port 8000

frontend:
	cd frontend && pnpm dev

# ── Production build ───────────────────────────────────
build:
	cd frontend && pnpm build

# ── Docker ─────────────────────────────────────────────
docker:
	docker compose up --build

docker-down:
	docker compose down

# ── Cleanup ────────────────────────────────────────────
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .next       -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name node_modules -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .venv       -exec rm -rf {} + 2>/dev/null || true
