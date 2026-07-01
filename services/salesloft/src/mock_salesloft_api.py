#!/usr/bin/env python3
"""
Mock Salesloft API Server for IBM Bob Challenge
Simulates Salesloft v2 API endpoints for cadences and cadence imports
Focuses on IBM Data & AI Products themes
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from datetime import datetime
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Mock Salesloft API for IBM Bob",
    description="Mock server simulating Salesloft v2 API with IBM Data & AI product cadences",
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

# Mock data: IBM Data & AI Product Cadences
CADENCES_DATA = [
    {
        "id": 1001,
        "name": "IBM Confluent Kafka - Enterprise Streaming Platform",
        "state": "active",
        "tags": ["data-streaming", "kafka", "confluent", "real-time"],
        "created_at": "2026-01-15T10:00:00Z",
        "updated_at": "2026-06-20T14:30:00Z",
        "team_cadence": True,
        "cadence_framework_id": None,
        "cadence_priority": "high",
        "external_identifier": "IBM-CONFLUENT-2026-Q2",
        "remove_bounces_enabled": True,
        "remove_replies_enabled": False,
        "opt_out_link_included": True,
        "people_count": 145,
        "target_daily_people": 20
    },
    {
        "id": 1002,
        "name": "IBM DataStax AstraDB - Cloud-Native Database",
        "state": "active",
        "tags": ["database", "datastax", "astradb", "cassandra", "cloud-native"],
        "created_at": "2026-02-01T09:00:00Z",
        "updated_at": "2026-06-25T16:45:00Z",
        "team_cadence": True,
        "cadence_framework_id": None,
        "cadence_priority": "high",
        "external_identifier": "IBM-DATASTAX-2026-Q2",
        "remove_bounces_enabled": True,
        "remove_replies_enabled": False,
        "opt_out_link_included": True,
        "people_count": 98,
        "target_daily_people": 15
    },
    {
        "id": 1003,
        "name": "IBM watsonx.data - Lakehouse Architecture",
        "state": "active",
        "tags": ["watsonx", "lakehouse", "data-platform", "ai-ready"],
        "created_at": "2026-03-10T11:30:00Z",
        "updated_at": "2026-06-28T10:15:00Z",
        "team_cadence": True,
        "cadence_framework_id": None,
        "cadence_priority": "critical",
        "external_identifier": "IBM-WATSONX-DATA-2026-Q2",
        "remove_bounces_enabled": True,
        "remove_replies_enabled": True,
        "opt_out_link_included": True,
        "people_count": 234,
        "target_daily_people": 30
    },
    {
        "id": 1004,
        "name": "IBM Db2 - Enterprise Database Modernization",
        "state": "active",
        "tags": ["db2", "database", "modernization", "hybrid-cloud"],
        "created_at": "2026-01-20T08:00:00Z",
        "updated_at": "2026-06-22T13:20:00Z",
        "team_cadence": False,
        "cadence_framework_id": None,
        "cadence_priority": "medium",
        "external_identifier": "IBM-DB2-2026-Q2",
        "remove_bounces_enabled": True,
        "remove_replies_enabled": False,
        "opt_out_link_included": True,
        "people_count": 167,
        "target_daily_people": 25
    },
    {
        "id": 1005,
        "name": "IBM Instana - Observability for Data Pipelines",
        "state": "active",
        "tags": ["observability", "instana", "monitoring", "apm"],
        "created_at": "2026-02-15T10:30:00Z",
        "updated_at": "2026-06-27T15:00:00Z",
        "team_cadence": True,
        "cadence_framework_id": None,
        "cadence_priority": "high",
        "external_identifier": "IBM-INSTANA-2026-Q2",
        "remove_bounces_enabled": True,
        "remove_replies_enabled": False,
        "opt_out_link_included": True,
        "people_count": 89,
        "target_daily_people": 12
    },
    {
        "id": 1006,
        "name": "IBM Cloud Pak for Data - AI & Analytics Platform",
        "state": "active",
        "tags": ["cloud-pak", "ai", "analytics", "data-science"],
        "created_at": "2026-01-05T09:15:00Z",
        "updated_at": "2026-06-29T11:30:00Z",
        "team_cadence": True,
        "cadence_framework_id": None,
        "cadence_priority": "critical",
        "external_identifier": "IBM-CP4D-2026-Q2",
        "remove_bounces_enabled": True,
        "remove_replies_enabled": True,
        "opt_out_link_included": True,
        "people_count": 312,
        "target_daily_people": 40
    },
    {
        "id": 1007,
        "name": "IBM Netezza Performance Server - Data Warehouse",
        "state": "active",
        "tags": ["netezza", "data-warehouse", "analytics", "performance"],
        "created_at": "2026-02-20T14:00:00Z",
        "updated_at": "2026-06-26T09:45:00Z",
        "team_cadence": False,
        "cadence_framework_id": None,
        "cadence_priority": "medium",
        "external_identifier": "IBM-NETEZZA-2026-Q2",
        "remove_bounces_enabled": True,
        "remove_replies_enabled": False,
        "opt_out_link_included": True,
        "people_count": 76,
        "target_daily_people": 10
    },
    {
        "id": 1008,
        "name": "IBM DataStage - ETL & Data Integration",
        "state": "active",
        "tags": ["datastage", "etl", "data-integration", "pipeline"],
        "created_at": "2026-03-01T10:00:00Z",
        "updated_at": "2026-06-24T14:20:00Z",
        "team_cadence": True,
        "cadence_framework_id": None,
        "cadence_priority": "high",
        "external_identifier": "IBM-DATASTAGE-2026-Q2",
        "remove_bounces_enabled": True,
        "remove_replies_enabled": False,
        "opt_out_link_included": True,
        "people_count": 134,
        "target_daily_people": 18
    },
    {
        "id": 1009,
        "name": "IBM Cognos Analytics - Business Intelligence",
        "state": "active",
        "tags": ["cognos", "bi", "analytics", "reporting"],
        "created_at": "2026-01-25T11:00:00Z",
        "updated_at": "2026-06-23T16:30:00Z",
        "team_cadence": False,
        "cadence_framework_id": None,
        "cadence_priority": "medium",
        "external_identifier": "IBM-COGNOS-2026-Q2",
        "remove_bounces_enabled": True,
        "remove_replies_enabled": False,
        "opt_out_link_included": True,
        "people_count": 201,
        "target_daily_people": 22
    },
    {
        "id": 1010,
        "name": "IBM Apptio - FinOps & Cloud Cost Management",
        "state": "active",
        "tags": ["apptio", "finops", "cost-management", "cloud-economics"],
        "created_at": "2026-03-15T13:30:00Z",
        "updated_at": "2026-06-30T10:00:00Z",
        "team_cadence": True,
        "cadence_framework_id": None,
        "cadence_priority": "high",
        "external_identifier": "IBM-APPTIO-2026-Q2",
        "remove_bounces_enabled": True,
        "remove_replies_enabled": False,
        "opt_out_link_included": True,
        "people_count": 156,
        "target_daily_people": 20
    }
]

# Mock import history
IMPORT_HISTORY: List[Dict[str, Any]] = []


@app.get("/")
def root():
    """Root endpoint with API information"""
    return {
        "service": "Mock Salesloft API",
        "version": "v2",
        "description": "IBM Bob Challenge - IBM Data & AI Products Cadences",
        "endpoints": {
            "cadences": "/v2/cadences.json",
            "cadence_imports": "/v2/cadence_imports.json",
            "import_history": "/v2/import_history.json"
        },
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "mock-salesloft-api",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@app.get("/v2/cadences.json")
def get_cadences(
    per_page: int = 25,
    page: int = 1,
    include_archived: bool = False
):
    """
    Retrieves a list of active cadences for IBM Data & AI products
    
    Query Parameters:
    - per_page: Number of results per page (default: 25)
    - page: Page number (default: 1)
    - include_archived: Include archived cadences (default: False)
    """
    logger.info(f"GET /v2/cadences.json - page={page}, per_page={per_page}")
    
    # Filter cadences based on state
    filtered_cadences = CADENCES_DATA if include_archived else [
        c for c in CADENCES_DATA if c["state"] == "active"
    ]
    
    # Pagination
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    paginated_cadences = filtered_cadences[start_idx:end_idx]
    
    return {
        "metadata": {
            "filtering": {
                "include_archived": include_archived
            },
            "paging": {
                "per_page": per_page,
                "current_page": page,
                "next_page": page + 1 if end_idx < len(filtered_cadences) else None,
                "prev_page": page - 1 if page > 1 else None
            },
            "count": len(paginated_cadences),
            "total_count": len(filtered_cadences)
        },
        "data": paginated_cadences
    }


@app.get("/v2/cadences/{cadence_id}.json")
def get_cadence(cadence_id: int):
    """
    Retrieves a specific cadence by ID
    
    Path Parameters:
    - cadence_id: The ID of the cadence to retrieve
    """
    logger.info(f"GET /v2/cadences/{cadence_id}.json")
    
    cadence = next((c for c in CADENCES_DATA if c["id"] == cadence_id), None)
    
    if not cadence:
        raise HTTPException(status_code=404, detail=f"Cadence {cadence_id} not found")
    
    return {
        "data": cadence
    }


@app.post("/v2/cadence_imports.json")
async def import_to_cadence(request: Request):
    """
    Simulates importing people into a cadence
    
    Expected Payload:
    {
        "cadence_id": 1001,
        "people": [
            {
                "email_address": "contact@example.com",
                "first_name": "John",
                "last_name": "Doe",
                "title": "CTO",
                "company": "Example Corp"
            }
        ]
    }
    """
    try:
        payload = await request.json()
        logger.info(f"POST /v2/cadence_imports.json - payload: {payload}")
        
        cadence_id = payload.get("cadence_id")
        people = payload.get("people", [])
        
        if not cadence_id:
            raise HTTPException(status_code=400, detail="cadence_id is required")
        
        if not people:
            raise HTTPException(status_code=400, detail="people array is required and cannot be empty")
        
        # Verify cadence exists
        cadence = next((c for c in CADENCES_DATA if c["id"] == cadence_id), None)
        if not cadence:
            raise HTTPException(status_code=404, detail=f"Cadence {cadence_id} not found")
        
        # Generate import ID
        import_id = f"imp_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{cadence_id}"
        
        # Store import in history
        import_record = {
            "import_id": import_id,
            "cadence_id": cadence_id,
            "cadence_name": cadence["name"],
            "people_imported": len(people),
            "people_details": people,
            "status": "completed",
            "created_at": datetime.utcnow().isoformat() + "Z"
        }
        IMPORT_HISTORY.append(import_record)
        
        # Update cadence people count
        cadence["people_count"] += len(people)
        
        logger.info(f"Successfully imported {len(people)} people to cadence {cadence_id}")
        
        return {
            "data": {
                "import_id": import_id,
                "cadence_id": cadence_id,
                "cadence_name": cadence["name"],
                "people_imported": len(people),
                "status": "completed",
                "created_at": import_record["created_at"]
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing cadence import: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/v2/import_history.json")
def get_import_history(cadence_id: int | None = None):
    """
    Retrieves import history
    
    Query Parameters:
    - cadence_id: Filter by specific cadence (optional)
    """
    logger.info(f"GET /v2/import_history.json - cadence_id={cadence_id}")
    
    history = IMPORT_HISTORY
    if cadence_id:
        history = [h for h in history if h["cadence_id"] == cadence_id]
    
    return {
        "metadata": {
            "count": len(history),
            "filtered_by_cadence": cadence_id
        },
        "data": history
    }


@app.delete("/v2/import_history.json")
def clear_import_history():
    """Clear all import history (for testing purposes)"""
    logger.info("DELETE /v2/import_history.json - Clearing history")
    IMPORT_HISTORY.clear()
    return {
        "message": "Import history cleared",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


if __name__ == "__main__":
    logger.info("Starting Mock Salesloft API Server...")
    logger.info("Available IBM Data & AI Product Cadences:")
    for cadence in CADENCES_DATA:
        logger.info(f"  - [{cadence['id']}] {cadence['name']}")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8002,
        log_level="info"
    )

# Made with Bob
