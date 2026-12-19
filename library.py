# Owner: Everyone
# File: library.py
# Lab: L03 - Dictionaries and CRUD (Library)
#
# Description:
# The song library: a dictionary from song id to Song, with add, edit,
# remove and lookup.

from song import Song, validate_song_fields


class Library:
    """All songs of PyTunes, kept in a dictionary: song_id -> Song."""

    def __init__(self):
        """Create an empty library."""
        self.songs = {}   # dictionary: song_id -> Song
        self.next_id = 1  # the id the next new song will get

    def add_song(self, title, artist, genre, year, duration):
        """Add a song. Returns (song, []) or (None, errors)."""
        errors = validate_song_fields(title, artist, genre, year, duration)
        if errors:
            return None, errors
        for s in self.songs.values():
            if (s.title.lower() == title.strip().lower()
                    and s.artist.lower() == artist.strip().lower()):
                return None, ["this song already exists."]
        song = Song(self.next_id, title.strip(), artist.strip(),
                    genre.strip().lower(), year, duration)
        self.songs[song.song_id] = song
        self.next_id += 1
        return song, []

    def load_songs(self, song_dicts):
        """Fill the library from a list of song dictionaries (see songs_data.py)."""
        for d in song_dicts:
            song = Song.from_dict(d)
            self.songs[song.song_id] = song
        self.next_id = max(self.songs) + 1 if self.songs else 1

    def get_song(self, song_id):
        """Return the Song with this id, or None if there is no such song."""
        return self.songs.get(song_id)

    def remove_song(self, song_id):
        """Delete a song. Return True if it existed, False if not."""
        return self.songs.pop(song_id, None) is not None

    def all_songs(self):
        """Return all songs as a list, ordered by id."""
        return [self.songs[song_id] for song_id in sorted(self.songs)]

    def update_song(self, song_id, title=None, artist=None, genre=None, year=None, duration=None):
        """Update the given fields of a song. Returns (song, []) or (None, errors)."""
        song = self.songs.get(song_id)
        if song is None:
            return None, ["No song with that id."]
        new_title = song.title if title is None else title
        new_artist = song.artist if artist is None else artist
        new_genre = song.genre if genre is None else genre
        new_year = song.year if year is None else year
        new_duration = song.duration if duration is None else duration

        errors = validate_song_fields(new_title, new_artist, new_genre, new_year, new_duration)
        if errors:
            return None, errors
        for other in self.songs.values():
            if (other.song_id != song_id
                    and other.title.lower() == new_title.strip().lower()
                    and other.artist.lower() == new_artist.strip().lower()):
                return None, ["another song with this title and artist already exists."]

        song.title = new_title.strip()
        song.artist = new_artist.strip()
        song.genre = new_genre.strip().lower()
        song.year = new_year
        song.duration = new_duration
        return song, []
