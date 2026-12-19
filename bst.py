# Owner: Bach
# File: bst.py
# Lab: L07 - Binary Search Tree
#
# Description:
# A binary search tree of songs, keyed by release year. Songs from the same
# year share one node. Searching by year or year range does not need to look
# at every song: at each node it can skip a whole side of the tree.


class BSTNode:
    """One node: a year, all songs of that year, and two children."""

    def __init__(self, year):
        """Create a node for one year, with no songs and no children."""
        self.year = year
        self.songs = []
        self.left = None
        self.right = None


class YearBST:
    """A binary search tree of songs, ordered by release year."""

    def __init__(self):
        """Create an empty tree."""
        self.root = None

    def insert(self, song):
        """Add a song; songs of the same year share one node."""
        self.root = self._insert(self.root, song)

    def _insert(self, node, song):
        """Recursive helper for insert."""

        if node is None:
            node = BSTNode(song.year)
            node.songs.append(song)
            return node

        if song.year < node.year:
            node.left = self._insert(node.left, song)

        elif song.year > node.year:
            node.right = self._insert(node.right, song)

        else:
            node.songs.append(song)

        return node

    def search(self, year):
        """Return the songs of one year, or [] if there are none."""
        current = self.root

        while current is not None:

            if year == current.year:
                return current.songs

            elif year < current.year:
                current = current.left

            else:
                current = current.right

        return []

    def range(self, low, high):
        """Return the songs from year low to year high (both included), oldest first."""
        result = []

        if low > high:
            return result

        self._range(self.root, low, high, result)

        return result

    def _range(self, node, low, high, result):
        """Recursive helper for range; skips branches outside the range."""

        if node is None:
            return

        if node.year > low:
            self._range(node.left, low, high, result)

        if low <= node.year <= high:
            result.extend(node.songs)

        if node.year < high:
            self._range(node.right, low, high, result)

    def min_year(self):
        """Return the earliest year, or None if the tree is empty."""
        current = self.root

        if current is None:
            return None

        while current.left is not None:
            current = current.left

        return current.year

    def max_year(self):
        """Return the latest year, or None if the tree is empty."""
        current = self.root

        if current is None:
            return None

        while current.right is not None:
            current = current.right

        return current.year

    def all_songs(self):
        """Return every song ordered by year (in-order walk)."""
        result = []
        self._all_songs(self.root, result)
        return result

    def _all_songs(self, node, result):
        """Recursive helper for all_songs."""

        if node is None:
            return

        self._all_songs(node.left, result)

        result.extend(node.songs)

        self._all_songs(node.right, result)

    def delete(self, year):
        """Remove a year and all of its songs."""
        self.root = self._delete(self.root, year)

    def _delete(self, node, year):
        """Recursive helper for delete; a node with two children takes its in-order successor."""

        if node is None:
            return None

        if year < node.year:
            node.left = self._delete(node.left, year)

        elif year > node.year:
            node.right = self._delete(node.right, year)

        else:
            if node.left is None:
                return node.right

            if node.right is None:
                return node.left

            successor = node.right

            while successor.left is not None:
                successor = successor.left

            node.year = successor.year
            node.songs = successor.songs

            node.right = self._delete(
                node.right, successor.year
            )

        return node
