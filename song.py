# Owner: Everyone
# File: song.py
# Lab: L01 - Variables, types and classes (Song)
#
# Description:
# The Song class (title, artist, genre, year, length, plays) and small helpers:
# validation, duration formatting and totals.

CURRENT_YEAR = 2026

class Song:
    """One song: its title, artist, genre, year, length and play count."""

    def __init__(self, song_id, title, artist, genre, year, duration, plays=0):
        """Store the details of one song."""
        self.song_id = song_id      # int, unique
        self.title = title          # str
        self.artist = artist        # str
        self.genre = genre          # str, always lowercase
        self.year = year            # int
        self.duration = duration    # int, length in seconds
        self.plays = plays          # int, how often it was played

    def to_dict(self):
        """Turn the Song into a dictionary."""
        return {
            "song_id": self.song_id,
            "title": self.title,
            "artist": self.artist,
            "genre": self.genre,
            "year": self.year,
            "duration": self.duration,
            "plays": self.plays,
        }

    @classmethod
    def from_dict(cls, d):
        """Build a Song from a dictionary (the opposite of to_dict). Used to load songs_data.py."""
        return cls(d["song_id"], d["title"], d["artist"], d["genre"],
                   d["year"], d["duration"], d.get("plays", 0))

    def __str__(self):
        """Return the song as one printable line."""
        return (f"[{self.song_id:>2}] {self.title} - {self.artist} "
                f"({self.year}, {format_duration(self.duration)}, "
                f"{self.plays} plays)")

def format_duration(seconds):
    """Turn a length in seconds into "minutes:seconds", e.g. 214 -> "3:34"."""
    minutes, secs = divmod(seconds, 60)
    return f"{minutes}:{secs:02}"

def validate_song_fields(title, artist, genre, year, duration):
    """Return a list of error messages. Empty list means everything is valid."""
    errors = []
    if not title or not title.strip():
        errors.append("Title cannot be empty.")
    if not artist or not artist.strip():
        errors.append("Artist cannot be empty.")
    if not genre or not genre.strip():
        errors.append("Genre cannot be empty.")
    if not isinstance(year, int) or year < 1900 or year > CURRENT_YEAR:
        errors.append(f"Year must be a whole number from 1900 to {CURRENT_YEAR}.")
    if not isinstance(duration, int) or duration <= 0 or duration > 3600:
        errors.append("Duration must be a whole number of seconds (1 to 3600).")
    return errors

def total_duration(songs):
    """Add up the lengths of a list of songs and return the total in seconds."""
    total = 0
    for s in songs:
        total += s.duration
    return total

def average_plays(songs):
    """Return the average number of plays across a list of songs (0.0 if the list is empty)."""
    if len(songs) == 0:
        return 0.0
    return sum(s.plays for s in songs) / len(songs)
