#!/usr/bin/env python3
"""
Mock AI Processing Server for IBM Bob Challenge
Simulates AI processing for contact data quality checks, OOO extraction, and email generation
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from datetime import datetime, timedelta
from typing import List, Dict, Any
import logging
import random

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Mock AI Processing API for IBM Bob",
    description="Mock server simulating AI processing for contact quality checks and email generation",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock OOO messages templates
OOO_TEMPLATES = [
    {
        "type": "vacation",
        "message": "Je suis actuellement en congés jusqu'au {return_date}. Pour toute urgence, contactez {alternate_contact}.",
        "return_date_days": 14,
        "has_alternate": True
    },
    {
        "type": "business_trip",
        "message": "Je suis en déplacement professionnel jusqu'au {return_date}. Mes réponses seront limitées.",
        "return_date_days": 7,
        "has_alternate": False
    },
    {
        "type": "parental_leave",
        "message": "Je suis en congé parental jusqu'au {return_date}. Veuillez contacter {alternate_contact} pour toute demande urgente.",
        "return_date_days": 90,
        "has_alternate": True
    },
    {
        "type": "sick_leave",
        "message": "Je suis actuellement absent pour raisons médicales. Retour prévu le {return_date}.",
        "return_date_days": 5,
        "has_alternate": False
    },
    {
        "type": "left_company",
        "message": "Je ne fais plus partie de l'entreprise depuis le {return_date}. Veuillez contacter {alternate_contact}.",
        "return_date_days": -30,
        "has_alternate": True
    }
]

QUALITY_ISSUES = [
    "Email invalide ou bouncing",
    "Numéro de téléphone manquant",
    "Titre professionnel obsolète",
    "Contact a quitté l'entreprise",
    "Informations incomplètes",
    "Doublon détecté",
    "Entreprise incorrecte"
]

@app.get("/")
def root():
    """Root endpoint with API information"""
    return {
        "service": "Mock AI Processing API",
        "version": "1.0.0",
        "description": "IBM Bob Challenge - AI Processing for Contact Quality",
        "endpoints": {
            "check_quality": "/api/check_quality",
            "extract_ooo": "/api/extract_ooo",
            "generate_email": "/api/generate_email"
        },
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "mock-ai-processing-api",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@app.post("/api/check_quality")
async def check_quality(request: Request):
    """
    Simulates AI-powered contact data quality check
    
    Expected Payload:
    {
        "contact_id": "003ABC123",
        "email": "john.doe@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "title": "CTO",
        "phone": "+1-555-123-4567",
        "company": "Example Corp"
    }
    """
    try:
        payload = await request.json()
        logger.info(f"POST /api/check_quality - contact_id: {payload.get('contact_id')}")
        
        contact_id = payload.get("contact_id")
        email = payload.get("email", "")
        
        # Simulate processing delay
        import time
        time.sleep(0.5)
        
        # Random quality score
        quality_score = random.randint(60, 100)
        
        # Determine issues based on score
        issues = []
        if quality_score < 80:
            issues = random.sample(QUALITY_ISSUES, random.randint(1, 3))
        
        recommendations = []
        if "Email invalide ou bouncing" in issues:
            recommendations.append("Vérifier l'adresse email via Outlook")
        if "Numéro de téléphone manquant" in issues:
            recommendations.append("Rechercher le numéro sur LinkedIn")
        if "Contact a quitté l'entreprise" in issues:
            recommendations.append("Retirer du cadence et archiver")
        
        return {
            "contact_id": contact_id,
            "quality_score": quality_score,
            "status": "excellent" if quality_score >= 90 else "good" if quality_score >= 75 else "needs_attention",
            "issues": issues,
            "recommendations": recommendations,
            "checked_at": datetime.utcnow().isoformat() + "Z",
            "processing_time_ms": 500
        }
        
    except Exception as e:
        logger.error(f"Error checking quality: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/api/extract_ooo")
async def extract_ooo(request: Request):
    """
    Simulates AI extraction of OOO information from email responses
    
    Expected Payload:
    {
        "contact_id": "003ABC123",
        "email": "john.doe@example.com",
        "email_content": "Je suis en congés..."
    }
    """
    try:
        payload = await request.json()
        logger.info(f"POST /api/extract_ooo - contact_id: {payload.get('contact_id')}")
        
        contact_id = payload.get("contact_id")
        
        # Simulate processing delay
        import time
        time.sleep(0.7)
        
        # Randomly select an OOO template
        ooo_template = random.choice(OOO_TEMPLATES)
        
        # Calculate return date
        return_date = datetime.utcnow() + timedelta(days=ooo_template["return_date_days"])
        
        # Generate alternate contact if applicable
        alternate_contact = None
        if ooo_template["has_alternate"]:
            alternate_contact = {
                "name": random.choice(["Marie Dupont", "Pierre Martin", "Sophie Bernard", "Luc Dubois"]),
                "email": f"{random.choice(['m.dupont', 'p.martin', 's.bernard', 'l.dubois'])}@example.com",
                "phone": f"+33-{random.randint(1,9)}-{random.randint(10,99)}-{random.randint(10,99)}-{random.randint(10,99)}-{random.randint(10,99)}"
            }
        
        message = ooo_template["message"].format(
            return_date=return_date.strftime("%d/%m/%Y"),
            alternate_contact=alternate_contact["name"] if alternate_contact else "N/A"
        )
        
        return {
            "contact_id": contact_id,
            "ooo_detected": True,
            "ooo_type": ooo_template["type"],
            "message": message,
            "return_date": return_date.isoformat() + "Z" if ooo_template["return_date_days"] > 0 else None,
            "alternate_contact": alternate_contact,
            "confidence": random.uniform(0.85, 0.99),
            "extracted_at": datetime.utcnow().isoformat() + "Z",
            "processing_time_ms": 700
        }
        
    except Exception as e:
        logger.error(f"Error extracting OOO: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/api/generate_email")
async def generate_email(request: Request):
    """
    Simulates AI-powered personalized email generation
    
    Expected Payload:
    {
        "contact_id": "003ABC123",
        "first_name": "John",
        "last_name": "Doe",
        "title": "CTO",
        "company": "Example Corp",
        "cadence_name": "IBM watsonx.data - Lakehouse Architecture",
        "context": "Follow-up after OOO"
    }
    """
    try:
        payload = await request.json()
        logger.info(f"POST /api/generate_email - contact_id: {payload.get('contact_id')}")
        
        contact_id = payload.get("contact_id")
        first_name = payload.get("first_name", "")
        last_name = payload.get("last_name", "")
        title = payload.get("title", "")
        company = payload.get("company", "")
        cadence_name = payload.get("cadence_name", "")
        context = payload.get("context", "")
        
        # Simulate processing delay
        import time
        time.sleep(1.0)
        
        # Generate personalized email
        subject = f"Re: {cadence_name} - Suivi personnalisé pour {company}"
        
        body = f"""Bonjour {first_name},

