# **Build a Lead Management Database with SQLModel (Part 2)**

In Part 1, we built a context-aware outreach agent. Now we'll build its **Lead Management System** using SQLModel and PostgreSQL.

We'll learn how to create leads, prevent duplicates, retrieve leads, and update their statuses.

### **1. Install Dependencies**

```
pip install sqlmodel psycopg[binary] python-dotenv
```

### **2. Configure Environment Variables**

Create a `.env` file:

```
DATABASE_URL=postgresql://user:password@host:5432/database
```

### **3. Initialize Database Connection**

Create `db.py` and configure SQLModel to connect to PostgreSQL.

```
import osfrom dotenv import load_dotenvfrom sqlmodel import SQLModel, create_engineload_dotenv()def _sqlalchemy_url(url: str) -> str:    for prefix in ("postgresql://", "postgres://"):        if url.startswith(prefix):            return "postgresql+psycopg://" + url[len(prefix):]    return urlengine = create_engine(    _sqlalchemy_url(os.environ["DATABASE_URL"]),    pool_pre_ping=True)
```

`pool_pre_ping=True` checks database connections before using them, helping avoid stale connections.

### **4. Define Lead Status**

Use Python's Enum to maintain consistent lead statuses.

```
from enum import Enumclass LeadStatus(str, Enum):    new = "new"    contacted = "contacted"    replied = "replied"    bounced = "bounced"    unsubscribed = "unsubscribed"
```

### **5. Create the Lead Model**

Define the database table using SQLModel.

```
from datetime import datetime, timezonefrom typing import Optionalfrom sqlalchemy import Column, DateTime, UniqueConstraintfrom sqlmodel import Field, SQLModelclass Lead(SQLModel, table=True):    __tablename__ = "leads"    __table_args__ = (        UniqueConstraint("workspace_id", "email"),    )    id: Optional[int] = Field(default=None, primary_key=True)    workspace_id: str = Field(index=True)    name: str    email: str = Field(index=True)    company: Optional[str] = None    source: Optional[str] = None    status: str = Field(default=LeadStatus.new.value, index=True)    last_contacted_at: Optional[datetime] = Field(        default=None,        sa_column=Column(DateTime(timezone=True))    )    follow_up_count: int = Field(default=0)    thread_id: Optional[str] = None    created_at: datetime = Field(        default_factory=lambda: datetime.now(timezone.utc),        sa_column=Column(DateTime(timezone=True))    )
```

**Important concepts:**

- `workspace_id`: Separates leads belonging to different workspaces.
- `UniqueConstraint`: Prevents duplicate email addresses within the same workspace.
- `Field(index=True)`: Creates database indexes for faster lookups.
- `default_factory`: Automatically generates the creation timestamp.

### **6. Create Database Tables**

```
def init_db() -> None:    SQLModel.metadata.create_all(engine)
```

`create_all()` creates missing tables without recreating existing ones.

### **7. Add a New Lead**

Create a function to insert leads while checking for duplicates.

```
from sqlmodel import Session, selectdef add_lead(    workspace_id: str,    name: str,    email: str,    company: str | None = None,    source: str | None = None):    email = email.strip().lower()    with Session(engine, expire_on_commit=False) as session:        existing = session.exec(            select(Lead).where(                Lead.workspace_id == workspace_id,                Lead.email == email            )        ).first()        if existing:            return existing, False        lead = Lead(            workspace_id=workspace_id,            name=name,            email=email,            company=company,            source=source        )        session.add(lead)        session.commit()        session.refresh(lead)        return lead, True
```

The function returns two values:

- `lead`: The existing or newly created lead.
- `created`: `True` if inserted, otherwise `False`.

### **8. Retrieve a Lead**

Use `session.get()` to retrieve a lead using its primary key.

```
def get_lead(lead_id: int) -> Lead | None:    with Session(engine, expire_on_commit=False) as session:        return session.get(Lead, lead_id)
```

If the lead doesn't exist, it returns `None`.

### **9. Update Lead Status**

Update a lead's status after sending an outreach email or receiving a reply.

```
def set_status(lead_id: int, status: LeadStatus) -> None:    with Session(engine) as session:        lead = session.get(Lead, lead_id)        if lead:            lead.status = status.value            session.add(lead)            session.commit()
```

### **10. Test Everything**

Run the database initialization and test lead creation.

```
if __name__ == "__main__":    init_db()    lead, created = add_lead(        "ws_001",        "Asadullah",        "asadullahcreative@gmail.com",        "Asadullah AI",        "Youtube Channel"    )    print(created, lead.id, lead.email, lead.status)    _, created = add_lead(        "ws_001",        "Ayan Ahmed",        "ayanahmed@gmail.com"    )    print(created)
```

**Expected output (assuming both leads are new):**

```
True 1 asadullahcreative@gmail.com new
True
```

If you run the same script again, the first lead will return `False` because it already exists.

## **Final Project Structure**

```
outreach-agent/
│
├── .env
├── db.py
├── main.py
└── requirements.txt
```

## **What You Learned**

| Concept          | Purpose                          |
| ---------------- | -------------------------------- |
| SQLModel         | Define database models           |
| Enum             | Manage lead statuses             |
| UniqueConstraint | Prevent duplicate leads          |
| Database Indexes | Improve query performance        |
| Session          | Manage database operations       |
| select()         | Query existing records           |
| commit()         | Save database changes            |
| refresh()        | Retrieve updated database values |

**Next step:** Connect this database to your LangChain outreach agent so it can retrieve leads, personalize emails, and update lead statuses automatically.

*Production note:* The duplicate-checking logic is useful for a tutorial, but concurrent requests can still insert duplicates unless the database constraint is handled (for example, with an `IntegrityError` recovery or PostgreSQL upsert). Also, always scope lead retrieval and updates by `workspace_id` in a multi-tenant application.