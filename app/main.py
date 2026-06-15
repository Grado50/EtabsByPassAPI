from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.services.db import create_db_and_tables
from app.routers import (
    status, sync, projects,
    stories, joints, frames, areas,
    materials, sections,
    load_patterns, load_cases, load_combos,
    groups, results, design,
)

app = FastAPI(
    title="EtabsBypassApi",
    description="Adaptador REST entre Excel/UI y ETABS via COM (OAPI)",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://127.0.0.1",
        "http://localhost:1420",
        "http://127.0.0.1:1420",
        "tauri://localhost",
        "null",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


app.include_router(status.router)
app.include_router(sync.router)
app.include_router(projects.router)
app.include_router(stories.router)
app.include_router(joints.router)
app.include_router(frames.router)
app.include_router(areas.router)
app.include_router(materials.router)
app.include_router(sections.router)
app.include_router(load_patterns.router)
app.include_router(load_cases.router)
app.include_router(load_combos.router)
app.include_router(groups.router)
app.include_router(results.router)
app.include_router(design.router)
