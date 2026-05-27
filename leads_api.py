from fastapi import FastAPI, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from db_models import engine, Lead, Note

app = FastAPI(title="Leads Tracker API")


# --- Pydantic schemas ---
# These define what data comes IN through the API

class LeadCreate(BaseModel):
    name: str
    email: str
    phone: str = None
    source: str = None


class LeadUpdate(BaseModel):
    status: str


class NoteCreate(BaseModel):
    content: str
    author: str = "system"


# --- Routes ---

# 1. Get all leads
@app.get("/leads")
def get_all_leads():
    with Session(engine) as session:
        leads = session.query(Lead).order_by(Lead.created_at.desc()).all()
        return [
            {
                "id": l.id,
                "name": l.name,
                "email": l.email,
                "phone": l.phone,
                "source": l.source,
                "status": l.status,
                "created_at": l.created_at
            }
            for l in leads
        ]


# 2. Get one lead with their notes
@app.get("/leads/{lead_id}")
def get_lead(lead_id: int):
    with Session(engine) as session:
        lead = session.get(Lead, lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        return {
            "id": lead.id,
            "name": lead.name,
            "email": lead.email,
            "phone": lead.phone,
            "source": lead.source,
            "status": lead.status,
            "created_at": lead.created_at,
            "notes": [
                {
                    "id": n.id,
                    "content": n.content,
                    "author": n.author,
                    "created_at": n.created_at
                }
                for n in lead.notes
            ]
        }


# 3. Create a new lead
@app.post("/leads")
def create_lead(data: LeadCreate):
    with Session(engine) as session:
        existing = session.query(Lead).filter(Lead.email == data.email).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email already exists")
        lead = Lead(
            name=data.name,
            email=data.email,
            phone=data.phone,
            source=data.source
        )
        session.add(lead)
        session.commit()
        session.refresh(lead)
        return {"id": lead.id, "message": f"Lead {lead.name} created successfully"}


# 4. Update a lead's status
@app.patch("/leads/{lead_id}/status")
def update_status(lead_id: int, data: LeadUpdate):
    with Session(engine) as session:
        lead = session.get(Lead, lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        lead.status = data.status
        session.commit()
        return {"message": f"{lead.name} status updated to {data.status}"}


# 5. Add a note to a lead
@app.post("/leads/{lead_id}/notes")
def add_note(lead_id: int, data: NoteCreate):
    with Session(engine) as session:
        lead = session.get(Lead, lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        note = Note(
            lead_id=lead_id,
            content=data.content,
            author=data.author
        )
        session.add(note)
        session.commit()
        session.refresh(note)
        return {"id": note.id, "message": "Note added successfully"}


# 6. Delete a lead
@app.delete("/leads/{lead_id}")
def delete_lead(lead_id: int):
    with Session(engine) as session:
        lead = session.get(Lead, lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        session.delete(lead)
        session.commit()
        return {"message": f"Lead {lead.name} deleted successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
