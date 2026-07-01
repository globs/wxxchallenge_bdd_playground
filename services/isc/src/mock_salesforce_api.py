from __future__ import annotations

import email
import os
import random
import uuid
from contextlib import asynccontextmanager
from email import policy
from pathlib import Path
from typing import Any

import duckdb
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

# Configuration des chemins
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "contacts.duckdb"
EML_DIR = BASE_DIR.parent / "outlookserver" / "data" / "vincent.gautier@ibm.com" / "ooo_emails"

# Connexion DuckDB globale
conn: duckdb.DuckDBPyConnection | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestion du cycle de vie de l'application."""
    # Startup
    print("🚀 Démarrage du Mock Salesforce API...")
    init_database()
    seed_database_from_emls()
    print("✅ API prête sur http://127.0.0.1:8001")
    yield
    # Shutdown
    global conn
    if conn:
        conn.close()
        print("👋 Connexion DuckDB fermée")


app = FastAPI(
    title="Mock Salesforce Contacts API for IBM Bob",
    version="1.0.0",
    description="API mock Salesforce avec base DuckDB pour le prototypage IBM Bob",
    lifespan=lifespan,
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db() -> duckdb.DuckDBPyConnection:
    """Retourne la connexion DuckDB globale."""
    global conn
    if conn is None:
        raise RuntimeError("Database not initialized")
    return conn


def init_database():
    """Initialise la base de données DuckDB avec le schéma des contacts."""
    global conn
    
    # Créer le répertoire data s'il n'existe pas
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Connexion à DuckDB
    conn = duckdb.connect(str(DB_PATH))
    
    # Créer la table contacts si elle n'existe pas
    conn.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            Id VARCHAR PRIMARY KEY,
            FirstName VARCHAR,
            LastName VARCHAR NOT NULL,
            Email VARCHAR UNIQUE NOT NULL,
            Title VARCHAR,
            Phone VARCHAR,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Créer un index sur l'email pour les recherches rapides
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_contacts_email ON contacts(Email)
    """)
    
    print(f"✅ Base de données initialisée : {DB_PATH}")


def generate_salesforce_id() -> str:
    """Génère un ID Salesforce réaliste au format 003XXXXXXXXXXXX."""
    return f"003{uuid.uuid4().hex[:12].upper()}"


def generate_dummy_phone() -> str:
    """Génère un numéro de téléphone factice formaté."""
    return f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"


def parse_email_sender(sender: str) -> tuple[str, str, str]:
    """
    Parse le header From d'un email pour extraire prénom, nom et email.
    
    Formats supportés:
    - "Prénom Nom" <email@domain.com>
    - Prénom Nom <email@domain.com>
    - email@domain.com
    
    Returns:
        tuple: (first_name, last_name, email)
    """
    if not sender:
        return "Unknown", "Unknown", "unknown@mock.local"
    
    # Extraire l'email
    if "<" in sender and ">" in sender:
        name_part = sender.split("<")[0].strip().replace('"', '').replace("'", "")
        email_part = sender.split("<")[1].strip(">").strip()
    else:
        name_part = ""
        email_part = sender.strip()
    
    # Parser le nom
    if name_part:
        name_tokens = name_part.split()
        first_name = name_tokens[0] if name_tokens else "Unknown"
        last_name = " ".join(name_tokens[1:]) if len(name_tokens) > 1 else "Unknown"
    else:
        # Si pas de nom, utiliser la partie avant @ de l'email
        local_part = email_part.split("@")[0] if "@" in email_part else email_part
        first_name = local_part.capitalize()
        last_name = "Unknown"
    
    return first_name, last_name, email_part


def seed_database_from_emls():
    """Parse les fichiers .eml et seed la base de données avec les contacts."""
    db = get_db()
    
    # Vérifier si la base contient déjà des contacts
    count = db.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]
    if count > 0:
        print(f"ℹ️  Base de données déjà peuplée avec {count} contacts")
        return
    
    if not EML_DIR.exists():
        print(f"⚠️  Répertoire des emails non trouvé : {EML_DIR}")
        return
    
    contacts_to_insert = []
    emails_seen = set()
    
    # Parser tous les fichiers .eml
    eml_files = list(EML_DIR.glob("*.eml"))
    print(f"📧 Parsing de {len(eml_files)} fichiers .eml...")
    
    for eml_file in eml_files:
        try:
            with open(eml_file, "rb") as f:
                msg = email.message_from_binary_file(f, policy=policy.default)
            
            sender = msg.get("From", "")
            if not sender:
                continue
            
            first_name, last_name, email_addr = parse_email_sender(sender)
            
            # Déduplication par email
            if email_addr in emails_seen or email_addr == "unknown@mock.local":
                continue
            
            emails_seen.add(email_addr)
            
            # Créer le contact
            contact = {
                "Id": generate_salesforce_id(),
                "FirstName": first_name,
                "LastName": last_name,
                "Email": email_addr,
                "Title": random.choice(["Consultant", "Director", "Manager", "Senior Consultant", "VP"]),
                "Phone": generate_dummy_phone(),
            }
            
            contacts_to_insert.append(contact)
            
        except Exception as e:
            print(f"⚠️  Erreur lors du parsing de {eml_file.name}: {e}")
            continue
    
    # Insertion en batch dans DuckDB
    if contacts_to_insert:
        try:
            db.executemany(
                """
                INSERT INTO contacts (Id, FirstName, LastName, Email, Title, Phone)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (c["Id"], c["FirstName"], c["LastName"], c["Email"], c["Title"], c["Phone"])
                    for c in contacts_to_insert
                ],
            )
            print(f"✅ Base de données peuplée avec {len(contacts_to_insert)} contacts uniques")
        except Exception as e:
            print(f"❌ Erreur lors de l'insertion des contacts : {e}")
    else:
        print("⚠️  Aucun contact valide trouvé dans les fichiers .eml")


