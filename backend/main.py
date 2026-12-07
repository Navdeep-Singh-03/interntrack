import os
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import or_
from sqlalchemy.orm import Session

from auth import create_access_token, get_current_user, hash_password, verify_password
from database import Base, engine, get_db
from agent import execute_tool, run_agent, save_chat_turn
from job_search import listing_to_dict, rank_listings
from models import ChatMessage, InternshipApplication, InternshipListing, ProfileNote, User, UserPreferences
from schemas import (ApplicationCreate, ApplicationResponse, ChatMessageResponse, ChatRequest, ChatResponse,
                     JobFitRequest, JobFitResponse, JobSearchRequest, ListingCreate, ListingResponse,
                     PreferencesResponse, PreferencesUpdate, ProfileNoteCreate, ProfileNoteResponse,
                     TokenResponse, UserLogin, UserRegister, UserResponse)
from simple_rag import analyze_job_fit, embed_text

Base.metadata.create_all(bind=engine)

app = FastAPI(title="InternTrack API")

allowed_origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
frontend_url = os.getenv("FRONTEND_URL")
if frontend_url:
    allowed_origins.append(frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserRegister, db: Session = Depends(get_db)):
    email = user_data.email.lower().strip()
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="An account with this email already exists")

    user = User(
        name=user_data.name.strip(),
        email=email,
        password_hash=hash_password(user_data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"access_token": create_access_token(user.id), "user": user}


@app.post("/auth/login", response_model=TokenResponse)
def login_user(login_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == login_data.email.lower().strip()).first()
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return {"access_token": create_access_token(user.id), "user": user}


@app.get("/auth/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@app.get("/preferences", response_model=PreferencesResponse)
def get_preferences(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    preferences = db.query(UserPreferences).filter(UserPreferences.user_id == current_user.id).first()
    if not preferences:
        return PreferencesResponse()
    return preferences


@app.put("/preferences", response_model=PreferencesResponse)
def update_preferences(data: PreferencesUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    preferences = db.query(UserPreferences).filter(UserPreferences.user_id == current_user.id).first()
    if not preferences:
        preferences = UserPreferences(user_id=current_user.id)
        db.add(preferences)
    for field, value in data.model_dump().items():
        setattr(preferences, field, value)
    db.commit()
    db.refresh(preferences)
    return preferences


@app.get("/listings", response_model=list[ListingResponse])
def get_listings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(InternshipListing).all()


@app.post("/listings", response_model=ListingResponse, status_code=status.HTTP_201_CREATED)
def create_listing(data: ListingCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    listing = InternshipListing(**data.model_dump(), embedding=embed_text(f"{data.role}. {data.description}. Skills: {', '.join(data.required_skills)}"), created_by=current_user.id)
    db.add(listing)
    db.commit()
    db.refresh(listing)
    return listing


@app.put("/listings/{listing_id}", response_model=ListingResponse)
def update_listing(listing_id: int, data: ListingCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    listing = db.query(InternshipListing).filter(InternshipListing.id == listing_id, InternshipListing.created_by == current_user.id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Your listing was not found")
    old_description = listing.description
    for field, value in data.model_dump().items():
        setattr(listing, field, value)
    if data.description != old_description:
        listing.embedding = embed_text(f"{data.role}. {data.description}. Skills: {', '.join(data.required_skills)}")
    db.commit()
    db.refresh(listing)
    return listing


@app.delete("/listings/{listing_id}")
def delete_listing(listing_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    listing = db.query(InternshipListing).filter(InternshipListing.id == listing_id, InternshipListing.created_by == current_user.id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Your listing was not found")
    db.delete(listing)
    db.commit()
    return {"message": "Listing deleted"}


@app.post("/job-search", response_model=list[ListingResponse])
def search_jobs(search: JobSearchRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    preferences = db.query(UserPreferences).filter(UserPreferences.user_id == current_user.id).first()
    listings = db.query(InternshipListing).all()
    results = rank_listings(listings, search.query, preferences, search.location, search.graduation_year, search.minimum_stipend, search.limit)
    return [listing_to_dict(result) for result in results]


@app.post("/listings/{listing_id}/save")
def save_listing_to_tracker(listing_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """The Discover button intentionally reuses the same validated save logic as the agent tool."""
    result = execute_tool("save_job_to_tracker", {"job_id": listing_id}, db, current_user)
    if not result.get("saved"):
        raise HTTPException(status_code=400, detail=result.get("message", "Could not save listing"))
    return result


@app.get("/chat/messages", response_model=list[ChatMessageResponse])
def get_chat_messages(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(ChatMessage).filter(ChatMessage.user_id == current_user.id).order_by(ChatMessage.id.asc()).limit(50).all()


@app.post("/chat", response_model=ChatResponse)
def chat_with_agent(data: ChatRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        reply = run_agent(db, current_user, data.message.strip())
        save_chat_turn(db, current_user.id, data.message.strip(), reply)
        return {"reply": reply}
    except HTTPException:
        raise
    except Exception as error:
        # Helpful while developing locally. The error does not include the API key.
        print(f"AI Assistant error: {error}")
        raise HTTPException(status_code=502, detail=f"The AI Assistant could not respond: {error}")


@app.delete("/chat/messages")
def clear_chat_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db.query(ChatMessage).filter(ChatMessage.user_id == current_user.id).delete()
    db.commit()
    return {"message": "Chat history cleared"}


@app.get("/profile-notes", response_model=list[ProfileNoteResponse])
def get_profile_notes(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(ProfileNote).filter(ProfileNote.user_id == current_user.id).order_by(ProfileNote.id.desc()).all()


@app.post("/profile-notes", response_model=ProfileNoteResponse, status_code=status.HTTP_201_CREATED)
def create_profile_note(note_data: ProfileNoteCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    note = ProfileNote(title=note_data.title.strip(), content=note_data.content.strip(), user_id=current_user.id)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.delete("/profile-notes/{note_id}")
def delete_profile_note(note_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    note = db.query(ProfileNote).filter(ProfileNote.id == note_id, ProfileNote.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Profile note not found")
    db.delete(note)
    db.commit()
    return {"message": "Profile note deleted"}


@app.post("/job-fit", response_model=JobFitResponse)
def get_job_fit(request: JobFitRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    notes = db.query(ProfileNote).filter(ProfileNote.user_id == current_user.id).all()
    return analyze_job_fit(request.job_description, notes)


@app.get("/applications", response_model=list[ApplicationResponse])
def get_applications(
    search: Optional[str] = None,
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(InternshipApplication).filter(InternshipApplication.user_id == current_user.id)
    if search:
        search_text = f"%{search.strip()}%"
        query = query.filter(or_(InternshipApplication.company.ilike(search_text), InternshipApplication.role.ilike(search_text)))
    if status_filter:
        query = query.filter(InternshipApplication.status == status_filter)
    return query.order_by(InternshipApplication.application_date.desc()).all()


@app.get("/applications/{application_id}", response_model=ApplicationResponse)
def get_application(application_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return find_user_application(application_id, db, current_user.id)


@app.post("/applications", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(application_data: ApplicationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    application = InternshipApplication(**application_data.model_dump(), user_id=current_user.id)
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@app.put("/applications/{application_id}", response_model=ApplicationResponse)
def update_application(application_id: int, application_data: ApplicationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    application = find_user_application(application_id, db, current_user.id)
    for field, value in application_data.model_dump().items():
        setattr(application, field, value)
    db.commit()
    db.refresh(application)
    return application


@app.delete("/applications/{application_id}")
def delete_application(application_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    application = find_user_application(application_id, db, current_user.id)
    db.delete(application)
    db.commit()
    return {"message": "Application deleted successfully"}


def find_user_application(application_id: int, db: Session, user_id: int) -> InternshipApplication:
    """A lookup always includes user_id, so users cannot access each other's records."""
    application = db.query(InternshipApplication).filter(
        InternshipApplication.id == application_id,
        InternshipApplication.user_id == user_id,
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    return application
