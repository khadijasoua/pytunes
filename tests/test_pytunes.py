"""Tests for the PyTunes data structures. Run from the project folder:

    python3 -m unittest discover tests
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bst import YearBST
from graph import build_graph, radio, shortest_path
from library import Library
from player import Player
from playlist import Playlist
from ranking import top_k
from search import search
from song import Song, format_duration, validate_song_fields
from songs_data import SONGS


def make_library():
    library = Library()
    library.load_songs(SONGS)
    return library


class TestSong(unittest.TestCase):
    def test_format_duration(self):
        self.assertEqual(format_duration(214), "3:34")
        self.assertEqual(format_duration(60), "1:00")

    def test_validation(self):
        self.assertEqual(validate_song_fields("A", "B", "pop", 2000, 200), [])
        self.assertTrue(validate_song_fields("", "B", "pop", 2000, 200))
        self.assertTrue(validate_song_fields("A", "B", "pop", 1800, 200))
        self.assertTrue(validate_song_fields("A", "B", "pop", 2000, 0))


class TestLibrary(unittest.TestCase):
    def test_load_and_lookup(self):
        library = make_library()
        self.assertEqual(len(library.all_songs()), len(SONGS))
        self.assertEqual(library.get_song(1).title, "Umbrella")

    def test_add_edit_remove(self):
        library = make_library()
        song, errors = library.add_song("New Song", "New Artist", "Pop", 2020, 180)
        self.assertEqual(errors, [])
        self.assertEqual(song.genre, "pop")

        duplicate, errors = library.add_song("new song", "new artist", "pop", 2020, 180)
        self.assertIsNone(duplicate)
        self.assertTrue(errors)

        library.update_song(song.song_id, title="Renamed")
        self.assertEqual(library.get_song(song.song_id).title, "Renamed")

        self.assertTrue(library.remove_song(song.song_id))
        self.assertFalse(library.remove_song(song.song_id))


class TestSearch(unittest.TestCase):
    def test_text_genre_and_year(self):
        songs = make_library().all_songs()
        self.assertTrue(all("love" in s.title.lower() for s in search(songs, "love")))
        self.assertTrue(all(s.genre == "hip-hop" for s in search(songs, genre="Hip-Hop")))
        in_range = search(songs, year_from=2010, year_to=2015)
        self.assertTrue(all(2010 <= s.year <= 2015 for s in in_range))


class TestPlaylist(unittest.TestCase):
    def setUp(self):
        self.songs = make_library().all_songs()[:3]
        self.playlist = Playlist("Test")
        for song in self.songs:
            self.playlist.add(song)

    def test_next_and_previous(self):
        self.assertEqual(self.playlist.current_song(), self.songs[0])
        self.assertEqual(self.playlist.play_next(), self.songs[1])
        self.assertEqual(self.playlist.play_previous(), self.songs[0])
        self.assertIsNone(self.playlist.play_previous())

    def test_remove_keeps_links(self):
        self.assertTrue(self.playlist.remove(self.songs[1].song_id))
        self.assertEqual(self.playlist.to_list(), [self.songs[0], self.songs[2]])
        self.assertEqual(self.playlist.size, 2)
        self.assertEqual(self.playlist.tail.prev.song, self.songs[0])


class TestPlayer(unittest.TestCase):
    def test_queue_is_fifo_and_history_is_lifo(self):
        a, b, c = make_library().all_songs()[:3]
        player = Player()
        player.enqueue(a)
        player.enqueue(b)
        self.assertEqual(player.play_from_queue(), a)
        self.assertEqual(player.play_from_queue(), b)
        player.play(c)
        self.assertEqual(player.go_back(), b)
        self.assertEqual(player.go_back(), a)
        self.assertIsNone(player.go_back())


class TestYearBST(unittest.TestCase):
    def setUp(self):
        self.songs = make_library().all_songs()
        self.tree = YearBST()
        for song in self.songs:
            self.tree.insert(song)

    def test_in_order_is_sorted_by_year(self):
        years = [s.year for s in self.tree.all_songs()]
        self.assertEqual(years, sorted(years))
        self.assertEqual(len(years), len(self.songs))

    def test_search_range_min_max(self):
        self.assertTrue(all(s.year == 2019 for s in self.tree.search(2019)))
        in_range = self.tree.range(2000, 2010)
        expected = [s for s in self.songs if 2000 <= s.year <= 2010]
        self.assertEqual(len(in_range), len(expected))
        self.assertEqual(self.tree.min_year(), min(s.year for s in self.songs))
        self.assertEqual(self.tree.max_year(), max(s.year for s in self.songs))

    def test_delete(self):
        self.tree.delete(2019)
        self.assertEqual(self.tree.search(2019), [])


class TestRanking(unittest.TestCase):
    def test_top_k_matches_full_sort(self):
        songs = make_library().all_songs()
        expected = sorted(songs, key=lambda s: (s.plays, s.song_id), reverse=True)[:5]
        self.assertEqual(top_k(songs, 5), expected)
        self.assertEqual(top_k(songs, 0), [])


class TestGraph(unittest.TestCase):
    def setUp(self):
        self.graph = build_graph(SONGS)

    def test_links_are_both_ways(self):
        for artist, neighbours in self.graph.items():
            for other in neighbours:
                self.assertIn(artist, self.graph[other])

    def test_radio_closest_first(self):
        result = radio(self.graph, "Rihanna", max_hops=1)
        self.assertEqual(set(result), self.graph["Rihanna"])
        self.assertNotIn("Rihanna", result)

    def test_shortest_path(self):
        path = shortest_path(self.graph, "Eminem", "Paul McCartney")
        self.assertEqual(path[0], "Eminem")
        self.assertEqual(path[-1], "Paul McCartney")
        for a, b in zip(path, path[1:]):
            self.assertIn(b, self.graph[a])
        self.assertEqual(shortest_path(self.graph, "Rihanna", "Rihanna"), ["Rihanna"])
        self.assertIsNone(shortest_path(self.graph, "Rihanna", "Nobody"))


if __name__ == "__main__":
    unittest.main()
