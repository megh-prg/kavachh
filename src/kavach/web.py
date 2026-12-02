"""Serves the web app (PWA). Files live in kavach/static."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from .models import Lang
from .scam_guide import guide_payload

STATIC = Path(__file__).parent / "static"

router = APIRouter(include_in_schema=False)

# name -> media type; only these files are served
FILES = {
    "app.js": "text/javascript",
    "guide.js": "text/javascript",
    "stats.js": "text/javascript",
    "style.css": "text/css",
    "icon-192.png": "image/png",
    "icon-512.png": "image/png",
}


@router.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html", media_type="text/html")


@router.get("/guide")
def guide_page() -> FileResponse:
    return FileResponse(STATIC / "guide.html", media_type="text/html")


@router.get("/stats")
def stats_page() -> FileResponse:
    return FileResponse(STATIC / "stats.html", media_type="text/html")


@router.get("/api/guide")
def guide_data(lang: Lang = "en", country: str = Query(default="IN", max_length=8)) -> dict:
    return guide_payload(lang, country)


@router.get("/manifest.webmanifest")
def manifest() -> FileResponse:
    return FileResponse(STATIC / "manifest.webmanifest", media_type="application/manifest+json")


@router.get("/sw.js")
def service_worker() -> FileResponse:
    # Served from the root so the worker's scope covers the whole app.
    return FileResponse(STATIC / "sw.js", media_type="text/javascript", headers={"Cache-Control": "no-cache"})


@router.get("/static/{name}")
def static_file(name: str) -> FileResponse:
    if name not in FILES:
        raise HTTPException(status_code=404)
    return FileResponse(STATIC / name, media_type=FILES[name])
