# main.py — Main GUI Application
# Tkinter se banaya gaya professional dark theme UI
# Yeh file poori application ka entry point hai
# Features:
#   - Real-time webcam emotion detection
#   - Image upload support
#   - Music recommendations (iTunes API)
#   - Confidence score bars
#   - Mood tips/quotes

import tkinter as tk
from tkinter import filedialog, ttk
import cv2, threading, webbrowser, urllib.request, io, random
from PIL import Image, ImageTk
from emotion import predict_emotion    # AI emotion detection
from spotify_api import get_songs      # Music recommendation
from config import CLASS_NAMES         # 7 emotion names

# ── Color Theme — Dark Mode ──
BG     = "#0A0A0F"   # Main background — almost black
PANEL  = "#12121C"   # Panel background — dark navy
ACCENT = "#7C3AED"   # Purple — primary accent color
HOT    = "#EC4899"   # Pink — detect button color
SPOTIFY= "#1DB954"   # Green — open song button

TEXT   = "#F1F5F9"   # White text
SUBTEXT= "#64748B"   # Gray text — secondary info
MUTED  = "#334155"   # Dark gray — muted text
BORDER = "#252540"   # Border color

# ── Emoji aur Color mapping for each emotion ──
MOOD_EMOJI = {"Angry":"😠","Disgust":"🤢","Fear":"😨","Happy":"😊",
              "Sad":"😢","Surprise":"😲","Neutral":"😐"}
MOOD_COLOR = {"Angry":"#FF4444","Disgust":"#84CC16","Fear":"#8B5CF6",
              "Happy":"#F59E0B","Sad":"#3B82F6","Surprise":"#F97316","Neutral":"#94A3B8"}

# ── Motivational Quotes — Har emotion ke liye 5 quotes ──
MOOD_QUOTES = {
    "Happy":   [
        "Keep smiling, it suits you! 😊",
        "Happiness is contagious — spread it!",
        "You're on top of the world today! 🌟",
        "Good vibes only. You earned it! ✨",
        "Dance like nobody's watching 🕺",
    ],
    "Sad":     [
        "It's okay to feel sad. Better days are coming 💙",
        "Every storm runs out of rain 🌧️",
        "You are stronger than you think 💪",
        "This too shall pass. Hang in there 🤗",
        "Tears water the seeds of your future growth 🌱",
    ],
    "Angry":   [
        "Take a deep breath. You got this 🧘",
        "Channel that energy into something great 🔥",
        "Pause. Breathe. Proceed 💨",
        "Your anger is valid — but don't let it drive 🚗",
        "Breathe in calm, breathe out tension 🌬️",
    ],
    "Fear":    [
        "Courage is not the absence of fear 🦁",
        "You've survived 100% of your bad days ✅",
        "One step at a time 🚶",
        "Feel the fear and do it anyway 💥",
        "You are safe. You are capable. You are enough 🛡️",
    ],
    "Disgust": [
        "Fresh start, fresh mind 🌿",
        "Let it go and move forward 🍃",
        "Focus on what brings you peace ☮️",
        "Rise above it — you're better than this moment 🦅",
        "Clear the clutter, find the calm 🧹",
    ],
    "Surprise":[
        "Life is full of wonderful surprises! 🎉",
        "Embrace the unexpected! 🎊",
        "Plot twist! And it's a good one 😄",
        "Stay curious — the best is yet to come 🔭",
        "Wow moments make the best memories 📸",
    ],
    "Neutral": [
        "A calm mind is a powerful mind 🧠",
        "Balance is the key to everything ⚖️",
        "Steady and strong 💼",
        "Stillness is also a superpower 🧘",
        "Not every day needs a highlight — rest is valid 😌",
    ],
}

# Webcam display size
CAM_W, CAM_H = 240, 160

