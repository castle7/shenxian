#!/usr/bin/env python3
"""FastAPI 服务"""
import json
from collections import Counter
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
WEB_DIR = ROOT / "web"

app = FastAPI(title="神话人物图谱 API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_json(name):
    p = DATA_DIR / name
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


deities = load_json("deities_full.json") or []
relations = load_json("relations_full.json") or []
search_index = load_json("search_index.json") or {}
deity_map = {d["id"]: d for d in deities}


@app.get("/api/stats")
def stats():
    niche_counter = Counter()
    source_counter = Counter()
    for d in deities:
        for n in d["ecological_niche"]:
            niche_counter[n] += 1
        for s in d["sources"]:
            source_counter[s] += 1
    return {
        "total_deities": len(deities),
        "total_relations": len(relations),
        "niche": dict(niche_counter.most_common()),
        "sources": dict(source_counter.most_common()),
    }


@app.get("/api/deities")
def list_deities(
    offset: int = 0,
    limit: int = Query(50, le=500),
    niche: str | None = None,
    source: str | None = None,
):
    result = deities
    if niche:
        result = [d for d in result if niche in d["ecological_niche"]]
    if source:
        result = [d for d in result if source in d["sources"]]
    return {
        "total": len(result),
        "offset": offset,
        "limit": limit,
        "items": result[offset:offset + limit],
    }


@app.get("/api/deities/{deity_id}")
def get_deity(deity_id: str):
    d = deity_map.get(deity_id)
    if not d:
        raise HTTPException(404, f"deity {deity_id} not found")
    return d


@app.get("/api/search")
def search(q: str, limit: int = 20):
    q = q.strip()
    if not q:
        return {"items": []}
    hits = []
    for name, did in search_index.items():
        if q in name:
            hits.append(deity_map[did])
            if len(hits) >= limit:
                break
    return {"items": hits}


@app.get("/api/relations/{deity_id}")
def get_relations(deity_id: str):
    if deity_id not in deity_map:
        raise HTTPException(404, "not found")
    outgoing = [r for r in relations if r["source"] == deity_id]
    incoming = [r for r in relations if r["target"] == deity_id]
    return {"id": deity_id, "outgoing": outgoing, "incoming": incoming}


@app.get("/api/graph")
def get_graph(limit: int = Query(3000, le=5000), niche: str | None = None):
    nodes = deities
    if niche:
        nodes = [d for d in nodes if niche in d["ecological_niche"]]
    nodes = nodes[:limit]
    ids = {n["id"] for n in nodes}
    edges = [r for r in relations if r["source"] in ids and r["target"] in ids]
    return {
        "nodes": [
            {
                "id": n["id"],
                "name": n["name"],
                "aliases": n.get("aliases", []),
                "faction": n.get("faction", "民间"),
                "faction_all": n.get("faction_all", []),
                "niche": n.get("ecological_niche", []),
                "sources": n.get("sources", []),
                "functions": n.get("functions", []),
                "time_tags": n.get("time_tags", []),
                "texts": n.get("texts", []),
                "spaces": n.get("spaces", []),
                "worship_modes": n.get("worship_modes", []),
                "documentary_basis": n.get("documentary_basis", []),
                "rituals": n.get("rituals", []),
                "notes": n.get("notes", ""),
            }
            for n in nodes
        ],
        "edges": edges,
    }

# 挂载 data 目录到 /data
if DATA_DIR.exists():
    app.mount("/data", StaticFiles(directory=str(DATA_DIR)), name="data")
# 挂载前端
if WEB_DIR.exists():
    app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")