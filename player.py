# Owner: Yousef
# File: player.py
# Lab: L06 - Stack (history) and Queue (Up Next)
#
# Description:
# The player: the song playing now, a history stack (go back) and an
# Up Next queue. It does not print or read input.

from collections import deque


class Player:
    """Keep track of the current song, previous songs, and queued songs."""

    def __init__(self):
        """Start with nothing playing, an empty history and an empty queue."""
        self.now_playing = None
        self.history = []       # Stack (LIFO): last song saved is first to go back to
        self.up_next = deque()  # Queue (FIFO): first song added plays first

    def play(self, song):
        """Play a song, remembering the previous song and counting the play."""
        if self.now_playing is not None:
            self.history.append(self.now_playing)

        self.now_playing = song
        song.plays += 1

    def enqueue(self, song):
        """Add a song to the back of the Up Next queue."""
        self.up_next.append(song)

    def play_from_queue(self):
        """Play the next queued song, or return None if the queue is empty."""
        if not self.up_next:
            return None

        song = self.up_next.popleft()
        self.play(song)
        return song

    def go_back(self):
        """Return to the previous song, or return None if history is empty."""
        if not self.history:
            return None

        self.now_playing = self.history.pop()
        return self.now_playing
