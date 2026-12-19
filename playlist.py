# Owner: Qumber
# File: playlist.py
# Lab: L05 - Doubly Linked List
#
# Description:
# A playlist implemented as a doubly linked list. Each node stores a
# Song object and links to its previous and next nodes. The playlist
# supports adding, removing, and navigating songs in both directions.


class Node:
    """One link in the playlist: a song plus links to the previous and next node."""

    def __init__(self, song):
        """Create a node holding a song; initially it has no neighbours."""
        self.song = song
        self.next = None
        self.prev = None


class Playlist:
    """A playlist: a doubly linked list of songs with one current song."""

    def __init__(self, name):
        """Initialise an empty playlist; no song is currently selected."""
        self.name = name
        self.head = None
        self.tail = None
        self.current = None
        self.size = 0

    def add(self, song):
        """Append a song to the end; return None."""
        node = Node(song)

        if self.head is None:
            # First node becomes head, tail, and current
            self.head = self.tail = self.current = node
        else:
            # Link the new node in both directions after the old tail
            node.prev = self.tail
            self.tail.next = node
            self.tail = node

        self.size += 1

    def remove(self, song_id):
        """Remove the first song with song_id; return True if found, else False."""
        node = self.head

        while node is not None:
            if node.song.song_id == song_id:
                # Bypass the node from the previous side (or move head)
                if node.prev is not None:
                    node.prev.next = node.next
                else:
                    self.head = node.next

                # Bypass the node from the next side (or move tail)
                if node.next is not None:
                    node.next.prev = node.prev
                else:
                    self.tail = node.prev

                # Never leave current pointing to a removed node
                if self.current is node:
                    self.current = node.next or node.prev

                self.size -= 1
                return True

            node = node.next

        return False

    def current_song(self):
        """Return the selected Song, or None if the playlist is empty."""
        if self.current is None:
            return None
        return self.current.song

    def play_next(self):
        """Move one node forward; return its Song, or None at the end."""
        if self.current is None or self.current.next is None:
            return None

        self.current = self.current.next
        return self.current.song

    def play_previous(self):
        """Move one node backward; return its Song, or None at the start."""
        if self.current is None or self.current.prev is None:
            return None

        self.current = self.current.prev
        return self.current.song

    def to_list(self):
        """Return all Song objects in order, from head to tail, as a list."""
        songs = []
        node = self.head

        while node is not None:
            songs.append(node.song)
            node = node.next

        return songs

    def insert_after(self, song_id, song):
        """Insert a song after the given song id. Returns True if it worked, else False."""
        node = self.head

        while node is not None:
            if node.song.song_id == song_id:
                new_node = Node(song)

                new_node.prev = node
                new_node.next = node.next

                if node.next is not None:
                    node.next.prev = new_node
                else:
                    self.tail = new_node

                node.next = new_node

                self.size += 1
                return True

            node = node.next

        return False
