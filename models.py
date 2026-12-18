from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text
)
from sqlalchemy.orm import relationship
from database import Base

# Users database model
class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    email = Column(String(255), unique=True, index=True, nullable=False)

    password = Column(String(255), nullable=False)

    role = Column(String(20), default="user", nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # One user can have multiple support tickets
    tickets = relationship(
        "SupportTicket",
        back_populates="owner",
        cascade="all, delete-orphan"
    )


# Support Tickets database model
class SupportTicket(Base):

    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)

    description = Column(Text, nullable=False)

    category = Column(String(50), nullable=False)

    priority = Column(String(20), default="Medium", nullable=False)

    status = Column(String(30), default="Open", nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Foreign key connecting ticket to its owner
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Each ticket belongs to one user
    owner = relationship(
        "User",
        back_populates="tickets"
    )
