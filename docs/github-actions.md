# Shop_ePower — GitHub Actions Plan

> **Status: Implemented (PHASE 19)**
>
> The current workflow includes tests, quality checks and Docker validation.
> PHASE 24 adds translation compilation before Django checks and tests.

---

## 1. Goal

Every push and pull request automatically validates project quality.

Pipeline responsibilities:

- install dependencies
- install gettext and compile translation catalogs
- prepare services
- Django system checks
- migration validation
- automated tests
- Docker image build
- secret safety

---

## 2. Current Pipeline

```text
Developer Push
      │
      ▼
 GitHub Actions
      │
      ▼
Checkout Repository
      │
      ▼
Setup Python 3.14
      │
      ▼
Install Dependencies
      │
      ▼
Start PostgreSQL + Redis
      │
      ▼
Django Check
      │
      ▼
Migration Check
      │
      ▼
Automated Tests
      │
      ▼
Docker Build
      │
      ▼
✅ Pipeline Passed
```

---

## 3. Current Jobs

### tests

- Ubuntu runner
- Python 3.14
- PostgreSQL service
- Redis service
- isolated test environment
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test`

### docker-build

```bash
docker build -t shop-epower-ci .
```

The Docker image is currently validated during CI. Image publishing will be added in a future CI/CD phase.

### code-quality (future)

After the diploma:

- Ruff
- formatting checks
- import ordering
- coverage
- static analysis

---

## 4. GitHub Secrets

Potential secrets:

```text
DJANGO_SECRET_KEY
DATABASE_PASSWORD
REGISTRY_USERNAME
REGISTRY_TOKEN
DEPLOY_SSH_KEY
```

Development secrets will never be reused in CI.

---

## 5. Triggers

```yaml
on:
  push:
    branches:
      - main
      - dev
  pull_request:
    branches:
      - main
```

---

## 6. Migration Validation

```bash
python manage.py makemigrations --check --dry-run
```

The workflow must fail whenever models change without a migration.

---

## 7. Test Database

CI always uses an isolated temporary database.

The workflow must never connect to development or production databases.

---

## 8. Future Improvements

```text
Push
 │
 ▼
CI
 │
 ▼
Build Image
 │
 ▼
Container Registry
 │
 ▼
Automatic Deployment
 │
 ▼
Smoke Tests
```

---

## 9. Definition of Done

- workflow stored in `.github/workflows/`
- push trigger
- pull request trigger
- Django check passes
- migration check passes
- tests pass
- Docker build passes
- CI badge integrated into the project README
- secrets remain protected
- failed pipeline blocks merge

---

## 10. Engineering Principles

- CI must be deterministic.
- Every commit should be reproducible.
- Tests must remain independent.
- Build failures should be easy to diagnose.
- CI should grow incrementally without destabilizing the project.

The initial goal is a reliable, fast feedback loop. Deployment automation will
be added only after the CI pipeline becomes stable.

---

## 11. Current CI Status

The current GitHub Actions workflow provides:

- automated execution on pushes to `dev` and `main`;
- validation of pull requests targeting `main`;
- Python 3.14 environment setup;
- PostgreSQL and Redis service containers;
- Django system checks;
- migration consistency validation;
- execution of the complete automated test suite;
- Docker image validation;
- protected `main` branch through required CI checks.

The next milestone is to evolve the current CI pipeline into a full CI/CD
process with automated image publishing and deployment.

## RU/ENG translation compilation — PHASE 24

The `test` job installs GNU gettext and runs the following from `src`
before Django checks and automated tests:

```bash
poetry run django-admin compilemessages -l ru
```

Track `.po` sources; do not track generated `.mo` files.
The Dockerfile also compiles catalogs, with `.mo` excluded from build inputs.
Compose compiles again before web startup because its source bind mount
hides image files. Worker and beat wait for web readiness.

On 2026-12-04, 4 local config tests and manual navbar checks passed; the
built-image catalog returned «Каталог» and Compose syntax validation passed.
Execution of the updated GitHub Actions workflow has not yet been reported.
See the [phase plan and current verification evidence](phase-24-ru-en-localization.md).

Later on 2026-12-04 the user confirmed focused shared-page translation and
the expanded existing password-reset scenario GREEN on RU/ENG. A fresh
related batch, full-project run and updated CI execution were pending at that checkpoint.
The next-session checklist is recorded in the
[localization handoff](phase-24-ru-en-localization.md#localization-next-session).

On 2026-12-07, the user confirmed the related shared-interface batch:
19 tests in 8.627 seconds, scoped Ruff and manual RU/ENG verification passed.
Step 2 is closed; catalog localization is next. This is local verification,
not confirmation of a new GitHub Actions or full-project run.

On 2026-12-10, the user confirmed the full local localization regression:
1239 tests in 1645.142 seconds — OK. Updated GitHub Actions execution has
not yet been reported; local success does not confirm a CI run.
