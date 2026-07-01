# System Specification: Mock Salesforce Contacts API for IBM Bob

## 1. Executive Summary

To support the rapid prototyping of the IBM Bob agentic workflow, this specification outlines a lightweight mock of the **Salesforce REST API**. 

Since the primary use case involves updating and enriching existing contacts (e.g., based on OOO emails or bounces), this mock server automatically seeds its database by parsing the `.eml` files used in the Microsoft Graph mock. It extracts sender information, generates structured contact records based on the provided sketch schema, and exposes standard Salesforce endpoints for querying and updating.

## 2. Data Dictionary & Schema Mapping

The following table maps the business requirements from the whiteboard sketch to standard Salesforce Contact object API names.

| Sketch Field | Salesforce API Name | Description |
| :--- | :--- | :--- |
| Nom | `LastName` | The contact's surname (Required in Salesforce). |
| Prenom | `FirstName` | The contact's given name. |
| Job Title | `Title` | The contact's professional title. |
| # telephone | `Phone` | The primary contact phone number. |
| Email | `Email` | The contact's email address. |

## 3. Architecture & Tech Stack

*   **Framework:** FastAPI (Python).
*   **Database:** In-memory Python dictionary (state resets on server restart).
*   **Initialization:** Auto-seeds from local `./eml_mocks` directory on startup.
*   **Base URL:** `http://127.0.0.1:8001`
*   **Simulated Endpoints:** 
    *   `GET /services/data/v58.0/query` (SOQL Query simulation)
    *   `PATCH /services/data/v58.0/sobjects/Contact/{id}` (Update Contact)

## 4. Implementation Code (`mock_salesforce_api.py`)

Deploy the following code in the same project root as your Graph API mock. It runs on port `8001` to avoid conflicts.

```python
import os
import email
import uuid
import random
from email import policy
from fastapi import FastAPI, HTTPException, Request
import uvicorn

app = FastAPI(title="Mock Salesforce Contacts API for IBM Bob")

EML_DIR = "./eml_mocks"
# In-memory database to store our mocked Salesforce contacts
mock_sfdc_db = {}

def generate_dummy_phone():
    """Generates a standard formatted dummy phone number."""
    return f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"

def seed_database_from_emls():
    """Parses local .eml files to extract names/emails and seeds the DB."""
    if not os.path.exists(EML_DIR):
        print(f"Warning: {EML_DIR} not found. DB will be empty.")
        return

    for filename in os.listdir(EML_DIR):
        if filename.endswith(".eml"):
            file_path = os.path.join(EML_DIR, filename)
            with open(file_path, 'rb') as f:
                msg = email.message_from_binary_file(f, policy=policy.default)
            
            sender = msg.get('from', '')
            if not sender:
                continue
                
            # Basic parsing of 'Name <email@domain.com>'
            name_part = sender.split('<')[0].strip().replace('"', '')
            email_part = sender.split('<')[1].strip('>') if '<' in sender else sender
            
            # Split name into First and Last
            name_tokens = name_part.split(' ')
            first_name = name_tokens[0] if name_tokens else "Unknown"
            last_name = " ".join(name_tokens[1:]) if len(name_tokens) > 1 else "Unknown"

            # Create Salesforce Contact Record
            contact_id = f"003{uuid.uuid4().hex[:12].upper()}"
            mock_sfdc_db[contact_id] = {
                "attributes": {
                    "type": "Contact",
                    "url": f"/services/data/v58.0/sobjects/Contact/{contact_id}"
                },
                "Id": contact_id,
                "FirstName": first_name,
                "LastName": last_name,
                "Email": email_part,
                "Title": "Consultant" if random.choice([True, False]) else "Director",
                "Phone": generate_dummy_phone()
            }
    print(f"Database seeded with {len(mock_sfdc_db)} contacts from EML files.")

@app.on_event("startup")
def startup_event():
    seed_database_from_emls()

@app.get("/services/data/v58.0/query")
def query_contacts(q: str):
    """
    Simulates a SOQL query. 
    Example: ?q=SELECT Id, FirstName, LastName, Email, Title, Phone FROM Contact WHERE Email = 'x'
    """
    results = []
    # simplistic mock query parsing to find by email
    for contact in mock_sfdc_db.values():
        if contact["Email"].lower() in q.lower():
            results.append(contact)
            
    # If no specific email was queried, just return all for demo purposes
    if not results and "WHERE" not in q.upper():
        results = list(mock_sfdc_db.values())

    return {
        "totalSize": len(results),
        "done": True,
        "records": results
    }

@app.patch("/services/data/v58.0/sobjects/Contact/{contact_id}")
async def update_contact(contact_id: str, request: Request):
    """Simulates updating a Salesforce contact (e.g., adding a new phone or title)."""
    if contact_id not in mock_sfdc_db:
        raise HTTPException(status_code=404, detail="Contact not found")
        
    update_data = await request.json()
    
    # Update the in-memory record
    for key, value in update_data.items():
        if key in mock_sfdc_db[contact_id]:
             mock_sfdc_db[contact_id][key] = value
             
    return HTTP_204_NO_CONTENT # Salesforce typically returns 204 for successful patches

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)