# Owner: Adam
# File: search.py
# Lab: L04 - Strings and list comprehensions
#
# Description:
# Search and filter songs. Every function takes a list of Song objects and
# returns a new list of Song objects. Nothing here prints or changes the songs.


def normalize(text):
    """Lowercase the text and collapse extra spaces."""
    return " ".join(text.lower().split())


def search_title(songs, query):
    """Songs whose title contains the query."""
    q = normalize(query)
    return [song for song in songs if q in normalize(song.title)]


def search_artist(songs, query):
    """Songs whose artist contains the query."""
    q = normalize(query)
    return [song for song in songs if q in normalize(song.artist)]


def search_text(songs, query):
    """Songs where every word of the query is in the title or the artist."""
    words = normalize(query).split()
    if not words:
        return []
    result = []
    for song in songs:
        text = normalize(song.title + " " + song.artist)
        if all(word in text for word in words):
            result.append(song)
    return result


def titles_starting_with(songs, prefix):
    """Song titles that start with the prefix, sorted A-Z."""
    p = normalize(prefix)
    return sorted(song.title for song in songs if normalize(song.title).startswith(p))


def filter_by_genre(songs, genre):
    """Songs of one genre (capital letters are ignored)."""
    g = normalize(genre)
    return [song for song in songs if normalize(song.genre) == g]


def filter_by_year(songs, year_from, year_to):
    """Songs released from year_from to year_to (both included)."""
    return [song for song in songs if year_from <= song.year <= year_to]


def search(songs, query="", genre=None, year_from=None, year_to=None):
    """Combine text search, genre and year range. Every filter is optional."""
    result = list(songs)
    if query.strip():
        result = search_text(result, query)
    if genre:
        result = filter_by_genre(result, genre)
    if year_from is not None:
        result = [song for song in result if song.year >= year_from]
    if year_to is not None:
        result = [song for song in result if song.year <= year_to]
    return result


def genre_counts(songs):
    """Count the songs per genre, as a dictionary."""
    counts = {}
    for song in songs:
        counts[song.genre] = counts.get(song.genre, 0) + 1
    return counts


def format_results(songs):
    """One printable line per song, or a message if there are none."""
    if not songs:
        return "No songs found."
    return "\n".join(str(song) for song in songs)
