import yt_dlp
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
import os

# ================================
# Funkcja do czyszczenia nazw plików / folderów
# ================================
def clean_filename(name):
    # usuwa znaki niedozwolone w systemie plików
    return re.sub(r'[\\/*?:"<>|]', "_", name)

# ================================
# Funkcja pobierająca jeden film
# ================================
def download_single(url, output_path="."):
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": f"{output_path}/%(playlist_title)s/%(title)s.%(ext)s",
        "postprocessors": [
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "320"},
            {"key": "FFmpegMetadata", "add_metadata": True},
            {"key": "EmbedThumbnail"},
        ],
        "writethumbnail": True,
        "download_archive": os.path.join(output_path, "downloaded.txt"),
        "ignoreerrors": True,
        "restrictfilenames": True,
        "sleep_interval": 2,
        "max_sleep_interval": 5,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

# ===============================================
# Funkcja pobierająca playlistę/kanał w multi-thread
# ===============================================
def download_playlist_parallel(url, output_path="/home/panter/Music/yt", max_workers=3):
    # Wyciągnięcie informacji o filmach / playlistach
    ydl_extract_opts = {"extract_flat": True, "skip_download": True}
    with yt_dlp.YoutubeDL(ydl_extract_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    # Rozróżnienie: playlista/kanał vs pojedyncze wideo
    if "entries" in info and info["entries"]:
        entries = [entry["url"] for entry in info["entries"] if entry]
        print(f"Znalazłem {len(entries)} filmów w playliście/kanału")
    else:
        # pojedynczy film
        video_url = info.get("webpage_url") or info.get("id")
        entries = [video_url]
        print("Podano pojedynczy film")

    # Równoległe pobieranie
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(download_single, e, output_path) for e in entries]
        for f in as_completed(futures):
            try:
                f.result()
            except Exception as e:
                print(f"Błąd pobierania: {e}")

# ========================
# Punkt startowy programu
# ========================
if __name__ == "__main__":
    link = input("Podaj link do playlisty, kanału lub filmu YouTube: ")
    workers = input("Ile pobrań równocześnie? (np. 3): ")
    try:
        workers = int(workers)
    except ValueError:
        workers = 3

    # Tworzenie katalogu output_path jeśli nie istnieje
    output_path = "/home/panter/Music/yt"
    os.makedirs(output_path, exist_ok=True)

    download_playlist_parallel(link, output_path=output_path, max_workers=workers)
