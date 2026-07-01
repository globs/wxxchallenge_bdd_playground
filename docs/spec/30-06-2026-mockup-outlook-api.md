# System Specification: Microsoft Graph API Mock Server for IBM Bob Integration

## 1. Executive Summary

As part of the internal IBM Bob challenge, this specification details the creation of a lightweight, local mock server designed to emulate the **Microsoft Graph API**. 

The objective is to accelerate the development and demonstration of an agentic workflow where IBM Bob analyzes Salesloft campaign feedback emails (e.g., Out-Of-Office auto-replies, bounces, alternative contact suggestions) to automatically enrich and clean the Salesforce contact master database. By mocking the Microsoft Graph `/v1.0/me/messages` endpoint, the team can completely bypass Azure AD authentication, App Registration, and live mailbox provisioning for the demo, while ensuring the downstream AI extraction logic remains production-ready and Microsoft-compliant.

## 2. Architecture & Tech Stack

* **Framework:** FastAPI (Python) - chosen for its speed, simplicity, and native JSON handling.
* **Server:** Uvicorn (ASGI web server).
* **Data Ingestion:** Python's native `email` library to parse static `.eml` mock files.
* **Simulated Target:** `GET https://graph.microsoft.com/v1.0/me/messages`
* **Local Endpoint:** `GET http://127.0.0.1:8000/v1.0/me/messages`

## 3. Directory Structure

The mock server requires a specific directory structure to operate. `.eml` files representing various Salesloft campaign responses must be placed in a dedicated folder.

```text
project_root/
│
├── mock_graph_api.py       # Main FastAPI application
├── requirements.txt        # Python dependencies
└── eml_mocks/              # Directory containing test emails
    ├── ooo_example_1.eml
    ├── bounce_example.eml
    └── new_contact_referral.eml