@app.get("/health")
def health() -> dict[str, Any]:
    """Health check endpoint."""
    db = get_db()
    count = db.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]
    return {
        "status": "ok",
        "database": "connected",
        "contacts_count": count,
    }


@app.get("/services/data/v58.0/query")
def query_contacts(q: str) -> dict[str, Any]:
    """
    Simule une requête SOQL Salesforce.
    
    Exemple: ?q=SELECT Id, FirstName, LastName, Email, Title, Phone FROM Contact WHERE Email = 'test@example.com'
    
    Supporte:
    - Recherche par email (WHERE Email = 'xxx' ou WHERE Email LIKE '%xxx%')
    - Recherche par nom (WHERE LastName = 'xxx')
    - Requête sans WHERE (retourne tous les contacts)
    """
    db = get_db()
    
    try:
        # Parser la requête SOQL de manière simplifiée
        q_lower = q.lower()
        
        # Construire la requête SQL DuckDB
        if "where" in q_lower:
            # Extraire la condition WHERE
            where_part = q.split("WHERE", 1)[1].strip() if "WHERE" in q else q.split("where", 1)[1].strip()
            
            # Remplacer les noms de champs Salesforce par les noms SQL
            where_part = where_part.replace("'", "'")  # Normaliser les quotes
            
            sql_query = f"""
                SELECT Id, FirstName, LastName, Email, Title, Phone
                FROM contacts
                WHERE {where_part}
            """
        else:
            # Pas de WHERE, retourner tous les contacts
            sql_query = """
                SELECT Id, FirstName, LastName, Email, Title, Phone
                FROM contacts
            """
        
        # Exécuter la requête
        results = db.execute(sql_query).fetchall()
        
        # Formater les résultats au format Salesforce
        records = []
        for row in results:
            records.append({
                "attributes": {
                    "type": "Contact",
                    "url": f"/services/data/v58.0/sobjects/Contact/{row[0]}",
                },
                "Id": row[0],
                "FirstName": row[1],
                "LastName": row[2],
                "Email": row[3],
                "Title": row[4],
                "Phone": row[5],
            })
        
        return {
            "totalSize": len(records),
            "done": True,
            "records": records,
        }
        
    except Exception as e:
        print(f"❌ Erreur lors de la requête : {e}")
        # En cas d'erreur, retourner tous les contacts
        results = db.execute("""
            SELECT Id, FirstName, LastName, Email, Title, Phone
            FROM contacts
        """).fetchall()
        
        records = []
        for row in results:
            records.append({
                "attributes": {
                    "type": "Contact",
                    "url": f"/services/data/v58.0/sobjects/Contact/{row[0]}",
                },
                "Id": row[0],
                "FirstName": row[1],
                "LastName": row[2],
                "Email": row[3],
                "Title": row[4],
                "Phone": row[5],
            })
        
        return {
            "totalSize": len(records),
            "done": True,
            "records": records,
        }


@app.patch("/services/data/v58.0/sobjects/Contact/{contact_id}")
async def update_contact(contact_id: str, request: Request) -> Response:
    """
    Simule la mise à jour d'un contact Salesforce.
    
    Salesforce retourne un 204 No Content en cas de succès.
    """
    db = get_db()
    
    # Vérifier que le contact existe
    result = db.execute("SELECT Id FROM contacts WHERE Id = ?", [contact_id]).fetchone()
    if not result:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    # Récupérer les données de mise à jour
    update_data = await request.json()
    
    # Construire la requête UPDATE dynamiquement
    if not update_data:
        return Response(status_code=204)
    
    # Filtrer les champs autorisés
    allowed_fields = {"FirstName", "LastName", "Email", "Title", "Phone"}
    fields_to_update = {k: v for k, v in update_data.items() if k in allowed_fields}
    
    if not fields_to_update:
        return Response(status_code=204)
    
    # Construire la requête SQL
    set_clause = ", ".join([f"{field} = ?" for field in fields_to_update.keys()])
    values = list(fields_to_update.values()) + [contact_id]
    
    try:
        db.execute(
            f"""
            UPDATE contacts
            SET {set_clause}, updated_at = CURRENT_TIMESTAMP
            WHERE Id = ?
            """,
            values,
        )
        print(f"✅ Contact {contact_id} mis à jour : {fields_to_update}")
        return Response(status_code=204)
    except Exception as e:
        print(f"❌ Erreur lors de la mise à jour : {e}")
        raise HTTPException(status_code=500, detail=f"Update failed: {str(e)}")


@app.get("/services/data/v58.0/sobjects/Contact/{contact_id}")
def get_contact(contact_id: str) -> dict[str, Any]:
    """Récupère un contact par son ID (endpoint bonus pour faciliter les tests)."""
    db = get_db()
    
    result = db.execute(
        """
        SELECT Id, FirstName, LastName, Email, Title, Phone
        FROM contacts
        WHERE Id = ?
        """,
        [contact_id],
    ).fetchone()
    
    if not result:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    return {
        "attributes": {
            "type": "Contact",
            "url": f"/services/data/v58.0/sobjects/Contact/{result[0]}",
        },
        "Id": result[0],
        "FirstName": result[1],
        "LastName": result[2],
        "Email": result[3],
        "Title": result[4],
        "Phone": result[5],
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)

# Made with Bob
