import os
import io

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from smart_hub.config.settings import GDRIVE_CREDENTIALS_FILE, GDRIVE_FOLDER_ID, RAW_DOCS_DIR

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
TOKEN_FILE = "token.json"


def _get_drive_service():
    """Authenticate and return a Google Drive service instance."""
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                GDRIVE_CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

    return build("drive", "v3", credentials=creds)


def list_drive_files() -> list[dict]:
    """List all files in the configured Google Drive folder."""
    service = _get_drive_service()
    query = f"'{GDRIVE_FOLDER_ID}' in parents and trashed = false"
    results = (
        service.files()
        .list(q=query, fields="files(id, name, mimeType)")
        .execute()
    )
    return results.get("files", [])


def download_drive_files() -> list[str]:
    """Download all files from Drive folder to data/raw/. Returns list of local paths."""
    service = _get_drive_service()
    files = list_drive_files()
    os.makedirs(RAW_DOCS_DIR, exist_ok=True)

    downloaded = []
    for f in files:
        local_path = os.path.join(RAW_DOCS_DIR, f["name"])

        # Google Docs need to be exported as PDF
        if f["mimeType"] == "application/vnd.google-apps.document":
            request = service.files().export_media(
                fileId=f["id"], mimeType="application/pdf"
            )
            local_path += ".pdf"
        elif f["mimeType"] == "application/vnd.google-apps.spreadsheet":
            request = service.files().export_media(
                fileId=f["id"], mimeType="text/csv"
            )
            local_path += ".csv"
        else:
            request = service.files().get_media(fileId=f["id"])

        with open(local_path, "wb") as fh:
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while not done:
                _, done = downloader.next_chunk()

        downloaded.append(local_path)
        print(f"[Drive] Downloaded: {f['name']}")

    return downloaded
