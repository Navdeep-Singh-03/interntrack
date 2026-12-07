from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

ApplicationStatus = Literal["Wishlist", "Applied", "OA", "Interview", "Offer", "Rejected"]


class UserRegister(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=6, max_length=100)


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class ApplicationCreate(BaseModel):
    company: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=120)
    status: ApplicationStatus = "Wishlist"
    location: str = Field(min_length=1, max_length=120)
    application_date: date
    deadline: Optional[date] = None
    notes: Optional[str] = None


class ApplicationResponse(ApplicationCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ProfileNoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=20, max_length=10000)


class ProfileNoteResponse(ProfileNoteCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class JobFitRequest(BaseModel):
    job_description: str = Field(min_length=50, max_length=15000)


class JobFitResponse(BaseModel):
    match_score: int = Field(ge=0, le=100)
    summary: str
    strengths: list[str]
    missing_skills: list[str]
    suggestions: list[str]
    retrieved_note_titles: list[str]


class PreferencesUpdate(BaseModel):
    skills: str = Field(default="", max_length=2000)
    graduation_year: Optional[int] = Field(default=None, ge=2024, le=2035)
    preferred_roles: str = Field(default="", max_length=1000)
    preferred_locations: str = Field(default="", max_length=1000)
    minimum_stipend: Optional[int] = Field(default=None, ge=0, le=1000000)


class PreferencesResponse(PreferencesUpdate):
    model_config = ConfigDict(from_attributes=True)


class ListingCreate(BaseModel):
    company: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=30, max_length=10000)
    required_skills: list[str] = Field(min_length=1, max_length=30)
    location: str = Field(min_length=1, max_length=120)
    graduation_year: Optional[int] = Field(default=None, ge=2024, le=2035)
    stipend: int = Field(ge=0, le=1000000)
    deadline: Optional[date] = None


class ListingResponse(ListingCreate):
    id: int
    is_demo_data: bool
    match_score: Optional[int] = None
    matching_skills: list[str] = []
    explanation: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class JobSearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1000)
    location: Optional[str] = Field(default=None, max_length=120)
    graduation_year: Optional[int] = Field(default=None, ge=2024, le=2035)
    minimum_stipend: Optional[int] = Field(default=None, ge=0, le=1000000)
    limit: int = Field(default=5, ge=1, le=10)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=3000)


class ChatResponse(BaseModel):
    reply: str


class ChatMessageResponse(BaseModel):
    id: int
    role: str
    content: str

    model_config = ConfigDict(from_attributes=True)
