import tkinter as tk
from tkinter import filedialog
import pygame
import sqlite3
import os
import random

# ------------------ DATABASE SETUP ------------------
os.makedirs("database", exist_ok=True)
conn = sqlite3.connect("database/player.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS song_stats (
    song TEXT PRIMARY KEY,
    play_count INTEGER DEFAULT 0
)
""")
conn.commit()

# ------------------ FUNCTIONS ------------------
def update_play_count(song_path):
    """Increase play count without duplicates"""
    song_name = os.path.basename(song_path)

    cursor.execute("""
    INSERT INTO song_stats (song, play_count)
    VALUES (?, 1)
    ON CONFLICT(song)
    DO UPDATE SET play_count = play_count + 1
    """, (song_name,))

    conn.commit()


def show_song_stats():
    """Display song name + play count in GUI"""
    stats_list.delete(0, tk.END)

    cursor.execute("""
    SELECT song, play_count FROM song_stats
    ORDER BY play_count DESC
    """)

    for song, count in cursor.fetchall():
        stats_list.insert(tk.END, f"{song} → {count} plays")


# ------------------ PYGAME INIT ------------------
pygame.mixer.init()

# ------------------ MEDIA PLAYER CLASS ------------------
class MediaPlayer:
    def __init__(self):
        self.queue = []
        self.current_index = 0
        self.shuffle = False

    def add_songs(self, files):
        if not files:
            return

        self.queue.extend(files)
        song_list.delete(0, tk.END)

        for song in self.queue:
            song_list.insert(tk.END, os.path.basename(song))

        status.set("Songs added successfully")

    def play(self):
        if not self.queue:
            status.set("No songs in playlist")
            return

        if self.shuffle:
            self.current_index = random.randint(0, len(self.queue) - 1)

        song_path = self.queue[self.current_index]

        pygame.mixer.music.load(song_path)
        pygame.mixer.music.play()

        update_play_count(song_path)
        show_song_stats()

        status.set(f"Playing: {os.path.basename(song_path)}")

    def pause(self):
        pygame.mixer.music.pause()
        status.set("Paused")

    def resume(self):
        pygame.mixer.music.unpause()
        status.set("Resumed")

    def stop(self):
        pygame.mixer.music.stop()
        status.set("Stopped")

    def next_song(self):
        if not self.queue:
            status.set("No songs in playlist")
            return

        pygame.mixer.music.stop()
        self.current_index = (self.current_index + 1) % len(self.queue)
        self.play()

    def toggle_shuffle(self):
        self.shuffle = not self.shuffle
        status.set("Shuffle ON" if self.shuffle else "Queue Mode ON")


from tkinter import ttk

# ------------------ GUI SETUP ------------------
player = MediaPlayer()

root = tk.Tk()
root.title("Smart Media Player")
root.geometry("700x650")
root.configure(bg="#121212")

style = ttk.Style()
style.theme_use("clam")

# Customize styles
style.configure("TButton",
                font=("Segoe UI", 10, "bold"),
                padding=6,
                background="#1DB954",
                foreground="white")

style.configure("TScale", background="#121212")
style.configure("TProgressbar", thickness=6)

status = tk.StringVar()
status.set("Welcome to Smart Player")

# ------------------ HEADER ------------------
tk.Label(root,
         text="🎵 Smart Media Player",
         font=("Segoe UI", 20, "bold"),
         bg="#121212",
         fg="white").pack(pady=10)

# ------------------ NOW PLAYING ------------------
now_playing = tk.StringVar()
now_playing.set("No song playing")

tk.Label(root,
         textvariable=now_playing,
         font=("Segoe UI", 12),
         bg="#121212",
         fg="#1DB954").pack(pady=5)

# ------------------ SONG LIST ------------------
frame_list = tk.Frame(root, bg="#121212")
frame_list.pack(pady=10)

song_list = tk.Listbox(frame_list,
                       width=70,
                       height=8,
                       bg="#181818",
                       fg="white",
                       selectbackground="#1DB954",
                       font=("Segoe UI", 10),
                       bd=0,
                       highlightthickness=0)
song_list.pack()

# ------------------ PROGRESS BAR ------------------
progress = ttk.Progressbar(root, orient="horizontal", length=500, mode="determinate")
progress.pack(pady=10)

# ------------------ CONTROLS ------------------
control_frame = tk.Frame(root, bg="#121212")
control_frame.pack(pady=15)

def add_songs():
    files = filedialog.askopenfilenames()
    player.add_songs(files)

def play_song():
    player.play()
    if player.queue:
        now_playing.set(f"Playing: {os.path.basename(player.queue[player.current_index])}")

def next_song():
    player.next_song()
    if player.queue:
        now_playing.set(f"Playing: {os.path.basename(player.queue[player.current_index])}")

ttk.Button(control_frame, text="Add", command=add_songs).grid(row=0, column=0, padx=5)
ttk.Button(control_frame, text="Play", command=play_song).grid(row=0, column=1, padx=5)
ttk.Button(control_frame, text="Pause", command=player.pause).grid(row=0, column=2, padx=5)
ttk.Button(control_frame, text="Resume", command=player.resume).grid(row=0, column=3, padx=5)
ttk.Button(control_frame, text="Stop", command=player.stop).grid(row=0, column=4, padx=5)

ttk.Button(control_frame, text="Next", command=next_song).grid(row=1, column=1, pady=8)
ttk.Button(control_frame, text="Shuffle", command=player.toggle_shuffle).grid(row=1, column=2)

# ------------------ VOLUME CONTROL ------------------
tk.Label(root, text="🔊 Volume",
         bg="#121212",
         fg="white",
         font=("Segoe UI", 10)).pack()

def set_volume(val):
    pygame.mixer.music.set_volume(float(val))

volume_slider = ttk.Scale(root, from_=0, to=1, orient="horizontal", command=set_volume)
volume_slider.set(0.5)
volume_slider.pack(pady=5)

# ------------------ STATUS ------------------
tk.Label(root,
         textvariable=status,
         font=("Segoe UI", 10),
         bg="#121212",
         fg="gray").pack(pady=5)

# ------------------ ANALYTICS ------------------
tk.Label(root,
         text="📊 Song Analytics",
         font=("Segoe UI", 14, "bold"),
         bg="#121212",
         fg="white").pack(pady=10)

stats_list = tk.Listbox(root,
                        width=70,
                        height=6,
                        bg="#181818",
                        fg="white",
                        font=("Segoe UI", 10),
                        bd=0)
stats_list.pack()

# ------------------ CLOSE ------------------
def on_close():
    conn.close()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_close)

root.mainloop()

