# Owner: Bach
# File: ranking.py
# Lab: L07 - Heap (top-k most played songs)
#
# Description:
# Find the most-played songs with a min-heap. The heap never holds more than
# k songs, so one pass over the library is enough (O(n log k)).

import heapq


def top_k(songs, k=10):
    """Return the k most-played songs, most played first (min-heap of size k)."""
    if k <= 0:
        return []

    heap = []

    for song in songs:
        entry = (song.plays, song.song_id, song)

        if len(heap) < k:
            heapq.heappush(heap, entry)
        elif entry[:2] > heap[0][:2]:
            heapq.heapreplace(heap, entry)

    result = sorted(heap, reverse=True)
    return [entry[2] for entry in result]


def top_k_for_year(songs, year, k=10):
    """Return the k most-played songs of one year."""
    return top_k([song for song in songs if song.year == year], k)


def top_k_for_year_range(songs, start_year, end_year, k=10):
    """Return the k most-played songs from start_year to end_year (both included)."""
    if start_year > end_year:
        return []
    return top_k([song for song in songs if start_year <= song.year <= end_year], k)
