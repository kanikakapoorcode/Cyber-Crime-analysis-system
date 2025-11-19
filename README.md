
# Cybercrime Reporting & Intelligence System

Modern full‑stack platform for cybercrime reporting, investigation and intelligence. It combines a PostgreSQL database, Flask REST API, machine learning services (Isolation Forest + LOF anomaly detection and hotspot risk forecasting), a React operations console, and a Streamlit analytics dashboard.

## Architecture

```
cybercrime_project/
│
├── backend/                  # Flask API + ML jobs
│   ├── app.py                # App factory + blueprint wiring
│   ├── config.py             # DATABASE_URL, JWT secret, upload dirs
│   ├── models.py             # SQLAlchemy ORM models
│   ├── crud.py               # Business logic helpers / DB access
│   ├── schemas.py            # Pydantic request/response contracts
│   ├── routes/               # REST blueprints (crimes, reports, admin...)
│   ├── ml/                   # anomaly.py + hotspot.py
│   ├── seed.py               # Synthetic data generator
│   ├── requirements.txt
│   └── uploads/evidence/     # User provided artifacts
│
├── cybercrime-architecture/  # React 18 admin & user console
│   └── src/ (pages, components, API clients)
│
├── dashboard/                # Streamlit situational dashboard
└── README.md
```

## Feature Highlights

- **User module** – submit cybercrime reports (type, severity, IP, evidence upload). Track approval status, receive notifications, export evidence.
- **Admin panel** – triage and approve/reject reports, manage users/roles, ban accounts, export CSVs, run ML jobs on demand.
- **Crime database** – rich schema for crimes, suspects, victims, evidence, anomalies, forecasts, and notifications.
- **Machine learning** – Isolation Forest + Local Outlier Factor for anomaly scoring, heuristic risk scoring for hotspot forecasts (High/Medium/Low per city).
- **Data automation** – CLI seeding with 1,000+ synthetic crimes, ML jobs exposed through API + UI, CSV export endpoint, background evidence storage.
- **Dashboards** – React executive dashboard, Streamlit analytics workspace, hotspot bar charts, anomaly tables, approvals queue, ML operations console.

## Tech Stack

- **Backend:** Python 3.11, Flask, SQLAlchemy, Pydantic, Flask-JWT-Extended, PostgreSQL (default) or SQLite for local demos.
- **ML:** pandas, NumPy, scikit-learn IsolationForest & LocalOutlierFactor.
- **Frontend:** React 18, React Router v6, Axios, Chart.js, modern dashboard UI components.
- **Analytics:** Streamlit for quick-look metrics.

## Backend Setup

