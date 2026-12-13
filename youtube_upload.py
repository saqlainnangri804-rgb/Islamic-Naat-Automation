
import os
import json
import pickle
import google.auth
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def youtube_service():
    credentials = None

    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            credentials = pickle.load(token)

    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    if not credentials or not credentials.valid:
        raise RuntimeError(
            "YouTube OAuth token missing. Setup GitHub OAuth secrets first."
        )

    return build("youtube", "v3", credentials=credentials)

def upload_video():
    video_path = "output/naat_video.mp4"
    if not os.path.exists(video_path):
        raise FileNotFoundError(video_path)

    with open("output/metadata.json", encoding="utf-8") as f:
        metadata = json.load(f)

    youtube = youtube_service()

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": metadata["title"],
                "description": metadata["description"],
                "tags": metadata["tags"],
                "categoryId": "22"
            },
            "status": {
                "privacyStatus": "private",
                "selfDeclaredMadeForKids": False
            }
        },
        media_body=MediaFileUpload(
            video_path,
            chunksize=-1,
            resumable=True
        )
    )

    response = request.execute()
    video_id = response["id"]

    if os.path.exists("output/thumbnail.jpg"):
        youtube.thumbnails().set(
            videoId=video_id,
            media_body=MediaFileUpload("output/thumbnail.jpg")
        ).execute()

    print("Private video uploaded:", video_id)

if __name__ == "__main__":
    upload_video()
