from datetime import datetime

from sqlalchemy import String, Text, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Club(Base):
    __tablename__ = "clubs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str] = mapped_column(String(500), nullable=False)
    logo_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    contact_info: Mapped[str | None] = mapped_column(String(255), nullable=True)
    recruitment_status: Mapped[str] = mapped_column(String(20), nullable=False, default="closed")
    recruitment_desc: Mapped[str | None] = mapped_column(Text, nullable=True)
    recruitment_quota: Mapped[int | None] = mapped_column(Integer, nullable=True)
    recruitment_deadline: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    organizer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # 关系
    organizer = relationship("User", back_populates="managed_club", lazy="selectin")
    tags = relationship("ClubTag", back_populates="club", lazy="selectin", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="club", lazy="selectin")


class ClubTag(Base):
    __tablename__ = "club_tags"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    club_id: Mapped[int] = mapped_column(ForeignKey("clubs.id", ondelete="CASCADE"), nullable=False, index=True)
    tag: Mapped[str] = mapped_column(String(50), nullable=False)

    club = relationship("Club", back_populates="tags")
