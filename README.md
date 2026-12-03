# FlowSuite — Python Starter Project

A beginner-friendly implementation scaffold based on the supplied FlowSuite PRD.
Stack: Django REST Framework, PostgreSQL, SimpleJWT, React + Vite, Docker Compose, Redis, Stripe test-mode placeholders.

## Important scope note
This is a runnable MVP foundation, not a claim that every advanced PRD acceptance criterion is production-complete. Before production use, complete the remaining items in `docs/IMPLEMENTATION_STATUS.md`, especially invite acceptance/email delivery, Stripe webhook verification, rate limiting, full audit coverage, and 70%+ test coverage.

## Requirements
- Docker Desktop (recommended), or Python 3.12+ and Node.js 20+
- Copy `.env.example` to `.env` and change the development secrets.

## Run with Docker
1. Extract this ZIP.
2. Open the extracted `FlowSuite_Python_Project` folder in VS Code.
3. Copy `.env.example` to `.env`.
4. In terminal, run:
   ```bash
   docker compose up --build
   ```
5. Backend API: http://localhost:8000/api/
6. Swagger docs: http://localhost:8000/api/docs/
7. Frontend: http://localhost:5173/

First run migrations automatically through the backend entrypoint. To create an admin user:
```bash
docker compose exec backend python manage.py createsuperuser
```

## Run backend without Docker
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Set environment variables from the root .env file, or configure them in your shell.
python manage.py migrate
python manage.py runserver
```

## Run frontend without Docker
```bash
cd frontend
npm install
npm run dev
```

## API quick start
- `POST /api/auth/register/` with `name`, `email`, `password`, `organization_name`
- `POST /api/auth/login/` with `email`, `password`
- Send `Authorization: Bearer <access>` with protected requests.
- `GET /api/me/`
- `GET/POST /api/projects/`
- `GET/POST /api/tasks/`
- `GET/POST /api/customers/`
- `GET /api/usage/`
- `GET /api/audit-logs/`
- `GET /api/plans/`

Registration creates a new organization, Owner membership, Free subscription, and audit event.
