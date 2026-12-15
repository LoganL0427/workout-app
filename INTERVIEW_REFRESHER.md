# Workout app interview refresher

Prepared from the local code on November 4, 2026. Focus: backend `Phase1/workapp1.14`, frontend `Phase2/workapp2.12`. These are the highest numbered folders; Alembic explicitly targets backend 1.14. The root README still describes an older version. This is a code review, not verification of a running deployment or passing tests.

## Your 60-second explanation

“I built a full-stack workout tracking app with a React frontend and a FastAPI backend backed by PostgreSQL. Users can register, sign in, log workouts with exercises and individual sets, track body measurements, and view progress charts. I modeled workouts, exercises, and sets as related tables, used Pydantic for API validation, and enforced data ownership in backend queries. I added JWT authentication, Argon2 password hashing with migration support for older bcrypt hashes, Alembic database migrations, and API integration tests.”

Use this as a factual outline in your own words. Explain your actual motivations and contribution; those cannot be inferred from source code.

## Architecture and source map

```text
React components → fetch / JSON + Bearer token → FastAPI routes
                                              ↓
                           Pydantic validation + dependencies
                                              ↓
                           SQLAlchemy session / ORM → PostgreSQL

Alembic manages database schema changes.
pytest + FastAPI TestClient exercise the API against a test database.
```

| File | What to revisit |
| --- | --- |
| `Phase1/workapp1.14/workapp1_14.py` | Routes, ownership queries, transaction boundaries, CORS |
| `Phase1/workapp1.14/models.py` | Tables, foreign keys, relationships, cascades, constraints |
| `Phase1/workapp1.14/schemas.py` | API request/response shapes and input validation |
| `Phase1/workapp1.14/security.py` | Hashing, JWT creation/verification, authenticated user dependency |
| `Phase1/workapp1.14/database.py` | Engine, session factory, session lifecycle |
| `Phase1/workapp1.14/tests/` | Expected behavior and isolation tests |
| `migrations/env.py` and `migrations/versions/` | Schema history and model metadata |
| `Phase2/workapp2.12/src/App.jsx` | Authentication, shared state, navigation, loading data |
| `Phase2/workapp2.12/src/components/WorkoutForm.jsx` | Nested form state and create/edit requests |
| `Phase2/workapp2.12/src/components/Progress.jsx` | Exercise search and chart data calculations |
| `Phase2/workapp2.12/src/components/ExerciseSummary.jsx` | Frequency, set counts, personal/recent records |
| `Phase2/workapp2.12/src/components/BodyMetrics.jsx` | Body measurement history and presentation |
| `Phase2/workapp2.12/src/components/Profile.jsx` | Email/password forms and unit preference |

## Database model

- A user has many workouts and body metric entries.
- A workout has many workout exercises.
- A workout exercise has many exercise sets.
- IDs are UUID strings. Foreign keys express parent relationships.
- Workout fields: type, notes, date, owner.
- Exercise fields: name and position within a workout.
- Set fields: set number, repetitions, optional weight and RPE.
- Body metric entries hold a date and optional height, weight, waist, chest, shoulders, hips, arms, thighs, calves, and neck measurements.
- User fields include unique username/email, password hash, and unit preference.

Two composite uniqueness constraints are especially useful to explain: `(workout_id, position)` prevents two exercises occupying the same slot, and `(workout_exercise_id, set_number)` prevents duplicate set numbers within one exercise. Constraints protect integrity even if requests arrive concurrently.

SQLAlchemy `back_populates` connects the two directions of a relationship. `cascade='all, delete-orphan'` on parent relationships makes ORM deletions propagate to children. This is an ORM behavior; the foreign keys do not declare SQL `ON DELETE CASCADE`.

## Trace these three flows aloud

### Login

1. React submits username/password as form data to `POST /login`.
2. FastAPI parses `OAuth2PasswordRequestForm` and looks up the username.
3. The server verifies the stored hash. Incorrect credentials return 401.
4. If the verified hash is bcrypt, the server replaces it with an Argon2 hash and commits.
5. The server signs an HS256 JWT containing the user ID in `sub` and an expiration 60 minutes ahead.
6. React stores the token in localStorage and loads profile/workout data.
7. Later requests include `Authorization: Bearer <token>`.

JWT signing protects integrity; it does not encrypt the payload. Hashing is one-way password verification, not reversible encryption. The token contains a user identifier, not the user's password.

### Create a workout

