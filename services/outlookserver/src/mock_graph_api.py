from __future__ import annotations

from datetime import datetime, timezone
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses, parsedate_to_datetime
from pathlib import Path
from typing import Any
from uuid import NAMESPACE_URL, uuid5

from fastapi import FastAPI, Query

BASE_DIR = Path(__file__).resolve().parent.parent
MAILBOX_DIR = BASE_DIR / "data" / "vincent.gautier@ibm.com" / "ooo_emails"

app = FastAPI(
    title="Microsoft Graph API Mock Server",
    version="1.0.0",
    description="Mock local du endpoint Microsoft Graph /v1.0/me/messages.",
)


def _parse_eml(path: Path):
    with path.open("rb") as handle:
        return BytesParser(policy=policy.default).parse(handle)


def _to_graph_datetime(raw_value: str | None) -> str:
    if not raw_value:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    try:
        parsed = parsedate_to_datetime(raw_value)
    except (TypeError, ValueError, IndexError):
        parsed = datetime.now(timezone.utc)

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _normalize_recipients(header_value: str | None) -> list[dict[str, Any]]:
    recipients: list[dict[str, Any]] = []
    for name, address in getaddresses([header_value or ""]):
        if not address:
            continue
        recipients.append(
            {
                "emailAddress": {
                    "name": name or address,
                    "address": address,
                }
            }
        )
    return recipients


def _extract_body(message) -> tuple[str, str]:
    text_body: str | None = None
    html_body: str | None = None

    if message.is_multipart():
        for part in message.walk():
            if part.is_multipart():
                continue
            if part.get_content_disposition() == "attachment":
                continue

            content_type = part.get_content_type()
            try:
                content = part.get_content()
            except Exception:
                content = ""

            if content_type == "text/plain" and text_body is None:
                text_body = str(content)
            elif content_type == "text/html" and html_body is None:
                html_body = str(content)
    else:
        try:
            content = message.get_content()
        except Exception:
            content = ""
        if message.get_content_type() == "text/html":
            html_body = str(content)
        else:
            text_body = str(content)

    if html_body:
        return html_body, "html"
    return text_body or "", "text"


def _has_attachments(message) -> bool:
    return any(part.get_content_disposition() == "attachment" for part in message.walk())


def _message_kind(subject: str, headers: dict[str, str]) -> str:
    lowered = subject.lower()
    auto_submitted = headers.get("auto-submitted", "").lower()

    if "undeliverable" in lowered or "delivery status notification" in lowered:
        return "bounce"
    if "automatic reply" in lowered or "réponse automatique" in lowered or "out of office" in lowered:
        return "automatic_reply"
    if auto_submitted:
        return "auto_generated"
    return "message"


def _build_graph_message(path: Path) -> dict[str, Any]:
    message = _parse_eml(path)
    body_content, body_type = _extract_body(message)

    sender = _normalize_recipients(message.get("From"))
    from_entry = sender[0] if sender else {
        "emailAddress": {
            "name": "Unknown Sender",
            "address": "unknown@mock.local",
        }
    }

    to_recipients = _normalize_recipients(message.get("To"))
    cc_recipients = _normalize_recipients(message.get("Cc"))
    bcc_recipients = _normalize_recipients(message.get("Bcc"))
    reply_to = _normalize_recipients(message.get("Reply-To"))

    internet_message_id = message.get("Message-ID") or f"<{path.name}@mock.local>"
    subject = message.get("Subject", "")
    received_at = _to_graph_datetime(message.get("Date"))
    conversation_seed = message.get("Thread-Index") or message.get("References") or subject or path.name
    message_id = str(uuid5(NAMESPACE_URL, f"{path.name}:{internet_message_id}"))
    conversation_id = str(uuid5(NAMESPACE_URL, conversation_seed))

    headers = {key.lower(): str(value) for key, value in message.items()}

    return {
        "id": message_id,
        "subject": subject,
        "receivedDateTime": received_at,
        "sentDateTime": received_at,
        "hasAttachments": _has_attachments(message),
        "internetMessageId": internet_message_id,
        "bodyPreview": " ".join(body_content.strip().split())[:255],
        "importance": "normal",
        "parentFolderId": "inbox",
        "conversationId": conversation_id,
        "conversationIndex": message.get("Thread-Index", ""),
        "isDeliveryReceiptRequested": False,
        "isReadReceiptRequested": False,
        "isRead": False,
        "webLink": f"http://127.0.0.1:8000/v1.0/me/messages/{message_id}",
        "inferenceClassification": "focused",
        "sender": from_entry,
        "from": from_entry,
        "toRecipients": to_recipients,
        "ccRecipients": cc_recipients,
        "bccRecipients": bcc_recipients,
        "replyTo": reply_to,
        "body": {
            "contentType": body_type,
            "content": body_content,
        },
        "uniqueBody": {
            "contentType": body_type,
            "content": body_content,
        },
        "categories": [_message_kind(subject, headers)],
        "fileName": path.name,
    }


def _load_messages() -> list[dict[str, Any]]:
    if not MAILBOX_DIR.exists():
        return []

    messages = [_build_graph_message(path) for path in sorted(MAILBOX_DIR.glob("*.eml"))]
    messages.sort(key=lambda item: item["receivedDateTime"], reverse=True)
    return messages


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/v1.0/me/messages")
def get_messages(
    top: int = Query(default=50, alias="$top", ge=1, le=1000),
    skip: int = Query(default=0, alias="$skip", ge=0),
) -> dict[str, Any]:
    messages = _load_messages()
    page = messages[skip : skip + top]

    response: dict[str, Any] = {
        "@odata.context": "https://graph.microsoft.com/v1.0/$metadata#me/messages",
        "value": page,
    }

    if skip + top < len(messages):
        response["@odata.nextLink"] = (
            f"http://127.0.0.1:8000/v1.0/me/messages?$top={top}&$skip={skip + top}"
        )

    return response

# Made with Bob


if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Démarrage du Mock Microsoft Graph API...")
    print("✅ API prête sur http://127.0.0.1:8000")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info"
    )