# ── Helper: Custom Button ──
# Tkinter ka default button ugly lagta hai
# Yeh Label widget ko button jaisa banata hai with hover effect
def mk_btn(parent, text, cmd, bg=ACCENT, fg=TEXT, px=14, py=7):
    b = tk.Label(parent, text=text, bg=bg, fg=fg, cursor="hand2",
                 font=("Helvetica",9,"bold"), padx=px, pady=py)

    # Hover color mapping — mouse aane par color change
    hover = {"#7C3AED":"#A855F7","#EC4899":"#BE185D","#1DB954":"#15803D",
             "#7F1D1D":"#B91C1C","#1E1E30":"#7C3AED","#DC2626":"#B91C1C"}.get(bg,"#555")

    b.bind("<Enter>",    lambda e: b.config(bg=hover))   # Mouse aaya
    b.bind("<Leave>",    lambda e: b.config(bg=bg))       # Mouse gaya
    b.bind("<Button-1>", lambda e: cmd())                  # Click
    return b

# ── Main Application Class ──
class App:
    def __init__(self, root):
        self.root       = root
        self.root.title("🎭 MoodSync AI")
        self.root.configure(bg=BG)
        self.root.state("zoomed")          # Fullscreen maximized
        self.cap         = None            # Webcam capture object
        self.current_pil = None            # Current image (PIL format)
        self.webcam_on   = False           # Webcam on/off state
        self._build()                      # GUI banao
        # Window samne lao — 100ms baad
        self.root.after(100, self._bring_to_front)

    def _bring_to_front(self):
        # Window ko taskbar se samne lao
        self.root.lift()
        self.root.focus_force()
        self.root.attributes("-topmost", True)
        # 500ms baad topmost off karo — user dusri windows use kar sake
        self.root.after(500, lambda: self.root.attributes("-topmost", False))

    def _build(self):
        # HEADER — Title bar

        hdr = tk.Frame(self.root, bg=PANEL, height=54)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Label(hdr, text="🎭 MoodSync AI", font=("Helvetica",15,"bold"),
                 bg=PANEL, fg=TEXT).pack(side="left", padx=20)
        tk.Label(hdr, text="Emotion-driven Music Recommender", font=("Helvetica",9),
                 bg=PANEL, fg=SUBTEXT).pack(side="left")
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x")  # Divider line

        # TOP SECTION — Camera + Controls + Bars

        top = tk.Frame(self.root, bg=PANEL, height=CAM_H + 80)
        top.pack(fill="x"); top.pack_propagate(False)

        # ── Camera Column ──
        cam_col = tk.Frame(top, bg=PANEL)
        cam_col.pack(side="left", padx=16, pady=12)
        tk.Label(cam_col, text="📸 Face Detection", font=("Helvetica",9,"bold"),
                 bg=PANEL, fg="#A855F7").pack(anchor="w", pady=(0,4))

        # Purple border around camera
        cam_container = tk.Frame(cam_col, bg=ACCENT, width=CAM_W+4, height=CAM_H+4)
        cam_container.pack(); cam_container.pack_propagate(False)

        # Camera feed display label
        self.cam = tk.Label(cam_container, bg="#0D0D18",
                             text="📷\nNo feed active",
                             font=("Helvetica",9), fg=SUBTEXT,
                             compound="center", width=CAM_W, height=CAM_H)
        self.cam.place(x=2, y=2, width=CAM_W, height=CAM_H)

        tk.Frame(top, bg=BORDER, width=1).pack(side="left", fill="y", pady=12)

        # ── Middle Column — Mood Display + Buttons ──
        mid_col = tk.Frame(top, bg=PANEL, width=200)
        mid_col.pack(side="left", padx=20, pady=12, fill="y")
        mid_col.pack_propagate(False)

        tk.Label(mid_col, text="🧠 Detected Mood", font=("Helvetica",9,"bold"),
                 bg=PANEL, fg="#A855F7").pack(anchor="w")

        # Detected emotion shown here — large font
        self.mood_lbl = tk.Label(mid_col, text="—", font=("Helvetica",26,"bold"),
                                  bg=PANEL, fg=SUBTEXT)
        self.mood_lbl.pack(anchor="w", pady=(2,0))

        # Confidence percentage shown here
        self.conf_lbl = tk.Label(mid_col, text="Upload or start webcam",
                                  font=("Helvetica",8), bg=PANEL, fg=SUBTEXT)
        self.conf_lbl.pack(anchor="w", pady=(0,10))

        # 3 action buttons
        self.wcam_btn = mk_btn(mid_col, "📷  Start Webcam", self.toggle_webcam, bg=ACCENT)
        self.wcam_btn.pack(fill="x", pady=(0,4))
        mk_btn(mid_col, "🖼  Upload Image",       self.upload, bg="#1E1E30").pack(fill="x", pady=(0,4))
        mk_btn(mid_col, "🔍  Detect & Get Songs", self.detect, bg=HOT).pack(fill="x")

        tk.Frame(top, bg=BORDER, width=1).pack(side="left", fill="y", pady=12)

        # ── Right Column — Confidence Score Bars ──
        bar_col = tk.Frame(top, bg=PANEL)
        bar_col.pack(side="left", fill="both", expand=True, padx=16, pady=12)
        tk.Label(bar_col, text="📊 Confidence Scores", font=("Helvetica",9,"bold"),
                 bg=PANEL, fg="#A855F7").pack(anchor="w", pady=(0,4))
        # Bars dynamically create hoti hain detect ke baad
        self.bars = tk.Frame(bar_col, bg=PANEL)
        self.bars.pack(fill="both", expand=True)

        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x")

        # BOTTOM SECTION — Songs + Tips

        bottom = tk.Frame(self.root, bg=BG)
        bottom.pack(fill="both", expand=True)

        # ── Left: Recommended Songs ──
        left_col = tk.Frame(bottom, bg=BG)
        left_col.pack(side="left", fill="both", expand=True)

        songs_hdr = tk.Frame(left_col, bg=BG)
        songs_hdr.pack(fill="x", padx=16, pady=(10,6))
        tk.Label(songs_hdr, text="🎵 Recommended Songs", font=("Helvetica",13,"bold"),
                 bg=BG, fg=TEXT).pack(side="left")
        # Song count label — "6 tracks"
        self.count_lbl = tk.Label(songs_hdr, text="", font=("Helvetica",9), bg=BG, fg=SUBTEXT)
        self.count_lbl.pack(side="left", padx=8)

        # Scrollable songs area
        sf = tk.Frame(left_col, bg=BG)
        sf.pack(fill="both", expand=True, padx=(14,0))
        self.canvas = tk.Canvas(sf, bg=BG, highlightthickness=0)
        rsb = ttk.Scrollbar(sf, orient="vertical", command=self.canvas.yview)
        self.songs = tk.Frame(self.canvas, bg=BG)
        self.songs.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0,0), window=self.songs, anchor="nw")
        self.canvas.configure(yscrollcommand=rsb.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        rsb.pack(side="right", fill="y")
        # Song cards full width mein rahein
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(
            self.canvas.find_withtag("all")[0], width=e.width))
        # Mouse scroll support
        self.canvas.bind_all("<MouseWheel>",
            lambda e: self.canvas.yview_scroll(-1*(e.delta//120),"units"))
        self._empty_songs()  # Default empty state

        tk.Frame(bottom, bg=BORDER, width=1).pack(side="left", fill="y", pady=8)

        # ── Right: Mood Tips / Quotes ──
        right_col = tk.Frame(bottom, bg=BG, width=380)
        right_col.pack(side="right", fill="y", padx=16, pady=10)
        right_col.pack_propagate(False)

        tk.Label(right_col, text="💡 Mood Tips", font=("Helvetica",13,"bold"),
                 bg=BG, fg=TEXT).pack(anchor="w", pady=(0,8))

        # Quote box with border
        self.quote_outer = tk.Frame(right_col, bg=BORDER, padx=1, pady=1)
        self.quote_outer.pack(fill="both", expand=True)

        self.quote_box = tk.Frame(self.quote_outer, bg="#12121C", padx=20, pady=20)
        self.quote_box.pack(fill="both", expand=True)

        # Colored top bar — emotion color se match karta hai
        self.quote_bar = tk.Frame(self.quote_box, bg=ACCENT, height=4)
        self.quote_bar.pack(fill="x", pady=(0,16))

        # Big emoji
        self.quote_emoji = tk.Label(self.quote_box, text="✨",
                                     font=("Helvetica",36), bg="#12121C", fg=SUBTEXT)
        self.quote_emoji.pack(pady=(10,6))

        # Quote text
        self.quote_lbl = tk.Label(
            self.quote_box,
            text="Detect your mood\nto get a tip!",
            font=("Helvetica", 12),
            bg="#12121C", fg=SUBTEXT,
            wraplength=360, justify="center")
        self.quote_lbl.pack(expand=True, pady=(0,10))

        # "— Happy Mood" label
        self.quote_author = tk.Label(
            self.quote_box, text="",
            font=("Helvetica", 10, "bold"),
            bg="#12121C", fg=MUTED)
        self.quote_author.pack(pady=(0,6))

        # "5 tips available" counter
        self.quote_counter = tk.Label(
            self.quote_box, text="",
            font=("Helvetica", 8),
            bg="#12121C", fg=MUTED)
        self.quote_counter.pack()

        # FOOTER — Status bar + buttons

        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x")
        footer = tk.Frame(self.root, bg=PANEL, height=38)
        footer.pack(fill="x"); footer.pack_propagate(False)

        # Status message — "Ready", "Detecting...", "Done"
        self.status = tk.Label(footer, text="Ready  •  Upload an image or start webcam",
                                font=("Helvetica",8), bg=PANEL, fg=SUBTEXT)
        self.status.pack(side="left", padx=16)
        mk_btn(footer, "✕  Exit",    self.root.destroy, bg="#7F1D1D", py=4).pack(side="right", padx=8, pady=4)
        mk_btn(footer, "↺  Refresh", self.refresh,      bg="#1E1E30", py=4).pack(side="right", pady=4)

    # WEBCAM FUNCTIONS

    def toggle_webcam(self):
        # Webcam on karo
        if not self.webcam_on:
            self.cap = cv2.VideoCapture(0)  # Camera 0 = default webcam
            self.webcam_on = True
            self.wcam_btn.config(text="⏹  Stop Webcam", bg="#DC2626")
            self._frame()  # Frame loop shuru karo
        # Webcam off karo
        else:
            self.webcam_on = False
            if self.cap: self.cap.release()  # Camera release karo
            self.wcam_btn.config(text="📷  Start Webcam", bg=ACCENT)
            self.cam.config(image="", text="📷\nNo feed active", compound="center")

    def _frame(self):
        # Webcam se ek frame lo aur display karo
        # 30ms baad dobara call hoga — ~33 FPS
        if self.webcam_on and self.cap:
            ret, f = self.cap.read()  # Frame read karo
            if ret:
                # BGR (OpenCV) ko RGB (PIL) mein convert karo
                img = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).resize((CAM_W, CAM_H))
                self.current_pil = img  # Current image save karo
                tk_img = ImageTk.PhotoImage(img)
                self.cam.config(image=tk_img, text="")
                self.cam.image = tk_img  # Reference save karo — garbage collection se bachao
            self.root.after(30, self._frame)  # 30ms baad dobara call

    # IMAGE UPLOAD

    def upload(self):
        # File dialog kholo
        self.root.lift()
        self.root.focus_force()
        self.root.attributes("-topmost", True)
        self.root.update()
        path = filedialog.askopenfilename(
            parent=self.root, title="Select an image",
            filetypes=[("Images","*.jpg *.jpeg *.png *.bmp *.webp")])
        self.root.attributes("-topmost", False)

        if path:
            img = Image.open(path).convert("RGB")  # Image load karo
            self.current_pil = img                  # Save karo
            d = img.copy(); d.thumbnail((CAM_W, CAM_H))  # Camera size mein fit karo
            tk_img = ImageTk.PhotoImage(d)
            self.cam.config(image=tk_img, text=""); self.cam.image = tk_img
            self.status.config(text=f"Loaded: {path.split('/')[-1]}")

    # EMOTION DETECTION

    def detect(self):
        # Image nahi hai toh warning do
        if not self.current_pil:
            self.mood_lbl.config(text="⚠ No image", fg=HOT); return

        # UI update karo — "Analysing..."
        self.mood_lbl.config(text="…", fg=SUBTEXT)
        self.conf_lbl.config(text="Analysing…")
        self.status.config(text="Detecting…")

        # Alag thread mein run karo — GUI freeze na ho
        # Threading = AI + Songs background mein chalte hain
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        # Yeh alag thread mein chalta hai
        # Step 1: Emotion detect karo (AI model)
        emotion, conf, probs = predict_emotion(self.current_pil)

        # Step 2: UI update karo — main thread mein
        self.root.after(0, lambda: self._update_mood(emotion, conf, probs))

        # Step 3: Songs fetch karo (iTunes API)
        songs = get_songs(emotion, limit=6)

        # Step 4: Songs show karo — main thread mein
        self.root.after(0, lambda: self._show_songs(songs, emotion))

    # UI UPDATE FUNCTIONS

    def _update_mood(self, emotion, conf, probs):
        # Emotion aur confidence display karo
        color = MOOD_COLOR.get(emotion, TEXT)
        self.mood_lbl.config(text=f"{MOOD_EMOJI.get(emotion,'')}  {emotion}", fg=color)
        self.conf_lbl.config(text=f"Confidence: {conf*100:.1f}%")

        # ── Confidence Bars Update ──
        for w in self.bars.winfo_children(): w.destroy()  # Purani bars hatao

        for i, name in enumerate(CLASS_NAMES):
            p = float(probs[i])
            is_top = name == emotion  # Yeh detected emotion hai?

            row = tk.Frame(self.bars, bg=PANEL); row.pack(fill="x", pady=1)

            # Emotion name label
            tk.Label(row, text=f"{MOOD_EMOJI.get(name,'')} {name}",
                     font=("Helvetica",8,"bold" if is_top else "normal"),
                     bg=PANEL, fg=MOOD_COLOR.get(name,TEXT) if is_top else SUBTEXT,
                     width=13, anchor="w").pack(side="left")

            # Progress bar background
            track = tk.Frame(row, bg=MUTED, height=7)
            track.pack(side="left", fill="x", expand=True, padx=4)

            # Colored bar — width probability se calculate hoti hai
            c = tk.Canvas(track, bg=MUTED, height=7, highlightthickness=0)
            c.pack(fill="both", expand=True)
            c.after(60, lambda cv=c, pv=p, cl=MOOD_COLOR.get(name,ACCENT): (
                cv.update_idletasks(),
                cv.create_rectangle(0,0,max(2,int(cv.winfo_width()*pv)),7,fill=cl,outline="")))

            # Percentage text
            tk.Label(row, text=f"{int(p*100)}%", font=("Helvetica",8),
                     bg=PANEL, fg=MOOD_COLOR.get(name,TEXT) if is_top else SUBTEXT,
                     width=4).pack(side="left")

        # ── Mood Quote Update ──
        quotes = MOOD_QUOTES.get(emotion, ["Stay positive! ✨"])
        quote  = random.choice(quotes)  # Random quote choose karo
        emoji  = MOOD_EMOJI.get(emotion, "✨")

        self.quote_emoji.config(text=emoji, fg=color)
        self.quote_lbl.config(text=f'"{quote}"', fg=color,
                               font=("Helvetica", 13, "italic"))
        self.quote_author.config(text=f"— {emotion} Mood", fg=color)
        self.quote_bar.config(bg=color)  # Top bar ka color emotion se match
        self.quote_counter.config(
            text=f"{len(quotes)} tips available for this mood", fg=MUTED)

    def _empty_songs(self):
        # Default state — koi songs nahi
        for w in self.songs.winfo_children(): w.destroy()
        tk.Label(self.songs, text="🎵", font=("Helvetica",36), bg=BG, fg=MUTED).pack(pady=(30,6))
        tk.Label(self.songs, text="No songs yet", font=("Helvetica",12,"bold"), bg=BG, fg=MUTED).pack()
        tk.Label(self.songs, text="Detect your emotion to get music recommendations",
                 font=("Helvetica",9), bg=BG, fg=SUBTEXT).pack(pady=4)

    def _show_songs(self, songs, emotion):
        # Songs fetch hone ke baad display karo
        self.status.config(text=f"Done  •  {len(songs)} songs for {emotion}")
        self.count_lbl.config(text=f"{len(songs)} tracks")
        for w in self.songs.winfo_children(): w.destroy()

        if not songs: self._empty_songs(); return

        color = MOOD_COLOR.get(emotion, ACCENT)
        tk.Label(self.songs, text=f"{MOOD_EMOJI.get(emotion,'')} Songs for {emotion} mood",
                 font=("Helvetica",11,"bold"), bg=BG, fg=color).pack(anchor="w", padx=4, pady=(0,8))

        colors = list(MOOD_COLOR.values())
        for i, s in enumerate(songs):
            self._card(s, colors[i % len(colors)])  # Har song ka card banao

    def _card(self, song, accent):
        # Individual song card UI
        outer = tk.Frame(self.songs, bg=BORDER, padx=1, pady=1)
        outer.pack(fill="x", padx=4, pady=3, expand=True)
        card = tk.Frame(outer, bg="#1A1A2E"); card.pack(fill="x", expand=True)

        # Left colored strip — accent color
        tk.Frame(card, bg=accent, width=4).pack(side="left", fill="y")

        # Album art placeholder — image load hone tak emoji show hoga
        art = tk.Label(card, text="🎵", font=("Helvetica",18), bg="#1A1A2E",
                       fg=SUBTEXT, width=5, height=3)
        art.pack(side="left", padx=8, pady=6)

        # Album art alag thread mein load karo — UI block na ho
        if song.get("image"):
            threading.Thread(target=lambda u=song["image"],l=art: self._art(u,l),
                           daemon=True).start()

        # Song info
        info = tk.Frame(card, bg="#1A1A2E")
        info.pack(side="left", fill="x", expand=True, pady=6)
        tk.Label(info, text=song["name"], font=("Helvetica",10,"bold"),
                 bg="#1A1A2E", fg=TEXT, anchor="w", wraplength=450).pack(anchor="w")
        tk.Label(info, text=f"🎤 {song['artist']}  |  💿 {song['album']}",
                 font=("Helvetica",8), bg="#1A1A2E", fg=SUBTEXT, anchor="w").pack(anchor="w")

        # Open in Apple Music button
        mk_btn(card, "▶ Open", lambda u=song["url"]: webbrowser.open(u),
               bg=SPOTIFY).pack(side="right", padx=10, pady=8)

    def _art(self, url, label):
        # Album art URL se download karo aur display karo
        try:
            data   = urllib.request.urlopen(url, timeout=5).read()
            img    = Image.open(io.BytesIO(data)).resize((50,50))
            tk_img = ImageTk.PhotoImage(img)
            label.config(image=tk_img, text="", width=50, height=50)
            label.image = tk_img  # Reference save karo
        except:
            pass  # Image load na ho toh emoji rahega

    # REFRESH — Reset Everything

    def refresh(self):
        if self.webcam_on: self.toggle_webcam()  # Webcam band karo
        self.current_pil = None
        self.cam.config(image="", text="📷\nNo feed active", compound="center")
        self.mood_lbl.config(text="—", fg=SUBTEXT)
        self.conf_lbl.config(text="Upload or start webcam")
        for w in self.bars.winfo_children(): w.destroy()
        self.count_lbl.config(text="")
        self.quote_emoji.config(text="✨", fg=SUBTEXT)
        self.quote_lbl.config(text="Detect your mood\nto get a tip!", fg=SUBTEXT,
                               font=("Helvetica", 12))
        self.quote_author.config(text="", fg=MUTED)
        self.quote_bar.config(bg=ACCENT)
        self.quote_counter.config(text="")
        self._empty_songs()
        self.status.config(text="Reset  •  Ready")


# APPLICATION ENTRY POINT

if __name__ == "__main__":
    root = tk.Tk()
    root.title("🎭 MoodSync AI")
    root.configure(bg="#0A0A0F")
    root.state("zoomed")

    # Loading screen — model load hone tak dikhao
    loading = tk.Label(root,
                       text="🎭 MoodSync AI\n\nLoading, please wait...",
                       font=("Helvetica", 20, "bold"),
                       bg="#0A0A0F", fg="#7C3AED")
    loading.pack(expand=True)
    root.update()

    # Loading screen hatao aur app shuru karo
    loading.destroy()
    App(root)
    root.mainloop()  # GUI event loop — app chalta raha