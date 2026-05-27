import requests  # used to make HTTP calls to the Airtable API
import os  # used to read environment variables for Airtable API key and base ID
# used to load environment variables from a .env file
from dotenv import load_dotenv
# used to interact with the database using SQLAlchemy sessions
from sqlalchemy.orm import Session
# import the database engine and Lead model from our db_models.py file
from db_models import engine, Lead

# LOADING CREDENTIALS
AIRTABLE_API_KEY = os.getenv("AIRTABLE_API_KEY")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")
AIRTABLE_TABLE_NAME = os.getenv("AIRTABLE_TABLE_NAME")

# The fetch function to get all records from Airtable


def fetch_airtable_records():
    url = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_NAME}"
    headers = {"Authorization": f"Bearer {AIRTABLE_API_KEY}"}

    records = []
    params = {}

    while True:
        response = requests.get(url, headers=headers, params=params)
        data = response.json()

        if "error" in data:
            print(f"Airtable error: {data['error']}")
            return []

        records.extend(data.get("records", []))

        offset = data.get("offset")
        if not offset:
            params["offset"] = offset
        else:
            break

        return records

# tHE MIGRATE FUNCTION


def migrate():
    print("Fetching records from Airtable...")
    records = fetch_airtable_records()
    print(f"Found {len(records)} records in Airtable.")

    inserted = 0
    skipped = 0

    with Session(engine) as session:
        for record in records:
            fields = record.get("fields", {})

            name = fields.get("Client Name", fields.get("name", ""))
            email = fields.get("Email", fields.get("email", ""))
            phone = fields.get("Phone", fields.get("phone", ""))
            source = fields.get("Project Type", fields.get("source", ""))
            status = fields.get("Status", fields.get("status", "new"))

            if not email:
                print(f"Skipping record with no email: {name}")
                skipped += 1
                continue

            existing = session.query(Lead).filter(Lead.email == email).first()
            if existing:
                print(f"Skipping duplicate {email}")
                skipped += 1
                continue

            lead = Lead(
                name=name,
                email=email,
                phone=phone,
                source=source,
                status=str(status).lower() if status else "new"
            )
            session.add(lead)
            inserted += 1

        session.commit()

        print(f"\n--- Migration Summary ---")
        print(f" Total fetched: {len(records)}")
        print(f" Inserted: {inserted}")
        print(f" Skipped: {skipped}")


if __name__ == "__main__":
    migrate()
