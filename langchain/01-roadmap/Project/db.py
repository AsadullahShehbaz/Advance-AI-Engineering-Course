# db.py
import os
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from dotenv import load_dotenv
from sqlalchemy import Column, DateTime, UniqueConstraint
from sqlmodel import Field, Session, SQLModel, create_engine, select

load_dotenv()


def _sqlalchemy_url(url: str) -> str:
    # Supabase gives "postgresql://..." but SQLAlchemy needs the driver name too
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


engine = create_engine(_sqlalchemy_url(os.environ["DATABASE_URL"]), pool_pre_ping=True)


class LeadStatus(str, Enum):
    new = "new"
    contacted = "contacted"
    replied = "replied"
    bounced = "bounced"
    unsubscribed = "unsubscribed"

# Statuses where we must never send another cold email or follow-up
BLOCKED_STATUSES = {LeadStatus.replied, LeadStatus.bounced, LeadStatus.unsubscribed}

# Which status can move to which
ALLOWED_TRANSITIONS = {
    LeadStatus.new:          {LeadStatus.contacted, LeadStatus.bounced, LeadStatus.unsubscribed},
    LeadStatus.contacted:    {LeadStatus.replied, LeadStatus.bounced, LeadStatus.unsubscribed},
    LeadStatus.replied:      {LeadStatus.unsubscribed},
    LeadStatus.bounced:      set(),   # final
    LeadStatus.unsubscribed: set(),   # final: opt-outs are never undone
}

class Lead(SQLModel, table=True):
    __tablename__ = "leads"
    __table_args__ = (UniqueConstraint("workspace_id", "email"),)  # no duplicate leads per workspace

    id: Optional[int] = Field(default=None, primary_key=True)
    workspace_id: str = Field(index=True)
    name: str
    email: str = Field(index=True)
    company: Optional[str] = None
    source: Optional[str] = None                      # "apollo", "csv", "manual"...
    status: str = Field(default=LeadStatus.new.value, index=True)
    last_contacted_at: Optional[datetime] = Field(
        default=None, sa_column=Column(DateTime(timezone=True))
    )
    follow_up_count: int = Field(default=0)
    thread_id: Optional[str] = None                   # links the lead to its agent conversation
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True)),
    )


def init_db() -> None:
    SQLModel.metadata.create_all(engine)              # creates the table if missing


def add_lead(workspace_id: str, name: str, email: str,
             company: str | None = None, source: str | None = None) -> tuple[Lead, bool]:
    """Returns (lead, created). created=False means the lead already existed."""
    email = email.strip().lower()
    with Session(engine, expire_on_commit=False) as session:
        existing = session.exec(
            select(Lead).where(Lead.workspace_id == workspace_id, Lead.email == email)
        ).first()
        if existing:
            return existing, False
        lead = Lead(workspace_id=workspace_id, name=name, email=email,
                    company=company, source=source)
        session.add(lead)
        session.commit()
        session.refresh(lead)
        return lead, True


def get_lead(lead_id: int) -> Lead | None:
    with Session(engine, expire_on_commit=False) as session:
        return session.get(Lead, lead_id)


def set_status(lead_id: int, new_status: LeadStatus) -> None:
    with Session(engine) as session:
        lead = session.get(Lead, lead_id)
        if not lead:
            raise ValueError(f"Lead {lead_id} not found")
        current = LeadStatus(lead.status)
        if new_status == current:
            return                                    # nothing to change
        if new_status not in ALLOWED_TRANSITIONS[current]:
            raise ValueError(f"Invalid status change: {current.value} -> {new_status.value}")
        lead.status = new_status.value
        session.add(lead)
        session.commit()

def can_cold_email(lead: Lead) -> bool:
    return LeadStatus(lead.status) not in BLOCKED_STATUSES

if __name__ == "__main__":
    import time
    init_db()

    email = f"test+{int(time.time())}@example.com"       # fresh email each run
    lead, created = add_lead("ws_001", "Test Lead", email)
    print(created, lead.status)                           # True new

    _, created = add_lead("ws_001", "Test Lead", email)   # same email
    print(created)                                        # False (duplicate blocked)

    print(can_cold_email(lead))                           # True
    set_status(lead.id, LeadStatus.contacted)
    set_status(lead.id, LeadStatus.unsubscribed)
    print(can_cold_email(get_lead(lead.id)))              # False

    try:
        set_status(lead.id, LeadStatus.new)               # not allowed
    except ValueError as e:
        print(e)                                          # Invalid status change: unsubscribed -> new                                    # False (duplicate blocked)