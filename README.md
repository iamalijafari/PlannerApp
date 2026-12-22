<div align="center">

# PlannerApp

**Turn long-term goals into yearly, monthly, weekly, and daily action.**

[![CI](https://github.com/iamalijafari/PlannerApp/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/iamalijafari/PlannerApp/actions/workflows/ci.yml)
[![.NET 9](https://img.shields.io/badge/.NET-9.0-512BD4?logo=dotnet&logoColor=white)](https://dotnet.microsoft.com/)
[![Next.js 16](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![PostgreSQL 16](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![License: MIT](https://img.shields.io/badge/License-MIT-2EA44F.svg)](LICENSE)

[**Live Demo**](https://plannerapp-web.onrender.com/) · [Deployment Guide](docs/DEPLOYMENT.md)

<img src="assets/readme-hero.png" alt="Weekly planner showing today’s first open task alongside its parent week" width="100%" />

</div>

PlannerApp is an open-source, bilingual planning platform built to demonstrate production-minded full-stack engineering. A top-level goal becomes an ordered hierarchy of yearly, monthly, weekly, and daily plans, while English/Persian localization and Gregorian/Jalali date handling keep the experience accessible in both left-to-right and right-to-left layouts.

[Persian mobile view](assets/agenda-mobile-fa.png) · [Run the local review with synthetic plans](tools/agenda-review/README.md)

## Why this project stands out

| Area         | Implementation                                                                                                 |
| ------------ | -------------------------------------------------------------------------------------------------------------- |
| Backend      | ASP.NET Core 9 REST API organized with Clean Architecture, dependency injection, repositories, and services    |
| Frontend     | Next.js 16 App Router, React 19, TypeScript, responsive UI, and centralized API access                         |
| Data         | PostgreSQL 16, Entity Framework Core migrations, UTC date normalization, and deterministic due-date ordering   |
| Localization | English-first UI, Persian dictionaries, RTL presentation, and Gregorian/Jalali date selection                |
| Quality      | xUnit unit tests, NSubstitute test doubles, coverage collection, linting, type-checking, and production builds |
| Delivery     | Render web services, Neon PostgreSQL, multi-stage Dockerfiles, Docker Compose, health checks, and GitHub Actions CI |

## Motivation

PlannerApp grew out of a personal need. I regularly break down long-term goals into yearly, monthly, weekly, and daily plans, but managing this hierarchy consistently became increasingly difficult.

I built PlannerApp to turn that personal planning approach into a practical application—one that makes it easier to organize goals, monitor progress, and understand how everyday actions contribute to larger objectives.

What began as a solution to my own workflow evolved into a full-stack project focused on usability, maintainable architecture, automated testing, localization, and production deployment.

## Features

- Open the weekly planner at `/` to complete today’s next task or add a day to the selected week. The goal and week are remembered on this browser.
- Open `/dashboard` for total, active, completed, and overdue goal summaries.
- Track goal and overall progress from completed leaf plans without double-counting parent plans.
- Search and filter the complete goal report, then jump directly to editing or plan management.
- Create, edit, complete, and delete goals.
- Break each goal into yearly → monthly → weekly → daily plans.
- Explore and manage the entire plan hierarchy from a tree view.
- Order every returned list and nested tree level by due date.
- Start in English by default and switch to Persian with RTL-aware presentation.
- Select dates using Gregorian or Jalali calendar values.
- Normalize dates to UTC before PostgreSQL persistence.
- Inspect and exercise the REST API through Swagger UI.

## Architecture

```mermaid
flowchart TB
    UI["Next.js UI"] --> API["ASP.NET Core API"]
    API --> APP["Application services"]
    APP --> DOMAIN["Domain entities"]
    API --> INFRA["EF Core infrastructure"]
    INFRA --> APP
    INFRA --> DB[("PostgreSQL")]
```

Dependencies point toward the domain and application abstractions. The API composes the application, infrastructure, middleware, and transport models; infrastructure implements repository contracts owned by the application layer.

## Technology stack

- **API:** .NET 9, ASP.NET Core, Swashbuckle
- **Application:** C#, service layer, DTOs, mapping extensions
- **Persistence:** Entity Framework Core 9, Npgsql, PostgreSQL 16
- **UI:** Next.js 16, React 19, TypeScript, Tailwind CSS 4
- **Tests:** xUnit, NSubstitute, coverlet
- **Delivery:** Render, Neon, Docker, Docker Compose, GitHub Actions

## Live deployment

The production demo is available at **https://plannerapp-web.onrender.com/**.

| Component | Provider | Notes |
| --- | --- | --- |
| Next.js frontend | Render | Public web service built from `Dockerfile.ui` |
| ASP.NET Core API | Render | Docker web service with `/health` monitoring |
| PostgreSQL | Neon | Managed PostgreSQL with TLS-encrypted connections |

Render injects each service's runtime port. The frontend receives the API URL through `NEXT_PUBLIC_API_URL`, while the API reads its Neon connection string and exact allowed frontend origin from Render environment variables. No production credentials are committed to the repository.

This public site is a single-user portfolio demonstration without authentication or per-user data isolation. Use demonstration data only and do not enter personal, confidential, or sensitive information. Free Render services may need a short warm-up after a period of inactivity.

See the [deployment guide](docs/DEPLOYMENT.md) for configuration, environment variables, health checks, and operational notes.

## Run with Docker

### Prerequisites

- Docker Engine with Docker Compose v2
- Ports `3000`, `5010`, and `5432` available

```bash
git clone https://github.com/iamalijafari/PlannerApp.git
cd PlannerApp
git switch main
docker compose up -d --build
```

Once the containers are healthy:

| Service         | URL                           |
| --------------- | ----------------------------- |
| Web application | http://localhost:3000         |
| API             | http://localhost:5010/api     |
| Swagger UI      | http://localhost:5010/swagger |
| Health check    | http://localhost:5010/health  |

Stop the stack with:

```bash
docker compose down
```

Add `--volumes` only when you intentionally want to remove the local PostgreSQL data volume.

## Run locally

### Prerequisites

- .NET 9 SDK
- Node.js 22+
- PostgreSQL 16

### API

Set `ConnectionStrings:DefaultConnection` in `Planner.Api/appsettings.json`, then run:

```bash
dotnet restore PlannerApp.sln
dotnet ef database update \
  --project Planner.Infrastructure \
  --startup-project Planner.Api
dotnet run --project Planner.Api
```

### UI

```bash
cd planner.ui
cp .env.example .env.local
npm ci
npm run dev
```

The UI reads `NEXT_PUBLIC_API_URL`; its local default is `http://localhost:5010/api`.

## Tests and quality checks

Run the backend test suite with coverage:

```bash
dotnet test Planner.UnitTests/Planner.UnitTests.csproj \
  --collect:"XPlat Code Coverage"
```

The tests exercise:

- UTC normalization and domain validation
- service validation and repository interactions
- successful completion behavior
- failure-to-result error handling
- due-date ordering at every hierarchy level

Run the frontend checks:

```bash
cd planner.ui
npm ci
npm run lint
npm run typecheck
npm run build
```

The [CI workflow](.github/workflows/ci.yml) runs backend restore/build/tests with coverage, frontend lint/type-check/build, and Docker Compose image builds for pushes and pull requests.

## API documentation

See [docs/API.md](docs/API.md) for the endpoint catalog, request shapes, response envelope, date conventions, and Swagger instructions.

The primary resource hierarchy is:

```text
Goal
└── YearlyPlan
    └── MonthlyPlan
        └── WeeklyPlan
            └── DailyPlan
```

Progress reporting treats the deepest plan in every branch as a leaf. A daily
plan is normally a leaf, while a weekly, monthly, or yearly plan is also a leaf
when it has no children:

```text
Progress = completed leaf plans / total leaf plans × 100
```

The dashboard consumes the dedicated `GET /api/report/goals-progress` endpoint,
so the API remains the single source of truth for hierarchy aggregation and
goal status.

## Repository structure

```text
PlannerApp/
├── Planner.Domain/          # Entities and domain invariants
├── Planner.Application/     # Use cases, DTOs, contracts, and mappings
├── Planner.Infrastructure/  # EF Core, repositories, and migrations
├── Planner.Api/             # Controllers, transport models, and middleware
├── Planner.UnitTests/       # Domain and application unit tests
├── planner.ui/              # Next.js application
├── docs/                    # Focused technical documentation
├── assets/                  # README and social media artwork
├── .github/workflows/       # Automated build and test pipeline
├── Dockerfile.api
├── Dockerfile.ui
└── docker-compose.yml
```

## Project documentation

- [API reference](docs/API.md)
- [Render and Neon deployment guide](docs/DEPLOYMENT.md)
- [Engineering and refactoring notes](REFACTORING_SUMMARY.md)
- [Documentation index](DOCUMENTATION_INDEX.md)
- [MIT license](LICENSE)

## Portfolio assets

- [`assets/github-social-preview.png`](assets/github-social-preview.png) — 1280 × 640
- [`assets/readme-hero.png`](assets/readme-hero.png) — 1440 × 900
- [`assets/linkedin-post.png`](assets/linkedin-post.png) — 1200 × 627

GitHub social previews are configured in the repository's **Settings → General → Social preview** panel using the prepared social-preview image.

## Scope and next steps

PlannerApp is publicly accessible as a single-user portfolio demonstration, not a production multi-user service. It does not provide accounts or per-user data isolation, so visitors should use demonstration data only. Authentication/authorization, observability, rate limiting, automated backups, and integration/end-to-end tests are the main priorities before production use.

## License

PlannerApp is available under the [MIT License](LICENSE).