1. A controlled React form collects workout details and dynamic exercise/set arrays.
2. The form converts numeric strings to numbers and optional empty weight/RPE fields to null, then POSTs nested JSON.
3. Pydantic validates required nested lists and numeric ranges.
4. FastAPI resolves `get_db` and `get_current_user` dependencies.
5. The route assigns ownership from the authenticated user, constructs ORM parent/child objects, and adds the workout.
6. One commit persists the nested creation. A constraint violation triggers rollback and a 409 response.
7. Response schemas serialize ORM attributes into JSON; the frontend reloads workouts and closes the form.

### Access another user's exercise

The route joins exercise → workout and filters both the requested exercise ID and `Workout.user_id == current_user.id`. Sets join through both parent levels. If no owned row matches, the route returns 404. Knowing an ID never grants access.

Authentication answers “who are you?” Authorization answers “may you access this object?” CORS controls browser access across origins and does not replace either check.

## API surface

| Area | Routes |
| --- | --- |
| Accounts | `POST /users`, `POST /login` |
| Workouts | `GET/POST /workouts`, `GET/PATCH/DELETE /workouts/{id}` |
| Exercises | `POST /workouts/{id}/exercises`, `PATCH/DELETE /workout-exercises/{id}` |
| Sets | `POST /workout-exercises/{id}/sets`, `PATCH/DELETE /exercise-sets/{id}` |
| Measurements | `GET/POST /body-metrics`, `GET/PATCH/DELETE /body-metrics/{id}` |
| Profile | `GET /profile`, `PATCH /profile/email`, `/profile/password`, `/profile/unit-system` |

The code uses 401 for invalid authentication, 404 for absent/unowned resources, 409 for conflicts, and framework validation errors generally produce 422. Some business rules return 400. Do not claim create endpoints return 201: they currently use FastAPI's default 200.

## Backend concepts to know

- **Pydantic versus SQLAlchemy:** schemas validate and serialize the API contract; ORM models map Python objects to relational storage. A validated request object is not itself a database row.
- **Dependency injection:** `Depends(get_db)` supplies a request database session; `Depends(get_current_user)` verifies a bearer token and resolves its user. FastAPI manages these dependency calls.
- **Session lifecycle:** `get_db` yields a session and closes it in `finally`. Routes explicitly commit changes. Closing the session is separate from committing.
- **Commit/rollback/refresh:** commit completes the transaction, rollback recovers from failed writes, refresh reloads persisted state into an object.
- **Partial updates:** omitted fields should remain unchanged. `model_fields_set` distinguishes an omitted nullable field from explicit null, allowing notes, weight, and RPE to be cleared in selected PATCH handlers.
- **Validation:** reps/set numbers/positions must be at least 1, weight at least 0, RPE between 1 and 10, body measurements greater than 0. Creating a measurement requires at least one measurement value.
- **Migrations:** Alembic records ordered schema changes. Model metadata describes the desired model structure; migration scripts change an existing database while preserving an explicit history.
- **Concurrency:** registration performs friendly duplicate checks and also catches database uniqueness violations. A pre-check alone cannot prevent concurrent inserts.

## Frontend concepts to know

- React with JavaScript/JSX, Vite tooling, CSS, and Recharts.
- `App` owns shared data and screen/form state. Navigation uses conditional rendering and `activeView`, rather than a URL router.
- Controlled inputs use state as their value and update through event handlers.
- Props pass data down; callbacks tell the parent when a child has saved or canceled.
- `fetch` sends requests. `response.json()` parses response text into a JavaScript value; `JSON.stringify` encodes outgoing objects.
- After a successful mutation, the frontend generally refetches the relevant collection.
- New workouts are sent in one nested POST. Editing an existing workout sends several separate PATCH/POST/DELETE requests; batches use `Promise.all`.
- `useMemo` caches derived chart arrays based on dependencies. `memo(ProgressChart)` can skip renders when its props remain equal. Neither is a correctness requirement.
- `useRef` holds the exercise search input reference so the component can blur it without storing the DOM node in state.
- Profile success messages use an effect with timeout cleanup.

Progress charts select the heaviest weighted set or the highest-rep set from the first matching exercise entry in each workout. Missing weighted data is filtered out, and descending workout history is reversed for chronological plotting. With no weighted points, the chart falls back to repetitions. These are specific summaries, not estimated one-rep-max or total-volume calculations.

## Tests: what you can accurately claim

The latest backend has 43 named test functions across workout, body metric, and profile files. They cover registration/login, duplicate rejection, nested creation, ownership checks, adding/editing/deleting children, validation, nullable weight, date changes, body metric operations, profile changes, and bcrypt-to-Argon2 upgrade.