J'espère que vous allez bien et que votre retour s'est bien passé.

Je me permets de revenir vers vous concernant notre solution {cadence_name.split('-')[0].strip()}.

En tant que {title} chez {company}, vous êtes certainement confronté aux défis de modernisation de votre infrastructure data. Notre solution pourrait vous aider à :

• Réduire les coûts d'infrastructure de 40%
• Accélérer le time-to-insight de vos équipes data
• Simplifier la gouvernance et la sécurité des données

Seriez-vous disponible pour un échange de 30 minutes la semaine prochaine ?

Bien cordialement,
Vincent Gautier
IBM Data & AI Specialist
vincent.gautier@ibm.com
+33 6 12 34 56 78"""
        
        return {
            "contact_id": contact_id,
            "subject": subject,
            "body": body,
            "tone": "professional",
            "personalization_score": random.uniform(0.80, 0.95),
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "processing_time_ms": 1000,
            "suggestions": [
                "Mentionner un cas client similaire",
                "Proposer une démo technique",
                "Inclure un lien vers un webinar récent"
            ]
        }
        
    except Exception as e:
        logger.error(f"Error generating email: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/api/batch_process")
async def batch_process(request: Request):
    """
    Simulates batch processing of multiple contacts
    
    Expected Payload:
    {
        "contacts": [
            {"contact_id": "003ABC123", "email": "john@example.com"},
            {"contact_id": "003ABC124", "email": "jane@example.com"}
        ],
        "operation": "check_quality" | "extract_ooo" | "generate_email"
    }
    """
    try:
        payload = await request.json()
        contacts = payload.get("contacts", [])
        operation = payload.get("operation", "check_quality")
        
        logger.info(f"POST /api/batch_process - {len(contacts)} contacts, operation: {operation}")
        
        # Simulate processing
        import time
        time.sleep(len(contacts) * 0.2)
        
        results = []
        for contact in contacts:
            results.append({
                "contact_id": contact.get("contact_id"),
                "status": "processed",
                "operation": operation
            })
        
        return {
            "batch_id": f"batch_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            "total_contacts": len(contacts),
            "processed": len(results),
            "failed": 0,
            "results": results,
            "processing_time_ms": len(contacts) * 200,
            "completed_at": datetime.utcnow().isoformat() + "Z"
        }
        
    except Exception as e:
        logger.error(f"Error in batch processing: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    logger.info("Starting Mock AI Processing API Server...")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8003,
        log_level="info"
    )

# Made with Bob