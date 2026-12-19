# Quiz Master

Full-stack quiz platform: students take timed quizzes and track their performance, admins manage content and see analytics. Built for the IITM Modern Application Development II course.

**Live demo:** https://quiz-master-inky.vercel.app (backend on a free tier, first request may take ~50s to wake up)

| Role    | Email                  | Password      |
| ------- | ---------------------- | ------------- |
| Admin   | `admin@gmail.com`      | `123`         |
| Student | `john.doe@example.com` | `password123` |

<!-- screenshots: student dashboard, quiz page, admin dashboard -->

## Features

**Students**
- Register, log in, browse unattempted quizzes by subject and chapter
- Timed quiz with per-question time tracking; review answers and correct options afterwards
- Performance charts (per-subject averages, correct/incorrect/skipped, attempt history)
- Export own quiz history as CSV (generated in the background)

**Admins**
- CRUD for subjects, chapters, quizzes and questions; manage and remove students
- Analytics dashboard (average score, average time and attempts per subject)
- Export an all-students CSV report

**Background jobs (Celery + Redis)**
- CSV report generation on demand
- Monthly report emailed to the admin and every student (1st of the month)
- Reminder email to all students when a new quiz is created

## Stack

| Layer    | Tech                                                         |
| -------- | ------------------------------------------------------------ |
| Frontend | Vue 3, Vue Router, Vite, Bootstrap 5, Chart.js, Axios        |
| Backend  | Flask, Flask-SQLAlchemy (SQLite), Flask-Mail, PyJWT, gunicorn |
| Jobs     | Celery worker + beat, Redis (broker and report-path cache)   |

```
Vue SPA ──HTTP/JWT──▶ Flask API ──▶ SQLite
                         │
                         └─ .delay() ─▶ Redis ─▶ Celery worker/beat ─▶ reports/*.csv, SMTP
```

## Run locally

Needs Python 3.10+, Node 18+, Redis.

```bash
# backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # set SECRET_KEY and mail credentials
redis-server &                  # or any Redis; match REDIS_URL
celery -A tasks.celery_app worker -B --loglevel=info &
flask run                       # http://localhost:5000

# frontend
cd frontend
npm install
cp .env.example .env.local      # VITE_API_URL=http://localhost:5000
npm run dev                     # http://localhost:5173
```

The database is created and seeded (admin, demo student, sample subjects, chapters, quizzes) on first start.

### Environment variables

| Where    | Variable                                              | Notes                                   |
| -------- | ----------------------------------------------------- | --------------------------------------- |
| backend  | `SECRET_KEY`                                          | required, signs JWTs                    |
| backend  | `REDIS_URL`                                           | required, e.g. `redis://localhost:6379/0` (`rediss://` for Upstash) |
| backend  | `SQLALCHEMY_DATABASE_URI`                             | default `sqlite:///quiz_app.db`         |
| backend  | `MAIL_SERVER` `MAIL_PORT` `MAIL_USE_TLS` `MAIL_USERNAME` `MAIL_PASSWORD` | Gmail app password works |
| frontend | `VITE_API_URL`                                        | backend base URL, no trailing slash, baked in at build time |

## Deploy

- **Frontend → Vercel:** root `frontend`, set `VITE_API_URL`. `vercel.json` rewrites routes to `index.html` for the SPA.
- **Backend → Render (web service):** root `backend`, build `pip install -r requirements.txt`, start `./start.sh`. It runs the Celery worker and beat next to gunicorn in one container so they share the `reports/` folder. Use a single gunicorn worker (the DB is seeded at import).
- **Redis → Upstash or Render Key Value:** put its URL in `REDIS_URL`.
- Free tiers have an ephemeral disk: SQLite resets to the seed data on restart. Fine for a demo; switch `SQLALCHEMY_DATABASE_URI` to Postgres for persistence.

## API

JWT in `Authorization: Bearer <token>`, tokens expire after 12 hours (the frontend redirects to login on a 401).

| Area    | Endpoints |
| ------- | --------- |
| Auth    | `POST /register` `/login` `/admin-login` `/logout` |
| Student | `GET /quiz-data` `/completed-quizzes` `/subject-summary` `/quiz/<id>` `/quiz-summary/<id>` · `POST /quiz-submit` · `GET /generate-user-report` |
| Admin   | `GET /fetch-details` `/admin-chart` `/fetch-students` `/quiz-management/<chapter>` `/fetch_questions/<quiz>` `/generate-admin-report` · `POST /add-subject` `/add-chapter` `/add-quiz` `/add-question` · `PUT /edit-subject/<name>` `/edit-chapter/<name>` `/edit-quiz/<name>` `/update-question/<id>` · `DELETE /delete-subject/<name>` `/delete-chapter/<name>` `/delete-quiz/<name>` `/delete-question/<id>` `/delete-student/<id>` |
| Shared  | `GET /download-report/<filename>` (students: own report only, admin: admin report only) |

## Project layout

```
backend/    app.py (Flask app) · models.py (schema + seed data) · routes.py (API)
            tasks.py (Celery) · mail.py · config.py · start.sh
frontend/   src/views (pages) · src/components · src/charts · src/router
```

## Known limitations

- Quiz grading and answers are kept simple (single correct option, A–D).
- No automated tests yet.
- JWT is stored in `localStorage`.
