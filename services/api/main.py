from __future__ import annotations

from fastapi import FastAPI

from services.api.routes import alerts, cases, demo, health, playbooks, tools


app = FastAPI(
    title="Atlas MDR Automation Lab",
    version="0.1.0",
    description="Local-first AI-assisted SOAR workflow and security automation lab.",
)

app.include_router(health.router)
app.include_router(alerts.router)
app.include_router(cases.router)
app.include_router(playbooks.router)
app.include_router(tools.router)
app.include_router(demo.router)

