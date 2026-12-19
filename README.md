# Quiz Master

A full-stack quiz platform. Admins build a catalogue of subjects, chapters, quizzes and questions. Students take timed quizzes, get scored, and track their progress through charts and downloadable reports. Reports and reminder emails are produced by background jobs.

Built for the IITM Modern Application Development II course.

**Live demo:** https://quiz-master-inky.vercel.app

> The backend runs on a free tier, so the first request after a quiet period can take about 50 seconds to wake up.

| Role    | Email                  | Password      |
| ------- | ---------------------- | ------------- |
| Admin   | `admin@gmail.com`      | `123`         |
| Student | `john.doe@example.com` | `password123` |


---

## Features

### Students

- **Sign up and log in** with email and password.
- **Quiz dashboard:** quizzes not yet attempted, grouped by subject and chapter, with duration and question count.
- **Timed quiz attempts:** countdown timer, per-question time tracking, option to skip a question.
- **Quiz summary:** every question with your answer, the correct answer, time taken and final score.
- **Progress charts:** average score per subject, correct vs incorrect vs skipped answers, and attempt history over time.
- **CSV export:** download your own quiz history, generated in the background.

### Admins

- **Content management:** create, edit and delete subjects, chapters, quizzes and questions. Deleting a parent removes everything underneath it.
- **Student management:** list students with the number of quizzes each has taken, and remove a student along with their data.
- **Analytics dashboard:** average score, average time per question and number of attempts for each subject.
- **CSV export:** download an all-students report.

### Background jobs

- **Report generation:** CSV files are built by a Celery worker so requests return immediately.
- **Monthly report:** on the 1st of each month the admin and every student receive a report by email.
- **Quiz reminders:** creating a quiz queues a reminder email to every student.

### Security

- Passwords are hashed with PBKDF2-SHA256.
- JWT authentication with 12-hour expiry. The frontend clears the token and returns to login on a 401.
- Separate student and admin roles. Admin-only endpoints reject student tokens.
- Quiz questions are sent without the correct answer. It is only revealed in the summary after submission.
- Report downloads are checked for ownership. A student can only fetch their own report.

---

## Tech stack

| Layer     | Technology                                                    |
| --------- | ------------------------------------------------------------- |
| Frontend  | Vue 3, Vue Router, Vite, Bootstrap 5, Chart.js, Axios         |
| Backend   | Flask, Flask-SQLAlchemy, Flask-Mail, Flask-CORS, PyJWT        |
| Database  | SQLite                                                        |
| Jobs      | Celery (worker and beat), Redis as broker                     |
| Hosting   | Vercel (frontend), Render (API, worker and Redis)             |

### Architecture

```
Vue SPA  ──HTTPS + JWT──▶  Flask API  ──▶  SQLite
                              │
                              └─ task.delay() ─▶ Redis ─▶ Celery worker + beat
                                                              ├─▶ reports/*.csv
                                                              └─▶ SMTP emails
```

---

## Data model

| Table        | Purpose                                                  | Relationships                          |
| ------------ | -------------------------------------------------------- | -------------------------------------- |
| `User`       | Student account                                          | has many `Scores` and `UserAnswer`     |
| `Admin`      | Administrator account                                    |                                        |
| `Subject`    | Top-level category, for example Physics                  | has many `Chapter`                     |
| `Chapter`    | Section of a subject                                     | has many `Quiz` and `Question`         |
| `Quiz`       | Timed assessment with a date and duration                | belongs to `Chapter`, has many `Question` |
| `Question`   | Multiple choice, four options stored as JSON, answer A–D | belongs to `Quiz` and `Chapter`        |
| `Scores`     | A student's result for one quiz, as a percentage         | links `User` and `Quiz`                |
| `UserAnswer` | One answer: selection, correctness and time taken        | links `User`, `Question` and `Quiz`    |

On first start the database is created and seeded with an admin, a demo student and sample subjects, chapters, quizzes and questions.

---

## Project structure

```
Quiz-Master-App-V2/
├── backend/
│   ├── app.py                 Flask app, CORS and mail setup
│   ├── config.py              Loads environment variables into the app config
│   ├── models.py              SQLAlchemy models and first-boot seed data
│   ├── routes.py              REST API and the auth decorators
│   ├── tasks.py               Celery tasks and the monthly beat schedule
│   ├── mail.py                Email helper
│   ├── requirements.txt       Python dependencies
│   ├── start.sh               Starts Celery worker and beat, then gunicorn
│   └── .env.example           Backend environment variables
│
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── vercel.json            Rewrites all routes to index.html
│   ├── .env.example           Frontend environment variables
│   └── src/
│       ├── main.js            App bootstrap and the axios 401 interceptor
│       ├── App.vue
│       ├── router/
│       │   └── index.js       Route table
│       ├── views/             One file per page
│       │   ├── login_signup.vue
│       │   ├── st_dashboard.vue
│       │   ├── quizPage.vue
│       │   ├── quizSummaryPage.vue
│       │   ├── adminDashboard.vue
│       │   ├── quizManagement.vue
│       │   └── manageStudents.vue
│       ├── components/        Reusable UI used by the views
│       │   ├── loginPage.vue, registerPage.vue
│       │   ├── sidebar.vue
│       │   ├── student_dashboard.vue, quizList.vue, student_summary.vue
│       │   ├── quizComponent.vue, quizSummary.vue
│       │   ├── adminList.vue, quizTable.vue, studentList.vue
│       ├── charts/            Chart.js components
│       │   ├── BarChartAdmin.vue, BarChartUser.vue
│       │   ├── RadarChartAdmin.vue, RadarChartUser.vue
│       │   ├── LineChart.vue, PieChart.vue, StackedBarChart.vue
│       ├── assets/
│       └── style.css
│
└── README.md
```