1. **Create and activate a virtual environment**

   ```bash
   cd backend
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the database**

   - Default `DATABASE_URL` in `backend/config.py` targets PostgreSQL:
     ```
     postgresql+psycopg2://postgres:root@localhost:5432/cybercrime
     ```
   - Override via environment variable to switch to SQLite or another Postgres instance:
     ```bash
     set DATABASE_URL=sqlite:///cybercrime.db          # Windows
     export DATABASE_URL=sqlite:///cybercrime.db       # macOS/Linux
     ```

4. **Create tables**

   ```bash
   python create_db.py
   ```

5. **Seed synthetic data (optional but recommended)**

   ```bash
   python seed.py --n_crimes 1200 --months_back 14 --seed_people 300 --evidence_prob 0.4 --clear
   ```

6. **Run the API**

   ```bash
   python app.py
   # API served on http://127.0.0.1:5000
   ```

## Frontend Setup (React Console)

```bash
cd cybercrime-architecture
npm install
REACT_APP_API_BASE_URL=http://127.0.0.1:5000 npm start
```

Routes include executive dashboards, crimes registry, anomalies, forecasts, admin approvals, ML console, and user self-service pages (report crime, my reports, notifications).

## Streamlit Dashboard (Optional)

```bash
cd dashboard
streamlit run app.py
```

The dashboard connects to the same database (default `backend/app.db` if using SQLite) and surfaces monthly volume, geo summaries, and forecast tables.

## Machine Learning Jobs

- **CLI:** invoke `python -m ml.anomaly` or `python -m ml.hotspot` inline, or simply hit the admin endpoints below.
- **REST:** `POST /api/ml/anomalies/run` and `POST /api/ml/forecasts/run` regenerate tables in-place.
- **UI:** The React ML Operations console exposes both jobs with status toasts and CSV exports.

Anomaly pipeline requires ≥10 crime rows. Hotspot forecasting recalculates a normalized severity-based risk score per city/state for the current month.

## Key API Endpoints

### Auth
- `POST /api/auth/register` – create user (returns id + username)
- `POST /api/auth/login` – returns JWT access token

### Crimes
- `GET /api/crimes`
- `POST /api/crimes`
- `GET /api/crimes/<crime_id>`
- `PUT /api/crimes/<crime_id>`
- `DELETE /api/crimes/<crime_id>`

### Reports & Approvals
- `POST /api/reports` – submit a report (JSON or multipart with `evidence`)
- `GET /api/reports/pending?status=PENDING|APPROVED|REJECTED`
- `POST /api/reports/<report_id>/approve`
- `POST /api/reports/<report_id>/reject`
- `GET /api/reports/evidence/<filename>` – download stored artifacts

### User Self-Service
- `POST /api/user/reports` – same payload as `/api/reports`
- `GET /api/user/reports/<user_id>`
- `GET /api/user/dashboard/<user_id>`
- `GET /api/user/notifications/<user_id>?unread=true`
- `PATCH /api/user/notifications/<notification_id>/read`

### Admin Suite
- `GET /api/admin/pending?status=PENDING`
- `POST /api/admin/pending/<id>/approve|reject`
- `GET /api/admin/users`
- `PATCH /api/admin/users/<id>` – update role or ban flag
- `GET /api/admin/ml/summary` – quick totals
- `POST /api/admin/ml/anomalies/run`
- `POST /api/admin/ml/forecasts/run`
- `GET /api/admin/reports/export?resource=crimes|anomalies|forecasts|pending_reports&format=csv`

### Machine Learning
- `POST /api/ml/anomalies/run`
- `GET /api/ml/anomalies`
- `POST /api/ml/forecasts/run`
- `GET /api/ml/forecasts`

All endpoints accept/return JSON unless specified. Evidence uploads store files under `backend/uploads/evidence` with secure filenames.

## CSV Export

`GET /api/admin/reports/export` streams CSVs for crimes, anomalies, forecasts, or pending reports. The React ML console wraps this endpoint with blob downloads.

## Testing

```
python backend/tests/run_tests.py
```

The runner seeds a lightweight dataset, executes ML jobs, and validates row counts. Ensure `DATABASE_URL` targets a disposable database before running tests.

## Troubleshooting

- **`value too long for type character varying(45)`** – extend the column length in `models.py` (e.g., IP addresses set to 255 chars).
- **PostgreSQL connection refused** – confirm the DSN in `config.py` matches your local credentials and the server is running.
- **Not enough crime data for anomalies** – seed more rows or create crimes via API/UI before invoking `/api/ml/anomalies/run`.
- **Evidence uploads failing** – verify extensions are within `{png, jpg, jpeg, pdf}` and the `backend/uploads/evidence` directory is writable.

## Future Enhancements

- JWT role-based guards + refresh tokens
- Real file storage (S3/Azure/GCS) for evidence
- Heatmap visualization layer
- Automated notifications (email/SMS/web push)
- Asynchronous ML retraining jobs via Celery/RQ

---

This project is designed for academic demonstrations, research prototypes, and end-to-end cybercrime analytics showcases. Clone, configure your database, and start experimenting with reporting workflows, anomaly detection, and hotspot forecasting. Happy building!
