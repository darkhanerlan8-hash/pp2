"""Playlist + playback logic for the Music Player (built on pygame.mixer)."""
import os
import pygame

SUPPORTED = (".wav", ".mp3", ".ogg")


class MusicPlayer:
    def __init__(self, music_dir):
        self.music_dir = music_dir
        self.playlist = self.load_playlist()
        self.index = 0
        self.playing = False
        self.lengths = {}          # cache of track lengths (seconds)

    # ---------- playlist management ----------
    def load_playlist(self):
        """Collect every supported audio file in the music folder (sorted by name)."""
        if not os.path.isdir(self.music_dir):
            return []
        files = [f for f in sorted(os.listdir(self.music_dir)) if f.lower().endswith(SUPPORTED)]
        return [os.path.join(self.music_dir, f) for f in files]

    @property
    def current_path(self):
        return self.playlist[self.index] if self.playlist else None

    @property
    def current_name(self):
        return os.path.basename(self.current_path) if self.playlist else "No tracks found"

    # ---------- controls ----------
    def play(self):
        if not self.playlist:
            return
        pygame.mixer.music.load(self.current_path)
        pygame.mixer.music.play()
        self.playing = True

    def stop(self):
        pygame.mixer.music.stop()
        self.playing = False

    def next(self):
        if self.playlist:
            self.index = (self.index + 1) % len(self.playlist)
            self.play()

    def previous(self):
        if self.playlist:
            self.index = (self.index - 1) % len(self.playlist)
            self.play()

    def update(self):
        """Auto-advance to the next track when the current one finishes."""
        if self.playing and not pygame.mixer.music.get_busy():
            self.next()

    # ---------- progress ----------
    def position(self):
        """Seconds played in the current track."""
        if not self.playing:
            return 0.0
        return max(pygame.mixer.music.get_pos(), 0) / 1000

    def length(self):
        """Length of the current track in seconds (0 if unknown, e.g. some MP3s)."""
        path = self.current_path
        if path is None:
            return 0.0
        if path not in self.lengths:
            try:
                self.lengths[path] = pygame.mixer.Sound(path).get_length()
            except pygame.error:
                self.lengths[path] = 0.0
        return self.lengths[path]
