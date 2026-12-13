
import os
import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def main():
    required = [
        "YOUTUBE_CLIENT_ID",
        "YOUTUBE_CLIENT_SECRET",
        "YOUTUBE_REFRESH_TOKEN"
    ]

    for key in required:
        if not os.getenv(key):
            raise RuntimeError(f"Missing GitHub Secret: {key}")

    credentials = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        scopes=SCOPES
    )

    youtube = build("youtube", "v3", credentials=credentials)

    video_path = Path("output/naat_video.mp4")
    metadata_path = Path("output/metadata.json")
    thumbnail_path = Path("output/thumbnail.jpg")

    if not video_path.exists():
        raise FileNotFoundError("output/naat_video.mp4 not found")

    if not metadata_path.exists():
        raise FileNotFoundError("output/metadata.json not found")

    with metadata_path.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    body = {
        "snippet": {
            "title": metadata["title"],
            "description": metadata["description"],
            "tags": metadata.get("tags", []),
            "categoryId": "10"
        },
        "status": {
            "privacyStatus": "private",
            "selfDeclaredMadeForKids": False
        }
    }

    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        resumable=True
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media
    )

    response = request.execute()
    video_id = response["id"]

    if thumbnail_path.exists():
        youtube.thumbnails().set(
            videoId=video_id,
            media_body=MediaFileUpload(
                str(thumbnail_path),
                mimetype="image/jpeg"
            )
        ).execute()

    print(f"PRIVATE_UPLOAD_SUCCESS: https://www.youtube.com/watch?v={video_id}")

if __name__ == "__main__":
    main()
