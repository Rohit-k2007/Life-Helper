import json
import threading
import uuid
from pathlib import Path
from typing import Any

from app.models.college_schemas import (
    CollegeCreate,
    CollegeRecord,
)
from app.services.rag_service import clear_collection, ingest_document


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "rajasthan_colleges.json"
_write_lock = threading.Lock()


def _load_records() -> list[CollegeRecord]:
    if not DATA_PATH.exists():
        return []

    with DATA_PATH.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    if not isinstance(payload, list):
        raise RuntimeError("Rajasthan college data must be a JSON array.")
    return [CollegeRecord.model_validate(item) for item in payload]


def _write_records(records: list[CollegeRecord]) -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = DATA_PATH.with_suffix(".tmp")
    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(
            [record.model_dump(mode="json") for record in records],
            file,
            ensure_ascii=False,
            indent=2,
        )
        file.write("\n")
    temporary_path.replace(DATA_PATH)


def load_colleges() -> list[CollegeRecord]:
    return _load_records()


def get_college(college_id: str) -> CollegeRecord | None:
    return next(
        (record for record in _load_records() if record.id == college_id),
        None,
    )


def filter_colleges(
    *,
    city: str | None = None,
    district: str | None = None,
    stream: str | None = None,
    degree: str | None = None,
    specialization: str | None = None,
    search: str | None = None,
    offset: int = 0,
    limit: int = 20,
) -> tuple[list[CollegeRecord], int]:
    records = _load_records()
    normalized_search = search.strip().casefold() if search else None

    def matches(record: CollegeRecord) -> bool:
        if city and record.location.city.casefold() != city.strip().casefold():
            return False
        if (
            district
            and record.location.district.casefold() != district.strip().casefold()
        ):
            return False

        course_values = [
            (
                course.stream.casefold(),
                course.degree.casefold(),
                course.specialization.casefold(),
            )
            for course in record.courses
        ]
        if stream and not any(value[0] == stream.strip().casefold() for value in course_values):
            return False
        if degree and not any(value[1] == degree.strip().casefold() for value in course_values):
            return False
        if (
            specialization
            and not any(
                value[2] == specialization.strip().casefold()
                for value in course_values
            )
        ):
            return False

        if normalized_search:
            searchable = " ".join(
                [
                    record.name,
                    record.location.city,
                    record.location.district,
                    record.location.address,
                    *(course.stream for course in record.courses),
                    *(course.degree for course in record.courses),
                    *(course.specialization for course in record.courses),
                ]
            ).casefold()
            if normalized_search not in searchable:
                return False
        return True

    filtered = [record for record in records if matches(record)]
    return filtered[offset : offset + limit], len(filtered)


def add_college(payload: CollegeCreate) -> CollegeRecord:
    with _write_lock:
        records = _load_records()
        normalized_name = payload.name.strip().casefold()
        if any(record.name.strip().casefold() == normalized_name for record in records):
            raise ValueError("A college with this name already exists.")

        record = CollegeRecord(
            id=f"rajasthan-{uuid.uuid4().hex}",
            **payload.model_dump(),
        )
        records.append(record)
        _write_records(records)
        return record


def college_to_rag_text(record: CollegeRecord) -> str:
    data: dict[str, Any] = record.model_dump(mode="json")
    return json.dumps(data, ensure_ascii=False, indent=2)


async def sync_colleges_to_rag(
    tenant_id: str,
    mode: str,
) -> tuple[int, int]:
    records = _load_records()
    await clear_collection(tenant_id=tenant_id, mode=mode)

    chunks_added = 0
    for record in records:
        chunks_added += await ingest_document(
            tenant_id=tenant_id,
            mode=mode,
            filename=f"college:{record.id}.json",
            text=college_to_rag_text(record),
        )
    return len(records), chunks_added
