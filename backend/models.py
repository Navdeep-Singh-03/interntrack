from sqlalchemy import Boolean, Column, Date, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)

    applications = relationship("InternshipApplication", back_populates="user", cascade="all, delete")
    profile_notes = relationship("ProfileNote", back_populates="user", cascade="all, delete")
    preferences = relationship("UserPreferences", back_populates="user", uselist=False, cascade="all, delete")
    chat_messages = relationship("ChatMessage", back_populates="user", cascade="all, delete")


class InternshipApplication(Base):
    __tablename__ = "internship_applications"

    id = Column(Integer, primary_key=True, index=True)
    company = Column(String(120), nullable=False)
    role = Column(String(120), nullable=False)
    status = Column(String(30), nullable=False, default="Wishlist")
    location = Column(String(120), nullable=False)
    application_date = Column(Date, nullable=False)
    deadline = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    user = relationship("User", back_populates="applications")


class ProfileNote(Base):
    """A user-owned resume, skills, project, or experience note for the Job-Fit Assistant."""
    __tablename__ = "profile_notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    user = relationship("User", back_populates="profile_notes")


class UserPreferences(Base):
    """One simple editable preference record for each user."""
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True)
    skills = Column(Text, nullable=False, default="")
    graduation_year = Column(Integer, nullable=True)
    preferred_roles = Column(Text, nullable=False, default="")
    preferred_locations = Column(Text, nullable=False, default="")
    minimum_stipend = Column(Integer, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    user = relationship("User", back_populates="preferences")


class ChatMessage(Base):
    """There is no conversation id: each user has one simple message history."""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True)
    role = Column(String(20), nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    user = relationship("User", back_populates="chat_messages")


class InternshipListing(Base):
    """Demo internship index. Vectors are JSON, not pgvector, to keep setup simple."""
    __tablename__ = "internship_listings"

    id = Column(Integer, primary_key=True, index=True)
    company = Column(String(120), nullable=False)
    role = Column(String(120), nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(JSONB, nullable=False, default=list)
    location = Column(String(120), nullable=False)
    graduation_year = Column(Integer, nullable=True)
    stipend = Column(Integer, nullable=False)
    deadline = Column(Date, nullable=True)
    embedding = Column(JSONB, nullable=True)
    is_demo_data = Column(Boolean, nullable=False, default=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
