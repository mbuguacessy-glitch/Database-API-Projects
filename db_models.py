from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, relationship, Session
from datetime import datetime
from dotenv import load_dotenv
import os

# create engine: it creates the connection pool and manages connections to the database
# Column, Integer, String, Text, DateTime, ForeignKey are used to define the structure of our database tables
# declarative_base is a factory function that constructs a base class for our ORM models. It is what tells SQLAlchemy "these Python classes represent database tables".
# relationship: used to define relationships. this is how you tell SQLAlchemy that two tables are connected. It is what lets you write lead.notes and get all notes for that lead automatically.
# Session: this is your conversation with the database. A session is how we interact with the database. We use it to query data, add new records, and commit changes.
# datetime — for default timestamp values.
# load_dotenv and os — for reading your DATABASE_URL from the .env file safely instead of hardcoding your password in the code.

load_dotenv()

# creates the engine — the permanent connection pool to PostgreSQL
DATABASE_URL = os.getenv("DATABASE_URL")

# tells SQLAlchemy to print every SQL statement it generates to the terminal.
engine = create_engine(DATABASE_URL, echo=True)

# This creates a base class. Every model (table) you define will inherit from it. SQLAlchemy uses this to track all your models and know which Python classes map to which database tables.
Base = declarative_base()


# this class represents the leads table. It inherits from Base so SQLAlchemy knows it is a model.
class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String)
    source = Column(String)
    status = Column(String, default="new")
    created_at = Column(DateTime, default=datetime.utcnow)

    # This creates a relationship with the Note model, allowing you to access all notes for a specific lead.
    notes = relationship("Note", back_populates="lead",
                         cascade="all, delete-orphan")
    # this controls what you see when you print a Lead object. It is very useful for debugging and logging because it gives you a clear, human-readable representation of the object.

    def __repr__(self):
        return f"<Lead id={self.id} name={self.name} status={self.status}>"


class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True)
    # This is what links the notes table to the leads table
    lead_id = Column(Integer, ForeignKey(
        "leads.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    author = Column(String, default="system")
    created_at = Column(DateTime, default=datetime.utcnow)

    # the other side of the relationship. This lets you write note.lead and get the full Lead object that the note belongs to.
    lead = relationship("Lead", back_populates="notes")

    def __repr__(self):
        return f"<Note id={self.id} author={self.author}>"


if __name__ == "__main__":
    print("\n--- 1. QUERY ALL LEADS ---")
    with Session(engine) as session:
        leads = session.query(Lead).all()
        for lead in leads:
            print(f"  {lead.name} | {lead.email} | {lead.status}")

    print("\n--- 2. FILTER LEADS ---")
    with Session(engine) as session:
        active_leads = session.query(Lead).filter(
            Lead.status == "active").all()
        for lead in active_leads:
            print(f"  {lead.name} | {lead.status}")

    print("\n--- 3. GET ONE LEAD BY EMAIL ---")
    with Session(engine) as session:
        lead = session.query(Lead).filter(
            Lead.email == "alice@example.com").first()
        print(f"  Found: {lead.name} | {lead.status}")

    print("\n--- 4. INSERT A NEW LEAD ---")
    with Session(engine) as session:
        new_lead = Lead(
            name="Jane Muthoni",
            email="jane@example.com",
            phone="0798765432",
            source="Referral",
            status="new"
        )
        session.add(new_lead)
        session.commit()
        print(f"  Inserted: {new_lead.name} with id={new_lead.id}")

    print("\n--- 5. UPDATE A LEAD ---")
    with Session(engine) as session:
        lead = session.query(Lead).filter(
            Lead.email == "jane@example.com").first()
        lead.status = "contacted"
        session.commit()
        print(f"  Updated: {lead.name} status is now {lead.status}")

    print("\n--- 6. DELETE A LEAD ---")
    with Session(engine) as session:
        lead = session.query(Lead).filter(
            Lead.email == "jane@example.com").first()
        session.delete(lead)
        session.commit()
        print(f"  Deleted: {lead.name}")

    print("\n--- 7. QUERY WITH NOTES ---")
    with Session(engine) as session:
        leads = session.query(Lead).all()
        for lead in leads:
            print(f"  {lead.name} has {len(lead.notes)} notes")

# if __name__ == "__main__" — this means "only run this code if I run this file directly". If another file imports db_models.py, this block does not run. Standard Python practice.
# with Session(engine) as session — opens a session (a conversation with the database). The with block automatically closes and cleans up the session when done, even if an error occurs.
# session.query(Lead).all() — this is SQLAlchemy generating and running this SQL for you:
