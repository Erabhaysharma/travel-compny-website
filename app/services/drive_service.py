"""
Given a Google Drive FOLDER link (what the admin pastes into the
`gallery_drive_link` field), this pulls every image inside that folder
and returns direct, embeddable URLs — no manual file selection needed.

Setup required (see .env.example):
  1. Google Cloud project with the Drive API enabled.
  2. A service account + downloaded JSON key.
  3. Each Drive gallery folder shared with the service account's email
     (Viewer access) — otherwise the API can't see it.
"""

import re
from typing import Optional
from google.oauth2 import service_account
from googleapiclient.discovery import build
from app.config import GOOGLE_SERVICE_ACCOUNT_FILE

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

_drive_service = None


def _get_drive_service():
    global _drive_service
    if _drive_service is None:
        creds = service_account.Credentials.from_service_account_file(
            GOOGLE_SERVICE_ACCOUNT_FILE, scopes=SCOPES
        )
        _drive_service = build("drive", "v3", credentials=creds)
    return _drive_service


def extract_folder_id(drive_link: str) -> Optional[str]:
    """
    Pulls the folder ID out of typical Drive folder link formats, e.g.
    https://drive.google.com/drive/folders/1AbCdEfGhIjKlMnOp?usp=sharing
    """
    if not drive_link:
        return None
    match = re.search(r"/folders/([a-zA-Z0-9_-]+)", drive_link)
    if match:
        return match.group(1)
    # Fallback: maybe they pasted the raw ID itself
    if re.fullmatch(r"[a-zA-Z0-9_-]{10,}", drive_link.strip()):
        return drive_link.strip()
    return None


def fetch_images_from_folder(drive_link: str) -> list[dict]:
    """
    Returns a list of: {"id", "name", "url", "thumbnail_url"}
    for every image file found directly inside the given Drive folder.
    """
    folder_id = extract_folder_id(drive_link)
    if not folder_id:
        raise ValueError("Could not parse a Drive folder ID from that link.")

    service = _get_drive_service()
    images = []
    page_token = None

    while True:
        response = (
            service.files()
            .list(
                q=f"'{folder_id}' in parents and mimeType contains 'image/' and trashed = false",
                fields="nextPageToken, files(id, name, thumbnailLink)",
                pageToken=page_token,
                pageSize=100,
            )
            .execute()
        )

        for f in response.get("files", []):
            file_id = f["id"]
            images.append(
                {
                    "id": file_id,
                    "name": f.get("name"),
                    # drive.google.com/thumbnail is the most reliable public
                    # hotlink format for a publicly-shared file -- more
                    # consistent than uc?export=view or the lh3 domain.
                    "url": f"https://drive.google.com/thumbnail?id={file_id}&sz=w1000",
                    "thumbnail_url": f.get("thumbnailLink"),
                }
            )

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return images