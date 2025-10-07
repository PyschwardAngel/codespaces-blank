from googleapiclient.discovery import build
import pandas as pd
from datetime import datetime

# =========================
# CONFIGURATION
# =========================
API_KEY = "AIzaSyD9w4fVCkQKJq_fkHGThzF3YjxhSVVnxn8"  # <-- paste your YouTube API key here
REGION_CODE = "US"             # change to other countries if you like ("IN", "GB", "JP", etc.)
MAX_RESULTS = 50               # YouTube allows up to 50 videos per request
OUTPUT_FILE = "trending_videos.csv"
# =========================

# Initialize the API client
youtube = build("youtube", "v3", developerKey=API_KEY)

# Fetch trending videos
request = youtube.videos().list(
    part="snippet,statistics,contentDetails",
    chart="mostPopular",
    regionCode=REGION_CODE,
    maxResults=MAX_RESULTS
)
response = request.execute()

# Parse the response into a table
data = []
for item in response["items"]:
    snippet = item["snippet"]
    stats = item.get("statistics", {})
    content = item.get("contentDetails", {})
    data.append({
        "video_id": item["id"],
        "title": snippet.get("title"),
        "channel_title": snippet.get("channelTitle"),
        "publish_time": snippet.get("publishedAt"),
        "category_id": snippet.get("categoryId"),
        "view_count": stats.get("viewCount"),
        "like_count": stats.get("likeCount"),
        "comment_count": stats.get("commentCount"),
        "duration": content.get("duration"),
        "trending_date": datetime.utcnow().isoformat(),
        "region": REGION_CODE
    })

df = pd.DataFrame(data)

# Save the results (append if file already exists)
try:
    old_df = pd.read_csv(OUTPUT_FILE)
    df = pd.concat([old_df, df]).drop_duplicates(subset=["video_id", "trending_date"])
except FileNotFoundError:
    pass

df.to_csv(OUTPUT_FILE, index=False)
print(f"✅ Saved {len(df)} trending videos to {OUTPUT_FILE}")