### Frontend routes

| Path                              | View                | Who      |
| --------------------------------- | ------------------- | -------- |
| `/`                               | Login and sign up   | everyone |
| `/dashboard`                      | Student dashboard   | student  |
| `/quiz/:quiz_id`                  | Take a quiz         | student  |
| `/quiz-summary/:quiz_id`          | Quiz result review  | student  |
| `/admin-dashboard`                | Subjects, chapters, analytics | admin |
| `/quiz-management/:chapter_name`  | Quizzes and questions of a chapter | admin |
| `/manage-students`                | Student list        | admin    |

---

## Running locally

**Prerequisites:** Python 3.10+, Node 18+, Redis.

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # set SECRET_KEY and the mail credentials
```

Start Redis, then the worker and the API in separate terminals:

```bash
redis-server
celery -A tasks.celery_app worker -B --loglevel=info
flask run                   # http://localhost:5000
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local  # VITE_API_URL=http://localhost:5000
npm run dev                 # http://localhost:5173
```

### Environment variables

**Backend** (`backend/.env`)

| Variable                  | Required | Description                                           |
| ------------------------- | -------- | ----------------------------------------------------- |
| `SECRET_KEY`              | yes      | Signs the JWTs                                        |
| `REDIS_URL`               | yes      | Redis connection URL, for example `redis://localhost:6379/0` |
| `SQLALCHEMY_DATABASE_URI` | no       | Defaults to `sqlite:///quiz_app.db`                   |
| `MAIL_SERVER`             | no       | SMTP host, for example `smtp.gmail.com`               |
| `MAIL_PORT`               | no       | Defaults to `587`                                     |
| `MAIL_USE_TLS`            | no       | Defaults to `True`                                    |
| `MAIL_USERNAME`           | no       | SMTP login and sender address                         |
| `MAIL_PASSWORD`           | no       | SMTP password or Gmail app password                   |

**Frontend** (`frontend/.env.local`)

| Variable       | Required | Description                                                      |
| -------------- | -------- | ---------------------------------------------------------------- |
| `VITE_API_URL` | yes      | Backend base URL without a trailing slash. Baked in at build time |

---

## Deployment

| Part     | Host   | Settings                                                                  |
| -------- | ------ | ------------------------------------------------------------------------- |
| Frontend | Vercel | Root directory `frontend`, framework Vite, env `VITE_API_URL`             |
| API      | Render | Web service, root directory `backend`, build `pip install -r requirements.txt`, start `sh start.sh` |
| Redis    | Render | Key Value instance in the same region, internal URL set as `REDIS_URL`    |

`start.sh` runs the Celery worker and beat next to gunicorn in one container, so they share the `reports/` folder. Keep gunicorn at a single worker because the database is seeded when the app starts.

On Render's free tier the disk is ephemeral. SQLite resets to the seed data whenever the service restarts, which suits a public demo.

---

## API reference

Authenticated endpoints expect `Authorization: Bearer <token>`.

### Authentication

| Method | Endpoint        | Description                    |
| ------ | --------------- | ------------------------------ |
| POST   | `/register`     | Create a student account       |
| POST   | `/login`        | Student login, returns a JWT   |
| POST   | `/admin-login`  | Admin login, returns a JWT     |
| POST   | `/logout`       | Log out                        |

### Student

| Method | Endpoint                | Description                                  |
| ------ | ----------------------- | -------------------------------------------- |
| GET    | `/quiz-data`            | Quizzes the student has not attempted        |
| GET    | `/completed-quizzes`    | Attempted quizzes with scores                |
| GET    | `/subject-summary`      | Per-subject averages and answer breakdown    |
| GET    | `/quiz/<id>`            | Questions of a quiz, without answers         |
| POST   | `/quiz-submit`          | Submit answers and compute the score         |
| GET    | `/quiz-summary/<id>`    | Review of an attempted quiz                  |
| GET    | `/generate-user-report` | Queue the student's CSV report               |

### Admin

| Method | Endpoint                          | Description                          |
| ------ | --------------------------------- | ------------------------------------ |
| GET    | `/fetch-details`                  | Subjects with their chapters         |
| GET    | `/admin-chart`                    | Per-subject analytics                |
| GET    | `/fetch-students`                 | All students with quiz counts        |
| GET    | `/quiz-management/<chapter>`      | Quizzes in a chapter                 |
| GET    | `/fetch_questions/<quiz>`         | Questions of a quiz                  |
| GET    | `/generate-admin-report`          | Queue the all-students CSV report    |
| POST   | `/add-subject`                    | Create a subject                     |
| POST   | `/add-chapter`                    | Create a chapter                     |
| POST   | `/add-quiz`                       | Create a quiz and email students     |
| POST   | `/add-question`                   | Add a question to a quiz             |
| PUT    | `/edit-subject/<name>`            | Update a subject                     |
| PUT    | `/edit-chapter/<name>`            | Update a chapter                     |
| PUT    | `/edit-quiz/<name>`               | Update a quiz                        |
| PUT    | `/update-question/<id>`           | Update a question                    |
| DELETE | `/delete-subject/<name>`          | Delete a subject and its contents    |
| DELETE | `/delete-chapter/<name>`          | Delete a chapter and its contents    |
| DELETE | `/delete-quiz/<name>`             | Delete a quiz and its contents       |
| DELETE | `/delete-question/<id>`           | Delete a question                    |
| DELETE | `/delete-student/<id>`            | Delete a student and their data      |

### Shared

| Method | Endpoint                    | Description                                                       |
| ------ | --------------------------- | ----------------------------------------------------------------- |
| GET    | `/download-report/<file>`   | Download a generated CSV. Students get their own, admins get the admin report |
