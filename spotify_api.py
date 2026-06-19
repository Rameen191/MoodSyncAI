# spotify_api.py — Music Recommendation Module
# iTunes API use karta hai songs fetch karne ke liye
# Spotify ki jagah iTunes isliye:
#   - iTunes bilkul free hai
#   - Koi API key nahi chahiye

import urllib.request  # HTTP requests ke liye
import urllib.parse    # URL encode karne ke liye
import json            # API response parse karne ke liye
import random          # Random songs aur queries ke liye

# ── Emotion to Music Query Mapping ──
# Har emotion ke liye 8 search queries hain
# Hindi + English mix — variety ke liye
ITUNES_QUERIES = {
    "Happy": [
        "Arijit Singh happy bollywood",
        "Bruno Mars upbeat pop",
        "Badshah party hindi",
        "Pharrell Williams Happy",
        "Neha Kakkar happy songs",
        "Katy Perry pop happy",
        "Pritam bollywood happy",
        "Justin Timberlake pop fun",
    ],
    "Sad": [
        "Arijit Singh sad hindi",
        "Adele sad emotional",
        "KK sad bollywood",
        "Lewis Capaldi emotional",
        "Atif Aslam sad songs",
        "Sam Smith sad pop",
        "Jubin Nautiyal sad hindi",
        "Billie Eilish sad",
    ],
    "Angry": [
        "Badshah rap hindi",
        "Eminem intense rap",
        "Honey Singh rap",
        "Linkin Park rock angry",
        "Divine rap hindi",
        "Twenty One Pilots intense",
        "Raftaar rap hindi",
        "NF rap intense",
    ],
    "Fear": [
        "AR Rahman peaceful hindi",
        "Coldplay calm ambient",
        "Shankar Ehsaan Loy peaceful",
        "Ludovico Einaudi calm piano",
        "Sonu Nigam soft hindi",
        "Explosions in the Sky ambient",
        "Lata Mangeshkar soft classic",
        "Hans Zimmer peaceful instrumental",
    ],
    "Disgust": [
        "lofi hindi chill",
        "lofi beats relaxing",
        "Prateek Kuhad indie hindi",
        "Cigarettes After Sex chill",
        "The Local Train hindi indie",
        "Bon Iver indie chill",
        "When Chai Met Toast indie",
        "Novo Amor chill indie",
    ],
    "Surprise": [
        "Pritam upbeat bollywood",
        "The Weeknd pop energetic",
        "Vishal Shekhar dance hindi",
        "Dua Lipa pop dance",
        "Shankar Mahadevan energetic",
        "Charlie Puth pop upbeat",
        "Guru Randhawa dance hindi",
        "Ed Sheeran upbeat pop",
    ],
    "Neutral": [
        "Shreya Ghoshal soft hindi",
        "Ed Sheeran acoustic mellow",
        "Mohit Chauhan mellow hindi",
        "John Mayer acoustic",
        "Shubh punjabi mellow",
        "Passenger acoustic indie",
        "Jubin Nautiyal soft hindi",
        "James Bay acoustic mellow",
    ],
}

# ── Main Song Fetching Function ──
def get_songs(emotion, limit=6):
    try:
        # Is emotion ki queries list lo
        queries = ITUNES_QUERIES.get(emotion, ["pop music"])

        # 8 mein se 3 random queries choose karo — variety ke liye
        # Har baar alag songs aayenge
        selected = random.sample(queries, min(3, len(queries)))

        all_songs = []  # Saare songs yahan store honge

        # Har query ke liye iTunes API call karo
        for query in selected:
            # Query ko URL-safe format mein convert karo
            # Example: "Arijit Singh" → "Arijit%20Singh"
            encoded = urllib.parse.quote(query)

            # iTunes Search API URL
            # limit=5 matlab har query se 5 songs
            url = f"https://itunes.apple.com/search?term={encoded}&media=music&limit=5&entity=song"

            # API call karo — 5 second timeout
            req  = urllib.request.urlopen(url, timeout=5)

            # JSON response parse karo
            data = json.loads(req.read().decode())

            # Har song ko dictionary mein save karo
            for t in data.get("results", []):
                all_songs.append({
                    "name":    t.get("trackName",      "Unknown"),  # Song ka naam
                    "artist":  t.get("artistName",     "Unknown"),  # Artist ka naam
                    "album":   t.get("collectionName", ""),         # Album ka naam
                    "url":     t.get("trackViewUrl",   ""),         # Apple Music link
                    "preview": t.get("previewUrl"),                  # 30 sec preview
                    "image":   t.get("artworkUrl100"),               # Album cover image
                })

        # ── Duplicate Songs Remove Karo ──
        seen   = set()   # Already dekhe gaye songs track karo
        unique = []      # Unique songs ki list

        for s in all_songs:
            # Song name + artist = unique key
            key = s["name"] + s["artist"]
            if key not in seen:
                seen.add(key)
                unique.append(s)

        # Shuffle karo — har baar naya order
        random.shuffle(unique)

        # Sirf 'limit' songs return karo (default 6)
        return unique[:limit]

    except Exception as e:
        print(f"iTunes error: {e}")
        return []  # Error ho toh empty list return karo