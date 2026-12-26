from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.models.schemas import ChatMode


class CollegeLocation(BaseModel):
    city: str = Field(min_length=1, max_length=100)
    district: str = Field(min_length=1, max_length=100)
    address: str = Field(min_length=1, max_length=500)
    campus_type: str = Field(min_length=1, max_length=100)


class CollegeCourse(BaseModel):
    stream: str = Field(min_length=1, max_length=100)
    degree: str = Field(min_length=1, max_length=100)
    specialization: str = Field(min_length=1, max_length=150)
    subjects_curriculum_highlights: list[str] = Field(
        default_factory=list,
        max_length=50,
    )


class CollegeFees(BaseModel):
    tuition_fee_range: str = Field(min_length=1, max_length=300)
    hostel_mess_fee: str = Field(min_length=1, max_length=300)
    management_nri_quota: str = Field(min_length=1, max_length=300)
    scholarships: list[str] = Field(default_factory=list, max_length=50)


class CollegeInternalDetails(BaseModel):
    academic_structure: str = Field(min_length=1, max_length=500)
    hostel_campus_facilities: list[str] = Field(
        default_factory=list,
        max_length=50,
    )
    evaluation_pattern: str = Field(min_length=1, max_length=500)
    seat_intake: str = Field(min_length=1, max_length=300)
    student_clubs_labs: list[str] = Field(default_factory=list, max_length=50)


class CollegePlacementDetails(BaseModel):
    median: str = Field(min_length=1, max_length=300)
    average: str = Field(min_length=1, max_length=300)
    top_recruiters: list[str] = Field(default_factory=list, max_length=50)


class CollegeExternalDetails(BaseModel):
    entrance_exams: list[str] = Field(default_factory=list, max_length=50)
    cutoffs: str = Field(min_length=1, max_length=500)
    placements: CollegePlacementDetails
    affiliation_rankings: list[str] = Field(default_factory=list, max_length=50)


class CollegeBase(BaseModel):
    name: str = Field(min_length=1, max_length=250)
    location: CollegeLocation
    courses: list[CollegeCourse] = Field(min_length=1, max_length=100)
    fees: CollegeFees
    internal_details: CollegeInternalDetails
    external_details: CollegeExternalDetails
    data_as_of: str = Field(min_length=4, max_length=30)
    verification_status: Literal[
        "seed_data_unverified",
        "officially_verified",
    ] = "seed_data_unverified"
    source_note: str = Field(min_length=1, max_length=500)

    @field_validator("name", "data_as_of", "source_note")
    @classmethod
    def strip_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be blank")
        return stripped


class CollegeCreate(CollegeBase):
    pass


class CollegeRecord(CollegeBase):
    id: str = Field(min_length=1, max_length=100)


class CollegeListResponse(BaseModel):
    total: int = Field(ge=0)
    offset: int = Field(ge=0)
    limit: int = Field(gt=0)
    items: list[CollegeRecord]


class CollegeSyncRequest(BaseModel):
    tenant_id: str = Field(min_length=1, max_length=128)
    mode: ChatMode = ChatMode.college_tutor

    @field_validator("tenant_id")
    @classmethod
    def strip_tenant(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be blank")
        return stripped


class CollegeSyncResponse(BaseModel):
    tenant_id: str
    mode: ChatMode
    colleges_synced: int = Field(ge=0)
    chunks_added: int = Field(ge=0)
