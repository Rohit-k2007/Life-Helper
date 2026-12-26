import asyncio

from fastapi import APIRouter, HTTPException, Query

from app.models.college_schemas import (
    CollegeCreate,
    CollegeListResponse,
    CollegeRecord,
    CollegeSyncRequest,
    CollegeSyncResponse,
)
from app.services.college_service import (
    add_college,
    filter_colleges,
    get_college,
    sync_colleges_to_rag,
)


router = APIRouter(prefix="/api/colleges", tags=["Rajasthan Colleges"])


@router.get("", response_model=CollegeListResponse)
async def list_colleges(
    city: str | None = Query(default=None, max_length=100),
    district: str | None = Query(default=None, max_length=100),
    stream: str | None = Query(default=None, max_length=100),
    degree: str | None = Query(default=None, max_length=100),
    specialization: str | None = Query(default=None, max_length=150),
    search: str | None = Query(default=None, max_length=200),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> CollegeListResponse:
    items, total = await asyncio.to_thread(
        filter_colleges,
        city=city,
        district=district,
        stream=stream,
        degree=degree,
        specialization=specialization,
        search=search,
        offset=offset,
        limit=limit,
    )
    return CollegeListResponse(
        total=total,
        offset=offset,
        limit=limit,
        items=items,
    )


@router.post("", response_model=CollegeRecord, status_code=201)
async def create_college(payload: CollegeCreate) -> CollegeRecord:
    try:
        return await asyncio.to_thread(add_college, payload)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/sync-to-rag", response_model=CollegeSyncResponse)
async def sync_to_rag(payload: CollegeSyncRequest) -> CollegeSyncResponse:
    colleges_synced, chunks_added = await sync_colleges_to_rag(
        tenant_id=payload.tenant_id,
        mode=payload.mode.value,
    )
    return CollegeSyncResponse(
        tenant_id=payload.tenant_id,
        mode=payload.mode,
        colleges_synced=colleges_synced,
        chunks_added=chunks_added,
    )


@router.get("/{college_id}", response_model=CollegeRecord)
async def get_college_by_id(college_id: str) -> CollegeRecord:
    record = await asyncio.to_thread(get_college, college_id)
    if record is None:
        raise HTTPException(status_code=404, detail="College not found.")
    return record