The fixture points `DATABASE_URL` at `TEST_DATABASE_URL` before importing the app. It uses Alembic downgrade/upgrade to rebuild the test schema around each test and makes requests through FastAPI TestClient. These are API integration tests involving the database, rather than just isolated unit tests.

Tests were inspected, not run for this refresher. Do not claim a passing suite, coverage percentage, frontend test coverage, or exhaustive authentication testing without checking. The fixture destroys/recreates its configured test schema, so confirm the test URL is a separate database before running it.

## Honest limitations and strong improvement answers

1. **Workout edits are not atomic.** Each HTTP request commits independently. If a later update fails, earlier changes may already be saved. A server endpoint handling the complete edit in one transaction would improve consistency.
2. **Unit support is unfinished.** The profile preference is saved, but chart/metric configuration still hardcodes pounds and inches. Do not claim complete unit conversion.
3. **Token lifecycle is basic.** Tokens live in localStorage, exposing them to JavaScript if an XSS issue occurs. There is no refresh/revocation flow shown; changing a password does not explicitly revoke existing tokens. Logging out removes the browser's token.
4. **Validation can be stronger.** Dates are strings rather than validated date types, emails are plain strings, and password fields have no length policy in the schemas. Several PATCH handlers treat null like omission rather than consistently supporting clearing optional values.
5. **Queries can scale better.** Collection responses serialize nested relationships without explicit eager loading. Review potential N+1 queries, add pagination, and evaluate indexes/query plans with actual usage.
6. **Ordering needs care.** Positions and set numbers have uniqueness constraints, but relationships do not declare an ordering. Deleting and adding entries using array indexes can also collide with existing stored positions/numbers.
7. **Client resilience can improve.** API URLs are hardcoded, error handling is repeated, and automatic session restoration/token expiry handling is limited. A shared request helper and explicit loading/error states would help.
8. **Project structure is historical.** Many numbered folders preserve iterations, but maintaining one active source tree with Git history would simplify imports, tooling, and onboarding. The README should match the current version.

Frame these as tradeoffs and next steps. Do not claim deployment, production traffic, CI, AI coaching, or measured performance improvements from this code. The README lists an AI coach as a future idea.

## Likely questions to practice without notes

1. Explain the project in one minute, then describe one concrete user flow.
2. Why did a relational database fit workouts, exercises, and sets?
3. Why keep exercises and sets in separate tables?
4. What is the difference between request validation and database constraints?
5. How do you prevent user A from editing user B's set?
6. What happens if two requests register the same username simultaneously?
7. What happens when a workout is deleted, and where is that behavior configured?
8. How do password hashing and JWT signing differ?
9. How did you migrate existing bcrypt passwords without knowing their plaintext?
10. Explain omitted versus null fields in a PATCH request.
11. What happens if one of the frontend's workout edit requests fails?
12. Why use `useMemo`, and how is it different from `memo`?
13. How do you calculate a point on the progress graph?
14. How do tests avoid using the development database?
15. What would you change before deploying this for other people?
16. Describe a real bug you encountered, how you diagnosed it, and how you verified the fix. Supply your own experience; do not invent one from this guide.

## Study plan before Monday, November 9

- **Wednesday:** Read this guide and trace login plus workout creation in the actual files. Deliver the one-minute project explanation aloud.
- **Thursday:** Draw the tables and explain keys, constraints, cascades, transactions, and ownership queries without looking.
- **Friday:** Walk through React state, nested forms, callback props, and chart transformations. Explain the multi-request edit tradeoff.
- **Saturday:** Review tests and migration files. If setting up a demo, verify the separate test database before executing tests. Prepare a real challenge/learning story.
- **Sunday:** Practice the questions aloud and rehearse a short demo. Focus on explaining choices and acknowledging limitations clearly.
- **Monday:** Brief review of your opening pitch, the three request flows, and two improvements you can explain confidently.

## Local startup reference

Use the existing environment configuration without sharing its secrets. With dependencies installed and PostgreSQL configured, apply migrations from the project root with `alembic upgrade head` when ready to update the development schema. Start the latest API from `Phase1/workapp1.14` with `uvicorn workapp1_14:api --reload`. Start the frontend from `Phase2/workapp2.12` with `npm run dev` after installing its dependencies. The API is at port 8000; CORS currently permits `http://localhost:5173` and `http://localhost:5174`. Swagger is at `http://127.0.0.1:8000/docs`.

To run the latest backend tests after verifying the test database configuration: `python -m pytest Phase1/workapp1.14/tests -q` from the project root. Startup, database reachability, and tests have not been exercised as part of preparing this document.
