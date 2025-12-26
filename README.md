# SaaS Billing Portal (Django + Postgres + Next.js + Stripe Test Mode)

Full-stack subscription system:
- Django + PostgreSQL backend (Stripe subscriptions + webhooks + LTV in cents)
- Next.js App Router frontend (dashboard + premium gate)

## Requirements
# SaaS Billing Portal

A simple full-stack subscription demo using Django (Postgres) for the backend and Next.js for the frontend. It integrates with Stripe in test mode to demonstrate subscription flows, webhooks, and a small dashboard UI.

## Highlights
- Backend: Django + PostgreSQL (Stripe subscriptions, webhooks, basic billing data)
- Frontend: Next.js App Router (dashboard, premium gating)
- Local development and production-ready workflows using Docker Compose

## Prerequisites
- Docker & Docker Compose (for the easiest local run)
- (Optional) Node.js + npm/yarn if you prefer running the frontend locally
- Stripe account for Test Mode if you want to exercise checkout and webhooks

## Quickstart (recommended)
Run both services with Docker Compose:

```bash
docker compose up --build
```

After the compose services are up:
- Frontend: http://localhost:3000 (Next.js)
- Backend (Django): http://localhost:8000

## Environment
Copy `.env.example` to `.env` in the root of project and set the required values. Common keys:

- STRIPE_SECRET_KEY (sk_test_...)
- STRIPE_WEBHOOK_SECRET (whsec_... — set this after starting Stripe CLI listen)
- STRIPE_PRICE_BASIC, STRIPE_PRICE_PRO (price IDs from your Stripe Test products)

## Django: common tasks
From the repository root you can run management commands inside the backend container:

Create a superuser:

```bash
docker compose exec backend python manage.py createsuperuser
```

Run migrations (if needed):

```bash
docker compose exec backend python manage.py migrate
```

If you prefer local (non-docker) development for the backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Frontend: local dev
If you want to run the Next.js app locally (instead of via Docker):

```bash
cd frontend
npm install
npm run dev
# then open http://localhost:3000
```

## Stripe webhooks (local testing)
To receive Stripe webhook events locally you can use the Stripe CLI and forward events to the Django webhook endpoint (`/api/stripe/webhook/`):

Option A — Stripe CLI on host (recommended):

```bash
stripe login
stripe listen --forward-to http://localhost:8000/api/stripe/webhook/
```

Copy the `whsec_...` value printed by the CLI into your `.env` as `STRIPE_WEBHOOK_SECRET` and restart the backend container if necessary:

```bash
docker compose restart backend
```

Option B — run Stripe CLI inside a container (the repo provides a `--profile stripe` option if configured):

```bash
docker compose --profile stripe up --build
```

## Testing the flow
1. Create a Django user (superuser) and log in via the frontend.
2. Visit the dashboard and initiate a plan change (Basic / Pro).
3. The app will redirect to Stripe Checkout; use test card `4242 4242 4242 4242` and any 3 digits for cvc and any future date for date.
4. Stripe will send webhook events to the backend — the backend updates subscription state and billing metrics.

## Project structure (top-level)

- `backend/` — Django project and app code (models, views, webhooks)
- `frontend/` — Next.js app (App Router)
- `docker-compose.yml` — development / local orchestration

## Troubleshooting
- If webhooks do not appear to work: ensure the Stripe CLI is forwarding events and that `STRIPE_WEBHOOK_SECRET` matches the value printed by the CLI.
- If ports are occupied, check `docker compose ps` and adjust local port usage.

## Notes & next steps
- This repository is a demo; consider adding more tests and CI for production readiness.

## License & contact
See repository metadata for license. For questions, open an issue or contact the maintainer.
