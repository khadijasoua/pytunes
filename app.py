# Owner: Everyone
# File: app.py
# Lab: The terminal interface (menus, colours, boxes, tables and bars)
#
# Description:
# The friendly face of PyTunes. It only handles what you SEE and TYPE; all the
# real work is done by the other files:
#   library.py  - the songs (dictionary, add / edit / remove)
#   player.py   - now playing, history (stack) and Up Next (queue)
#   playlist.py - playlists (doubly linked list)
#   search.py   - search and filters (strings, list comprehensions)
#   ranking.py  - top charts (heap)
#   bst.py      - songs by year (binary search tree)
#   graph.py    - artist radio (graph + BFS)
#
# Pure Python: only the standard library, no files, no installs.
#
# Run from the PyTunes project folder:
# python3 app.py


import os
import random
import re
import shutil
import sys
import time
from collections import deque

from songs_data import SONGS
from song import total_duration, average_plays, format_duration
from library import Library
from player import Player
from playlist import Playlist
from search import search, genre_counts
from ranking import top_k, top_k_for_year_range
from bst import YearBST
from graph import build_graph, radio, radio_songs, shortest_path


# =============================================================================
# 1. LOOK AND FEEL: colours, boxes, bars
# =============================================================================

# Settings the user can change in the Options screen.
SETTINGS = {
    "color": os.environ.get("PYTUNES_COLOR") == "1"
             or (sys.stdout.isatty() and "NO_COLOR" not in os.environ),
    "animations": sys.stdout.isatty(),
    "page_size": 10,
    "theme": "Green",
}

# ANSI colour codes: special characters the terminal turns into colours.
CODES = {
    "bold": "1", "dim": "2", "gray": "90",
    "red": "91", "green": "92", "yellow": "93",
    "blue": "94", "magenta": "95", "cyan": "96", "white": "97",
}
ANSI = re.compile(r"\x1b\[[0-9;]*m")

# One name per job, so the whole app can be re-coloured in one place.
ACCENT = "accent"    # borders and artist names
GOLD = "gold"        # highlights, keys and numbers
HOT = "hot"          # now playing
GOOD = "good"        # success
BAD = "bad"          # errors
MUTED = "muted"      # less important text

# Themes: a number from 0 to 255 for each job (the 256-colour palette).
# "logo" is one colour per line of the big PyTunes logo.
THEMES = {
    "Green":   dict(accent=41,  gold=191, hot=48,  good=42,  bad=203, muted=245,
                    logo=[22, 28, 34, 40, 46, 83]),
    "Neon":    dict(accent=213, gold=51,  hot=201, good=118, bad=203, muted=244,
                    logo=[54, 90, 126, 162, 198, 213]),
    "Sunset":  dict(accent=209, gold=222, hot=197, good=114, bad=196, muted=244,
                    logo=[88, 124, 160, 202, 208, 220]),
    "Ocean":   dict(accent=39,  gold=123, hot=51,  good=48,  bad=203, muted=244,
                    logo=[17, 18, 25, 32, 39, 81]),
    "Classic": dict(accent=45,  gold=221, hot=203, good=114, bad=203, muted=245,
                    logo=[45, 45, 45, 45, 45, 45]),
    "Mono":    dict(accent=252, gold=255, hot=255, good=250, bad=250, muted=243,
                    logo=[240, 243, 246, 249, 252, 255]),
}

# One colour per genre, so a genre looks the same everywhere.
GENRE_COLORS = {"pop": 213, "hip-hop": 221, "rock": 203, "r&b": 141,
                "funk": 208, "country rap": 180, "opera rock": 175}
GENRE_SPARE = [117, 150, 183, 216, 109, 222]      # for genres added by the user


def apply_theme(name):
    """Switch the whole app to another colour theme."""
    theme = THEMES[name]
    for job in ("accent", "gold", "hot", "good", "bad", "muted"):
        CODES[job] = f"38;5;{theme[job]}"
    SETTINGS["theme"] = name


def genre_style(genre):
    """The colour of a genre."""
    if SETTINGS["theme"] == "Mono":
        return MUTED
    number = GENRE_COLORS.get(genre)
    if number is None:
        number = GENRE_SPARE[sum(ord(letter) for letter in genre) % len(GENRE_SPARE)]
    return f"38;5;{number}"


apply_theme(SETTINGS["theme"])

LOGO = r"""
 ____        _____
|  _ \ _   _|_   _|   _ _ __   ___  ___
| |_) | | | | | || | | | '_ \ / _ \/ __|
|  __/| |_| | | || |_| | | | |  __/\__ \
|_|    \__, | |_| \__,_|_| |_|\___||___/
       |___/
"""

EQUALIZER = "▁▂▃▄▅▆▇█"


def paint(text, *styles):
    """Wrap text in colour codes (does nothing if colours are switched off)."""
    if not SETTINGS["color"] or not styles:
        return str(text)
    codes = ";".join(CODES.get(style, style) for style in styles)
    return f"\x1b[{codes}m{text}\x1b[0m"


def visible_len(text):
    """Length of text as the eye sees it (colour codes take no space)."""
    return len(ANSI.sub("", str(text)))


def fit(text, size):
    """Cut text to size characters, ending with an ellipsis if it was too long."""
    text = str(text)
    if len(text) <= size:
        return text
    return text[: max(size - 1, 0)] + "…"


def pad(text, size, align="left"):
    """Fill text with spaces up to size characters, so columns line up."""
    text = str(text)
    gap = max(size - visible_len(text), 0)
    if align == "right":
        return " " * gap + text
    if align == "center":
        left = gap // 2
        return " " * left + text + " " * (gap - left)
    return text + " " * gap


def screen_width():
    """How many characters fit on one line (between 64 and 90)."""
    columns = shutil.get_terminal_size((80, 24)).columns
    return max(64, min(columns, 90))


def box(lines, title="", color=ACCENT):
    """Print lines inside a rounded frame, with an optional title on top."""
    width = screen_width()
    inner = width - 4
    if title:
        label = f" {title} "
        top = (paint("╭─", color) + paint(label, "bold", color)
               + paint("─" * max(width - 3 - len(label), 0) + "╮", color))
    else:
        top = paint("╭" + "─" * (width - 2) + "╮", color)
    print(top)
    for line in lines:
        if visible_len(line) > inner:          # too long: cut it (loses colour, stays tidy)
            line = fit(ANSI.sub("", line), inner)
        print(paint("│", color) + " " + pad(line, inner) + " " + paint("│", color))
    print(paint("╰" + "─" * (width - 2) + "╯", color))


# The App puts a function here that gives the little "now playing" line.
MINI_PLAYER = {"line": None}


def heading(text):
    """A coloured divider line with a title (and the mini player under it)."""
    label = f" {text} "
    print(paint("──", ACCENT) + paint(label, "bold", GOLD)
          + paint("─" * max(screen_width() - 2 - len(label), 0), ACCENT))
    show_mini_player()


def show_mini_player():
    """One line with the song that is playing, if there is one."""
    if MINI_PLAYER["line"] is not None:
        line = MINI_PLAYER["line"]()
        if line:
            print("  " + line)


def bar(value, maximum, size, color=ACCENT):
    """A bar like ████████░░░░ showing value out of maximum."""
    filled = round(size * value / maximum) if maximum else 0
    return paint("█" * filled, color) + paint("░" * (size - filled), MUTED)


def progress_bar(position, total, size):
    """A song progress bar like ━━━━●─────────."""
    if total <= 0 or position >= total:
        return paint("━" * size, HOT)
    filled = min(size - 1, int(size * position / total))
    return (paint("━" * filled, HOT) + paint("●", "bold", "white")
            + paint("─" * (size - filled - 1), MUTED))


def equalizer(size):
    """A random row of bars that looks like a music visualiser."""
    return "".join(random.choice(EQUALIZER) for _ in range(size))


def say(kind, message):
    """Print a one-line message: ok, bad or info."""
    icons = {"ok": ("✔", GOOD), "bad": ("✖", BAD), "info": ("•", ACCENT)}
    icon, color = icons[kind]
    print("  " + paint(icon, "bold", color) + " " + message)


def clear_screen():
    """Wipe the terminal (only in a real terminal with colours on)."""
    if SETTINGS["color"] and sys.stdout.isatty():
        print("\x1b[2J\x1b[H", end="")


def ask(prompt):
    """Ask the user for text."""
    return input(paint("  " + prompt + " ▸ ", "bold", ACCENT)).strip()


def ask_int(prompt):
    """Ask for a whole number. Blank or not a number gives None."""
    text = ask(prompt)
    if text.isdigit():
        return int(text)
    if text:
        say("bad", "Please type a number.")
    return None


def parse_duration(text):
    """'3:45' -> 225 and '225' -> 225. Anything else gives None."""
    text = text.strip()
    if ":" in text:
        minutes, _, seconds = text.partition(":")
        if minutes.isdigit() and seconds.isdigit():
            return int(minutes) * 60 + int(seconds)
        return None
    return int(text) if text.isdigit() else None


def pause():
    """Wait until the user presses Enter, so a result can be read."""
    input(paint("  Press Enter to continue ", MUTED))


# How the song list can be sorted: name -> (what to sort by, biggest first?)
SORTS = {
    "1": ("Number", lambda s: s.song_id, False),
    "2": ("Title A-Z", lambda s: s.title.lower(), False),
    "3": ("Artist A-Z", lambda s: s.artist.lower(), False),
    "4": ("Newest first", lambda s: s.year, True),
    "5": ("Oldest first", lambda s: s.year, False),
    "6": ("Most played", lambda s: s.plays, True),
    "7": ("Shortest", lambda s: s.duration, False),
    "8": ("Longest", lambda s: s.duration, True),
}

# The main menu: one line per feature, in the order of the lessons.
# (key, name, what it does, the method that runs it)
MENU_ITEMS = [
    ("1", "Browse songs", "see the whole library", "all_songs"),
    ("2", "Find a song", "search by title or artist", "search_screen"),
    ("3", "Playlists", "make and play your own lists", "playlists_screen"),
    ("4", "Up Next", "what plays next, and what played before", "now_playing_screen"),
    ("5", "Timeline", "songs by year or decade", "timeline_screen"),
    ("6", "Top charts", "the most played songs", "charts_screen"),
    ("7", "Artist radio", "discover artists and how they connect", "artist_radio"),
    ("8", "Manage songs", "add, edit or remove a song", "manage_screen"),
]
# Screens that print a result and return at once, so we wait for Enter afterwards.
NEEDS_PAUSE = {"stats_screen", "help_screen", "add_song_screen", "edit_song_screen",
               "remove_song_screen", "mixes_screen", "artist_radio", "manage_screen"}
# Shown under the menu: L, H and 0. The other letters work too, but stay out of the way.
EXTRA_KEYS = [("L", "Live player", "live_screen"), ("H", "Help", "help_screen"),
              ("0", "Quit", None),
              ("G", "Genres", "genre_screen"), ("M", "Quick mixes", "mixes_screen"),
              ("F", "Favourites", "favorites_screen"), ("S", "Stats", "stats_screen"),
              ("O", "Options", "options_screen")]
SHOWN_KEYS = ("L", "H", "0")


# =============================================================================
# 2. THE APP
# =============================================================================

class App:
    """Holds every part of PyTunes and one method per screen."""

    def __init__(self):
        """Load the songs and set up the player, the playlists and the artist graph."""
        self.library = Library()                  # L03: dictionary of songs
        self.library.load_songs(SONGS)
        self.player = Player()                    # L06: stack + queue
        self.graph = build_graph(SONGS)           # L08: artist graph
        self.playlists = {"Road Trip": Playlist("Road Trip")}   # L05: linked lists
        self.active = "Road Trip"
        for song_id in (1, 11, 22, 26, 20):
            self.playlists["Road Trip"].add(self.library.get_song(song_id))
        self.session_plays = 0
        self.favorites = set()                    # ids of the songs marked with a heart
        self.pos = 0.0                            # seconds played of the current song
        self.paused = False
        self.tick_time = time.time()
        MINI_PLAYER["line"] = self.mini_line

    # ------------------------------------------------------------------
    # the song clock: keeps track of how far into the song we are
    # ------------------------------------------------------------------

    def start_clock(self):
        """Start the song clock from 0:00."""
        self.pos = 0.0
        self.paused = False
        self.tick_time = time.time()

    def tick(self):
        """Move the clock forward. When a song ends, the next one in Up Next starts."""
        now = time.time()
        song = self.player.now_playing
        if song is None or self.paused:
            self.tick_time = now
            return
        self.pos += now - self.tick_time
        self.tick_time = now
        while self.pos >= song.duration and self.player.up_next:
            self.pos -= song.duration
            song = self.player.play_from_queue()
            self.session_plays += 1
        if self.pos > song.duration:
            self.pos = float(song.duration)

    def fill_queue(self, count=5):
        """Put some random songs in Up Next (handy when the queue is empty)."""
        now = self.player.now_playing
        pool = [song for song in self.library.songs.values() if song is not now]
        chosen = random.sample(pool, min(count, len(pool)))
        for song in chosen:
            self.player.enqueue(song)
        return len(chosen)

    def next_song(self):
        """Play the next song from Up Next. Returns it, or None if the queue is empty."""
        song = self.player.play_from_queue()
        if song:
            self.session_plays += 1
            self.start_clock()
        return song

    def previous_song(self):
        """Go back to the previous song. Returns it, or None if there is none."""
        song = self.player.go_back()
        if song:
            self.start_clock()
        return song

    def progress_line(self, size=34):
        """One line like 0:42  ━━━●──────  3:45."""
        self.tick()
        song = self.player.now_playing
        position = int(self.pos)
        return (paint(format_duration(position), MUTED) + "  "
                + progress_bar(position, song.duration, size) + "  "
                + paint(format_duration(song.duration), MUTED))

    def mini_line(self):
        """The little line shown under every heading while a song is playing."""
        song = self.player.now_playing
        if song is None:
            return ""
        icon = "❚❚" if self.paused else "▶"
        text = fit(f"{song.title} - {song.artist}", 34)
        return paint(icon, "bold", HOT) + " " + paint(text, "bold", "white") + "  " + self.progress_line(18)

    # ------------------------------------------------------------------
    # small helpers used by many screens
    # ------------------------------------------------------------------

    def songs(self):
        """All songs of the library, ordered by id."""
        return self.library.all_songs()

    def genres(self):
        """Genres with their number of songs, biggest first."""
        counts = genre_counts(self.songs())
        return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))

    def song_card(self, song):
        """The lines that describe one song."""
        heart = "  " + paint("♥", "bold", HOT) if song.song_id in self.favorites else ""
        return [
            paint(song.title, "bold", "white") + heart,
            paint(song.artist, ACCENT),
            paint(song.genre, genre_style(song.genre))
            + paint(f"  ·  {song.year}  ·  {format_duration(song.duration)}"
                    f"  ·  {song.plays} plays", MUTED),
        ]

    def song_table(self, songs):
        """Return the lines of a neat table for a list of songs."""
        inner = screen_width() - 4
        show_genre = inner >= 78
        genre_w = 11 if show_genre else 0
        columns = 9 if show_genre else 8
        flex = inner - (1 + 1 + 3 + 4 + 5 + 5 + genre_w) - (columns - 1)
        title_w = int(flex * 0.56)
        artist_w = flex - title_w

        head = [pad("", 1), pad("", 1), pad("#", 3, "right"), pad("TITLE", title_w), pad("ARTIST", artist_w),
                pad("YEAR", 4), pad("TIME", 5, "right"), pad("PLAYS", 5, "right")]
        if show_genre:
            head.append(pad("GENRE", genre_w))
        lines = [paint(" ".join(head), "bold", MUTED), paint("─" * inner, MUTED)]

        queued = {song.song_id for song in self.player.up_next}
        for song in songs:
            if song is self.player.now_playing:
                marker = paint("▶", "bold", HOT)
            elif song.song_id in queued:
                marker = paint("♪", GOLD)
            else:
                marker = " "
            heart = paint("♥", HOT) if song.song_id in self.favorites else " "
            cells = [marker, heart,
                     paint(pad(song.song_id, 3, "right"), MUTED),
                     paint(pad(fit(song.title, title_w), title_w), "bold", "white"),
                     paint(pad(fit(song.artist, artist_w), artist_w), ACCENT),
                     paint(pad(song.year, 4), GOLD),
                     paint(pad(format_duration(song.duration), 5, "right"), MUTED),
                     paint(pad(song.plays, 5, "right"), GOOD)]
            if show_genre:
                cells.append(paint(pad(fit(song.genre, genre_w), genre_w), genre_style(song.genre)))
            lines.append(" ".join(cells))
        return lines

    def play(self, song):
        """Play a song and show the Now Playing card."""
        self.player.play(song)
        self.session_plays += 1
        self.start_clock()
        self.play_animation()
        self.show_now_playing_card()

    def play_animation(self):
        """A short equalizer animation when a song starts (only in a real terminal)."""
        if not (SETTINGS["animations"] and sys.stdout.isatty()):
            return
        for _ in range(16):
            sys.stdout.write("\r  " + paint("▶ ", "bold", HOT) + paint(equalizer(32), ACCENT))
            sys.stdout.flush()
            time.sleep(0.045)
        sys.stdout.write("\r" + " " * 50 + "\r")

    def show_now_playing_card(self):
        """Show the song that is playing, its progress and the size of Up Next."""
        song = self.player.now_playing
        if song is None:
            box(["Nothing is playing yet.", paint("Pick a song from the menu!", MUTED)],
                title="♪ Now Playing", color=HOT)
            return
        lines = self.song_card(song)
        lines.append("")
        lines.append(paint("❚❚ " if self.paused else "▶  ", "bold", HOT) + paint(equalizer(36), ACCENT))
        lines.append(self.progress_line(34))
        queue_total = total_duration(list(self.player.up_next))
        footer = f"Up Next: {len(self.player.up_next)} songs ({format_duration(queue_total)})"
        lines.append(paint(footer, MUTED))
        box(lines, title="♪ Now Playing", color=HOT)

    def pick_song(self, prompt="Song number or search words (Enter = cancel)"):
        """Let the user choose one song by number OR by typing part of its name."""
        while True:
            text = ask(prompt)
            if not text:
                return None
            if text.isdigit():
                song = self.library.get_song(int(text))
                if song:
                    return song
                say("bad", f"There is no song number {text}.")
                continue
            found = search(self.songs(), text)
            if not found:
                say("bad", "No song matches that. Try fewer words.")
            elif len(found) == 1:
                return found[0]
            else:
                box(self.song_table(found[:8]), title=f"{len(found)} matches - type a number")

    def choose_genre(self, allow_any=True, allow_new=False):
        """Show the genres as a menu. Returns the genre text, '' for any, or None to cancel."""
        genres = self.genres()
        biggest = genres[0][1]
        lines = []
        if allow_any:
            lines.append(paint(" 0 ", "bold", GOLD) + "Any genre")
        for number, (genre, count) in enumerate(genres, start=1):
            lines.append(paint(pad(number, 2, "right") + " ", "bold", GOLD)
                         + paint(pad(genre, 13), genre_style(genre))
                         + bar(count, biggest, 14, genre_style(genre)) + paint(f" {count}", MUTED))
        if allow_new:
            lines.append(paint(" N ", "bold", GOLD) + "Type a new genre")
        box(lines, title="Genres")
        while True:
            text = ask("Genre number" + (" (Enter = cancel)" if not allow_new else ""))
            if not text:
                return None
            if allow_any and text == "0":
                return ""
            if allow_new and text.lower() == "n":
                return ask("New genre name").lower() or None
            if text.isdigit() and 1 <= int(text) <= len(genres):
                return genres[int(text) - 1][0]
            say("bad", "Please choose a number from the list.")

    def choose_decade(self):
        """Show the decades as a menu. Returns the first year of the decade, or None."""
        years = [song.year for song in self.songs()]
        if not years:
            return None
        decades = list(range(min(years) // 10 * 10, max(years) // 10 * 10 + 10, 10))
        counts = {d: len([y for y in years if d <= y <= d + 9]) for d in decades}
        biggest = max(counts.values())
        lines = [paint(pad(number, 2, "right") + " ", "bold", GOLD)
                 + pad(f"{d}s", 7) + bar(counts[d], biggest, 16) + paint(f" {counts[d]}", MUTED)
                 for number, d in enumerate(decades, start=1)]
        box(lines, title="Decades")
        while True:
            text = ask("Decade number (Enter = cancel)")
            if not text:
                return None
            if text.isdigit() and 1 <= int(text) <= len(decades):
                return decades[int(text) - 1]
            say("bad", "Please choose a number from the list.")

    def song_actions(self, song):
        """Ask what to do with one song."""
        while True:
            box(self.song_card(song), title="Song")
            print("  " + paint("1", "bold", GOLD) + " Play now    "
                  + paint("2", "bold", GOLD) + " Add to Up Next    "
                  + paint("3", "bold", GOLD) + " Add to playlist    "
                  + paint("4", "bold", GOLD) + " Radio    "
                  + paint("5", "bold", GOLD) + " ♥ Favourite    "
                  + paint("0", "bold", GOLD) + " Back")
            choice = ask("Choose")
            if choice in ("", "0"):
                return
            if choice == "1":
                self.play(song)
            elif choice == "2":
                self.player.enqueue(song)
                say("ok", f"Added to Up Next: {song.title}")
            elif choice == "3":
                self.playlists[self.active].add(song)
                say("ok", f"Added to the playlist \"{self.active}\".")
            elif choice == "4":
                self.artist_radio(song.artist)
            elif choice == "5":
                if song.song_id in self.favorites:
                    self.favorites.discard(song.song_id)
                    say("ok", "Removed from your favourites.")
                else:
                    self.favorites.add(song.song_id)
                    say("ok", "Added to your favourites ♥")
            else:
                say("bad", "Please choose 1, 2, 3, 4, 5 or 0.")

    def browse(self, songs, title):
        """A paged song list. Type a song number to open it."""
        sort_name, sort_key, newest = "Number", SORTS["1"][1], False
        page = 0
        while True:
            ordered = sorted(songs, key=sort_key, reverse=newest)
            size = SETTINGS["page_size"]
            pages = max(1, -(-len(ordered) // size))
            page = max(0, min(page, pages - 1))
            shown = ordered[page * size:(page + 1) * size]
            show_mini_player()
            box(self.song_table(shown) if shown else ["No songs here."],
                title=f"{title}  ·  {len(ordered)} songs  ·  page {page + 1}/{pages}  ·  {sort_name}")
            hint = ["song number = open it", "s = sort", "b = back"]
            if pages > 1:
                hint = ["Enter / n = next page", "p = previous page"] + hint
            print("  " + paint("   ".join(hint), MUTED))
            command = ask("Choose").lower()
            if command in ("b", "0") or (command == "" and page >= pages - 1):
                return
            if command in ("", "n"):
                page += 1
            elif command == "p":
                page -= 1
            elif command == "s":
                lines = [paint(f" {key} ", "bold", GOLD) + name for key, (name, _, _) in SORTS.items()]
                box(lines, title="Sort by")
                choice = ask("Sort number")
                if choice in SORTS:
                    sort_name, sort_key, newest = SORTS[choice]
                    page = 0
            elif command.isdigit():
                song = self.library.get_song(int(command))
                if song:
                    self.song_actions(song)
                else:
                    say("bad", f"There is no song number {command}.")
            else:
                say("bad", "I didn't get that. Type a song number, n, p, s or b.")

    # ------------------------------------------------------------------
    # BROWSE
    # ------------------------------------------------------------------

    def all_songs(self):
        """Screen: browse the whole library."""
        self.browse(self.songs(), "All songs")

    def favorites_screen(self):
        """Screen: the songs marked with a heart."""
        liked = [song for song in self.songs() if song.song_id in self.favorites]
        if not liked:
            say("info", "No favourites yet. Open any song and choose 5 ♥ Favourite.")
            pause()
            return
        self.browse(liked, "♥ Favourites")

    def search_screen(self):                      # L04: strings and comprehensions
        """Screen: find songs by words, with optional genre and year filters."""
        heading("Find a song")
        print("  " + paint("Leave anything empty to skip it.", MUTED))
        query = ask("Words in the title or artist")
        genre, year_from, year_to = "", None, None
        if ask("Add filters (genre, years)? (y/N)").lower() == "y":
            genre = self.choose_genre(allow_any=True) if ask("Pick a genre? (y/N)").lower() == "y" else ""
            year_from = ask_int("From year (Enter = any)")
            year_to = ask_int("To year (Enter = any)")
        found = search(self.songs(), query, genre or None, year_from, year_to)
        if not found:
            say("bad", "No songs found. Try fewer filters.")
            return
        self.browse(found, "Search results")

    def genre_screen(self):
        """Screen: browse songs by genre."""
        heading("Browse by genre")
        genre = self.choose_genre(allow_any=False)
        if genre:
            self.browse([s for s in self.songs() if s.genre == genre], f"Genre: {genre}")

    # ------------------------------------------------------------------
    # PLAY
    # ------------------------------------------------------------------

    def now_playing_screen(self):                 # L06: stack and queue
        """Screen: the song playing, Up Next (queue) and history (stack)."""
        while True:
            self.show_now_playing_card()
            queue = list(self.player.up_next)
            if queue:
                lines = [paint(f"{number:>2}. ", GOLD) + paint(fit(song.title, 30), "bold", "white")
                         + paint(" - " + fit(song.artist, 22), ACCENT)
                         + paint("  " + format_duration(song.duration), MUTED)
                         for number, song in enumerate(queue[:8], start=1)]
                if len(queue) > 8:
                    lines.append(paint(f"... and {len(queue) - 8} more", MUTED))
            else:
                lines = [paint("Empty. Add songs with Quick mixes or Artist radio.", MUTED)]
            box(lines, title=f"Up Next ({len(queue)})")
            if self.player.history:
                last = self.player.history[-1]
                print("  " + paint(f"Played before: {last.title} - {last.artist}"
                                   f"  (+{len(self.player.history) - 1} earlier)", MUTED))
            print("  " + paint("N", "bold", GOLD) + " Next song    "
                  + paint("P", "bold", GOLD) + " Previous    "
                  + paint("A", "bold", GOLD) + " Add a song    "
                  + paint("S", "bold", GOLD) + " Shuffle queue    "
                  + paint("C", "bold", GOLD) + " Clear queue    "
                  + paint("B", "bold", GOLD) + " Back")
            choice = ask("Choose").lower()
            if choice in ("b", "0", ""):
                return
            if choice == "n":
                song = self.next_song()
                if song is None:
                    say("bad", "Up Next is empty. Press A to add a song, or use Quick mixes.")
                else:
                    self.play_animation()
            elif choice == "p":
                song = self.previous_song()
                if song is None:
                    say("bad", "There is no previous song.")
            elif choice == "a":
                song = self.pick_song()
                if song:
                    self.player.enqueue(song)
                    say("ok", f"Added to Up Next: {song.title}")
            elif choice == "s":
                shuffled = list(self.player.up_next)
                random.shuffle(shuffled)
                self.player.up_next = deque(shuffled)
                say("ok", "Up Next shuffled.")
            elif choice == "c":
                self.player.up_next.clear()
                say("ok", "Up Next cleared.")
            else:
                say("bad", "Please choose N, P, A, S, C or B.")

    # ------------------------------------------------------------------
    # LIVE PLAYER: a player that plays for real, song after song
    # ------------------------------------------------------------------

    def read_key(self, timeout):
        """Wait up to timeout seconds for one key press. Gives the key, or None."""
        if os.name == "nt":
            import msvcrt
            end = time.time() + timeout
            while time.time() < end:
                if msvcrt.kbhit():
                    return msvcrt.getwch()
                time.sleep(0.03)
            return None
        import select
        ready, _, _ = select.select([sys.stdin], [], [], timeout)
        if ready:
            return os.read(sys.stdin.fileno(), 1).decode("utf-8", "ignore")
        return None

    def status_text(self, song):
        """A one-word status: Playing, Paused or Finished."""
        if self.pos >= song.duration and not self.player.up_next:
            return paint("■  Finished", "bold", MUTED)
        if self.paused:
            return paint("❚❚  Paused", "bold", GOLD)
        return paint("▶  Playing", "bold", HOT)

    def live_frame(self, interactive):
        """Draw the live player once."""
        self.tick()
        song = self.player.now_playing
        width = screen_width() - 4
        wave = ("▁" * width) if self.paused else equalizer(width)
        lines = self.song_card(song)
        lines += ["", paint(wave, ACCENT), "",
                  self.progress_line(max(20, width - 14)), "",
                  self.status_text(song)]
        box(lines, title="♪ Live player", color=HOT)
        queue = list(self.player.up_next)
        rows = [paint(f"{n}. ", GOLD) + paint(fit(s.title, 30), "bold", "white")
                + paint(" - " + fit(s.artist, 22), ACCENT) for n, s in enumerate(queue[:3], start=1)]
        if len(queue) > 3:
            rows.append(paint(f"... and {len(queue) - 3} more", MUTED))
        box(rows or [paint("Up Next is empty. When this song ends, the music stops.", MUTED)],
            title=f"Up Next ({len(queue)})")
        keys = [("SPACE", "pause"), ("N", "next"), ("P", "previous"), ("F", "+15 sec"),
                ("L", "♥ like"), ("A", "add 5 songs"), ("B", "back")]
        if not interactive:
            keys[0] = ("T", "pause")
        print("  " + "   ".join(paint(key, "bold", GOLD) + " " + label for key, label in keys))

    def live_command(self, key):
        """Do what a key says. Returns False when the user wants to leave."""
        song = self.player.now_playing
        if key in ("b", "q", "\x1b", "\x03"):
            return False
        if key in (" ", "t"):
            self.tick()
            self.paused = not self.paused
            self.tick_time = time.time()
        elif key == "n":
            if not self.player.up_next:
                self.fill_queue(5)                  # N always does something
            if self.next_song() is None:
                self.pos = float(song.duration)
        elif key == "a":
            self.fill_queue(5)
        elif key == "p":
            if self.pos > 5 or not self.player.history:
                self.start_clock()                  # like a real player: restart the song first
            else:
                self.previous_song()
        elif key == "f":
            self.tick()
            self.pos = min(self.pos + 15, float(song.duration))
            self.tick()
        elif key == "l":
            self.favorites.symmetric_difference_update({song.song_id})
        return True

    def live_screen(self):
        """Screen: a live player that plays song after song until you press B."""
        if self.player.now_playing is None:
            print("  " + paint("Nothing is playing yet.", MUTED))
            song = self.pick_song("Pick a song to start (number or name, Enter = cancel)")
            if song is None:
                return
            self.player.play(song)
            self.session_plays += 1
            self.start_clock()
        if not self.player.up_next:                   # never start with an empty queue
            self.fill_queue(5)
        if not (sys.stdin.isatty() and sys.stdout.isatty()):
            # No live keyboard (for example when the input is piped): one frame per command
            while True:
                self.live_frame(interactive=False)
                key = ask("Key (N, P, T, F, L, A or B)").lower()[:1] or "b"
                if not self.live_command(key):
                    return
        import termios
        import tty
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd)
            print("\x1b[2J\x1b[?25l", end="")            # clear the screen, hide the cursor
            while True:
                print("\x1b[H", end="")                   # go to the top-left corner
                self.live_frame(interactive=True)
                print("\x1b[J", end="", flush=True)       # wipe anything left below
                key = self.read_key(0.25)
                if key is not None and not self.live_command(key.lower()):
                    break
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
            print("\x1b[?25h", end="")                    # show the cursor again

    def playlists_screen(self):                   # L05: doubly linked list
        """Screen: all playlists. Choose one to open or create a new one."""
        while True:
            heading("Playlists")
            lines = [paint(f"{number} ", "bold", GOLD) + pad(name, 16)
                     + paint(f"{playlist.size} songs", MUTED)
                     + ("   " + paint("◀ active", GOOD) if name == self.active else "")
                     for number, (name, playlist) in enumerate(self.playlists.items(), start=1)]
            box(lines, title="Your playlists")
            print("  " + paint("number = open it", MUTED) + "   " + paint("N", "bold", GOLD)
                  + paint(" = new playlist", MUTED) + "   " + paint("B", "bold", GOLD)
                  + paint(" = back", MUTED))
            choice = ask("Choose").lower()
            names = list(self.playlists)
            if choice in ("b", "0", ""):
                return
            if choice == "n":
                name = ask("Name of the new playlist")
                if not name:
                    continue
                if name in self.playlists:
                    say("bad", "You already have a playlist with that name.")
                else:
                    self.playlists[name] = Playlist(name)
                    self.active = name
                    say("ok", f"Created \"{name}\" and made it active.")
            elif choice.isdigit() and 1 <= int(choice) <= len(names):
                self.active = names[int(choice) - 1]
                self.playlist_screen(self.playlists[self.active])
            else:
                say("bad", "Please choose a number from the list, N or B.")

    def playlist_screen(self, playlist):
        """Screen: one playlist (a doubly linked list): play, next, previous, add, remove."""
        while True:
            songs = playlist.to_list()
            current = playlist.current_song()
            lines = []
            for number, song in enumerate(songs, start=1):
                marker = paint("▶", "bold", HOT) if song is current else " "
                lines.append(marker + " " + paint(f"{number:>2}. ", GOLD)
                             + paint(pad(fit(song.title, 28), 28), "bold", "white")
                             + paint(pad(fit(song.artist, 20), 20), ACCENT)
                             + paint(format_duration(song.duration), MUTED))
            if not lines:
                lines = [paint("This playlist is empty.", MUTED)]
            total = format_duration(total_duration(songs))
            box(lines, title=f"{playlist.name}  ·  {len(songs)} songs  ·  {total}")
            print("  " + "   ".join(paint(k, "bold", GOLD) + " " + v for k, v in [
                ("1", "Play current"), ("2", "Next"), ("3", "Previous"),
                ("4", "Add song"), ("5", "Remove song"), ("6", "Queue all"), ("0", "Back")]))
            choice = ask("Choose")
            if choice in ("0", "b", ""):
                return
            if choice in ("1", "2", "3"):
                if choice == "1":
                    song = playlist.current_song()
                elif choice == "2":
                    song = playlist.play_next()
                else:
                    song = playlist.play_previous()
                if song is None:
                    say("bad", "There is nothing there (empty playlist, or you reached an end).")
                else:
                    self.play(song)
            elif choice == "4":
                song = self.pick_song()
                if song:
                    playlist.add(song)
                    say("ok", f"Added: {song.title}")
            elif choice == "5":
                song = self.pick_song("Song to remove (number or words)")
                if song:
                    if playlist.remove(song.song_id):
                        say("ok", f"Removed: {song.title}")
                    else:
                        say("bad", "That song is not in this playlist.")
            elif choice == "6":
                for song in songs:
                    self.player.enqueue(song)
                say("ok", f"Added {len(songs)} songs to Up Next.")
            else:
                say("bad", "Please choose a number from the list.")

    def start_queue(self, label, songs):
        """Add songs to Up Next and offer to start playing right away."""
        if not songs:
            say("bad", "No songs to add.")
            return
        for song in songs:
            self.player.enqueue(song)
        say("ok", f"{label}: added {len(songs)} songs to Up Next "
                  f"({format_duration(total_duration(songs))}).")
        if ask("Start playing now? (Y/n)").lower() != "n":
            if self.next_song():
                self.play_animation()
                self.show_now_playing_card()

    def mixes_screen(self):
        """Screen: ready-made mixes that fill Up Next."""
        heading("Quick mixes")
        box([
            paint("1 ", "bold", GOLD) + "Genre mix        " + paint("a shuffled queue of one genre", MUTED),
            paint("2 ", "bold", GOLD) + "Decade mix       " + paint("hits from the 80s, 90s, 2000s ...", MUTED),
            paint("3 ", "bold", GOLD) + "Top hits mix     " + paint("the most played songs", MUTED),
            paint("4 ", "bold", GOLD) + "Surprise me      " + paint("one random song, right now", MUTED),
            paint("5 ", "bold", GOLD) + "Long songs mix   " + paint("songs over 4 minutes", MUTED),
            paint("6 ", "bold", GOLD) + "Short and sweet  " + paint("songs under 3 minutes", MUTED),
        ], title="Pick a mix")
        choice = ask("Choose (Enter = back)")
        songs = self.songs()
        if choice == "1":
            genre = self.choose_genre(allow_any=False)
            if genre:
                picked = [s for s in songs if s.genre == genre]
                random.shuffle(picked)
                self.start_queue(f"{genre} mix", picked)
        elif choice == "2":
            decade = self.choose_decade()
            if decade:
                picked = [s for s in songs if decade <= s.year <= decade + 9]
                random.shuffle(picked)
                self.start_queue(f"{decade}s mix", picked)
        elif choice == "3":
            self.start_queue("Top hits", top_k(songs, 10))
        elif choice == "4":
            self.play(random.choice(songs))
        elif choice == "5":
            self.start_queue("Long songs", sorted([s for s in songs if s.duration >= 240],
                                                  key=lambda s: -s.duration))
        elif choice == "6":
            self.start_queue("Short and sweet", sorted([s for s in songs if s.duration < 180],
                                                       key=lambda s: s.duration))

    # ------------------------------------------------------------------
    # DISCOVER
    # ------------------------------------------------------------------

    def artist_radio(self, artist=None):          # L08: graph + BFS
        """Screen: artists close to an artist (BFS), their songs, and how two artists connect."""
        if artist is None:
            heading("Artist radio")
            names = sorted(self.graph)
            rows = []
            for i in range(0, len(names), 3):
                row = ""
                for j, name in enumerate(names[i:i + 3]):
                    row += paint(pad(i + j + 1, 2, "right") + " ", "bold", GOLD) + pad(fit(name, 19), 20)
                rows.append(row)
            box(rows, title="Pick an artist")
            text = ask("Artist number or name (Enter = cancel)")
            if not text:
                return
            if text.isdigit() and 1 <= int(text) <= len(names):
                artist = names[int(text) - 1]
            else:
                artist = next((n for n in names if n.lower() == text.lower()), None)
                if artist is None:
                    matches = [n for n in names if text.lower() in n.lower()]
                    artist = matches[0] if len(matches) == 1 else None
            if artist is None:
                say("bad", "I don't know that artist.")
                return
        if artist not in self.graph:
            say("info", f"{artist} is not in the artist graph yet.")
            return
        nearby = radio(self.graph, artist)
        ring1 = [name for name in nearby if name in self.graph[artist]]
        ring2 = [name for name in nearby if name not in ring1]
        box([
            paint("Ring 1  ", "bold", GOLD) + paint("worked with them directly", MUTED),
            "   " + (", ".join(ring1) or "nobody"),
            paint("Ring 2  ", "bold", GOLD) + paint("friends of friends", MUTED),
            "   " + (", ".join(ring2) or "nobody"),
        ], title=f"Radio: {artist}")
        picked = radio_songs(SONGS, nearby + [artist])
        found = [self.library.get_song(d["song_id"]) for d in picked]
        found = [song for song in found if song is not None]
        if not found:
            say("info", "No songs to play for this artist.")
            return
        box(self.song_table(found[:12]), title=f"{len(found)} songs in this radio")
        if len(found) > 12:
            print("  " + paint(f"... and {len(found) - 12} more", MUTED))
        other = ask("How are they connected to another artist? Name (Enter = skip)")
        if other:
            self.show_connection(artist, other)
        if ask("Add all to Up Next? (Y/n)").lower() != "n":
            self.start_queue(f"{artist} radio", found)

    def show_connection(self, artist, other):
        """Show the shortest chain of artists between two artists (BFS)."""
        names = sorted(self.graph)
        goal = next((n for n in names if n.lower() == other.lower()), None)
        if goal is None:
            matches = [n for n in names if other.lower() in n.lower()]
            goal = matches[0] if len(matches) == 1 else None
        if goal is None:
            say("bad", "I don't know that artist.")
            return
        path = shortest_path(self.graph, artist, goal)
        if path is None:
            say("info", f"{artist} and {goal} are not connected at all.")
            return
        lines = []
        for index, name in enumerate(path):
            lines.append(paint("●", "bold", HOT) + " " + paint(name, "bold", "white"))
            if index < len(path) - 1:
                nxt = path[index + 1]
                shared = next((d for d in SONGS
                               if name in [d["artist"]] + d["featured"]
                               and nxt in [d["artist"]] + d["featured"]), None)
                via = f"{shared['title']} ({shared['year']})" if shared else ""
                lines.append(paint("│", ACCENT) + "  " + paint("via " + via, MUTED))
        hops = len(path) - 1
        box(lines, title=f"{artist} → {goal}  ·  {hops} step{'s' if hops != 1 else ''}")

    def charts_screen(self):                      # L07: heap
        """Screen: the most-played songs, found with a heap."""
        heading("Top charts")
        box([
            paint("1 ", "bold", GOLD) + "All time",
            paint("2 ", "bold", GOLD) + "By genre",
            paint("3 ", "bold", GOLD) + "By decade",
            paint("4 ", "bold", GOLD) + "Between two years",
        ], title="Which chart?")
        choice = ask("Choose (Enter = back)")
        songs = self.songs()
        k = 10
        if choice == "1":
            best, label = top_k(songs, k), "All time"
        elif choice == "2":
            genre = self.choose_genre(allow_any=False)
            if not genre:
                return
            best = top_k([s for s in songs if s.genre == genre], k)
            label = f"Genre: {genre}"
        elif choice == "3":
            decade = self.choose_decade()
            if decade is None:
                return
            best, label = top_k_for_year_range(songs, decade, decade + 9, k), f"The {decade}s"
        elif choice == "4":
            year_from, year_to = ask_int("From year"), ask_int("To year")
            if year_from is None or year_to is None:
                say("bad", "Please give both years.")
                return
            best = top_k_for_year_range(songs, year_from, year_to, k)
            label = f"{year_from} to {year_to}"
        else:
            return
        if not best:
            say("bad", "No songs found for that chart.")
            return
        inner = screen_width() - 4
        title_w = max(inner - 3 - 16 - 5 - 14 - 4, 12)
        medals = {1: GOLD, 2: "white", 3: HOT}
        lines = []
        for rank, song in enumerate(best, start=1):
            lines.append(paint(pad(rank, 2, "right"), "bold", medals.get(rank, MUTED)) + " "
                         + paint(pad(fit(song.title, title_w), title_w), "bold", "white") + " "
                         + paint(pad(fit(song.artist, 16), 16), ACCENT) + " "
                         + bar(song.plays, best[0].plays, 12) + " "
                         + paint(pad(song.plays, 4, "right"), GOOD))
        box(lines, title=f"Top {len(best)}  ·  {label}")
        song = self.pick_song("Song number to open (Enter = back)")
        if song:
            self.song_actions(song)

    def timeline_screen(self):                    # L07: binary search tree
        """Screen: songs by decade, year or range of years, found with a binary search tree."""
        tree = YearBST()
        for song in self.songs():
            tree.insert(song)
        if tree.root is None:
            say("info", "The library is empty.")
            return
        heading("Timeline by year")
        first = tree.min_year() // 10 * 10
        decades = list(range(first, tree.max_year() + 1, 10))
        counts = {d: len(tree.range(d, d + 9)) for d in decades}
        biggest = max(counts.values())
        lines = [paint(f"{number} ", "bold", GOLD) + pad(f"{d}s", 7) + bar(counts[d], biggest, 20)
                 + paint(f" {counts[d]} songs", MUTED)
                 for number, d in enumerate(decades, start=1)]
        box(lines, title=f"{tree.min_year()} to {tree.max_year()}")
        print("  " + paint("number = open a decade   or type a year / two years like 2009-2013", MUTED))
        text = ask("Choose (Enter = back)").replace(" ", "")
        if not text:
            return
        if text.isdigit() and 1 <= int(text) <= len(decades):
            d = decades[int(text) - 1]
            self.browse(tree.range(d, d + 9), f"The {d}s")
        elif text.isdigit():
            self.browse(tree.search(int(text)), f"Songs from {text}")
        elif re.fullmatch(r"\d{4}-\d{4}", text):
            low, high = (int(part) for part in text.split("-"))
            self.browse(tree.range(low, high), f"Songs from {low} to {high}")
        else:
            say("bad", "Type a number from the list, a year, or two years like 2009-2013.")

    # ------------------------------------------------------------------
    # MANAGE
    # ------------------------------------------------------------------

    def manage_screen(self):                      # L03: dictionary (create, update, delete)
        """Screen: choose to add, edit or remove a song."""
        heading("Manage songs")
        box([paint("1 ", "bold", GOLD) + "Add a song",
             paint("2 ", "bold", GOLD) + "Edit a song",
             paint("3 ", "bold", GOLD) + "Remove a song"], title="Your library")
        choice = ask("Choose (Enter = back)")
        if choice == "1":
            self.add_song_screen()
        elif choice == "2":
            self.edit_song_screen()
        elif choice == "3":
            self.remove_song_screen()

    def add_song_screen(self):                    # L03: create
        """Screen: add a new song."""
        heading("Add a song")
        title = ask("Title")
        artist = ask("Artist")
        genre = self.choose_genre(allow_any=False, allow_new=True)
        year = ask_int("Year")
        duration = parse_duration(ask("Length (like 3:45)"))
        song, errors = self.library.add_song(title, artist, genre or "", year, duration)
        if errors:
            for error in errors:
                say("bad", error)
        else:
            say("ok", "Added to your library:")
            box(self.song_card(song), title=f"Song #{song.song_id}")

    def edit_song_screen(self):                   # L03: update
        """Screen: change a song."""
        heading("Edit a song")
        song = self.pick_song()
        if song is None:
            return
        box(self.song_card(song), title="Editing")
        print("  " + "   ".join(paint(k, "bold", GOLD) + " " + v for k, v in [
            ("1", "Title"), ("2", "Artist"), ("3", "Genre"), ("4", "Year"), ("5", "Length")]))
        choice = ask("What do you want to change? (Enter = cancel)")
        changes = {}
        if choice == "1":
            changes["title"] = ask("New title")
        elif choice == "2":
            changes["artist"] = ask("New artist")
        elif choice == "3":
            changes["genre"] = self.choose_genre(allow_any=False, allow_new=True) or ""
        elif choice == "4":
            changes["year"] = ask_int("New year")
        elif choice == "5":
            changes["duration"] = parse_duration(ask("New length (like 3:45)"))
        else:
            return
        updated, errors = self.library.update_song(song.song_id, **changes)
        if errors:
            for error in errors:
                say("bad", error)
        else:
            say("ok", "Saved:")
            box(self.song_card(updated), title="Updated")

    def remove_song_screen(self):                 # L03: delete
        """Screen: remove a song."""
        heading("Remove a song")
        song = self.pick_song()
        if song is None:
            return
        box(self.song_card(song), title="Remove this song?", color=BAD)
        if ask("Type yes to remove it").lower() != "yes":
            say("info", "Nothing was removed.")
            return
        self.library.remove_song(song.song_id)
        for playlist in self.playlists.values():
            while playlist.remove(song.song_id):
                pass
        self.player.up_next = deque(s for s in self.player.up_next if s.song_id != song.song_id)
        self.player.history = [s for s in self.player.history if s.song_id != song.song_id]
        if self.player.now_playing is song:
            self.player.now_playing = None
        say("ok", f"Removed: {song.title}")

    # ------------------------------------------------------------------
    # EXTRAS
    # ------------------------------------------------------------------

    def stats_screen(self):
        """Screen: numbers about the library and this session."""
        songs = self.songs()
        if not songs:
            say("info", "The library is empty.")
            return
        heading("Library stats")
        longest = max(songs, key=lambda s: s.duration)
        shortest = min(songs, key=lambda s: s.duration)
        best = max(songs, key=lambda s: s.plays)
        artists = {s.artist for s in songs}
        box([
            paint("Songs        ", MUTED) + paint(len(songs), "bold", "white"),
            paint("Artists      ", MUTED) + paint(len(artists), "bold", "white"),
            paint("Total time   ", MUTED) + paint(format_duration(total_duration(songs)), "bold", "white"),
            paint("Avg plays    ", MUTED) + paint(f"{average_plays(songs):.0f}", "bold", "white"),
            paint("Most played  ", MUTED) + f"{best.title} ({best.plays})",
            paint("Longest      ", MUTED) + f"{longest.title} ({format_duration(longest.duration)})",
            paint("Shortest     ", MUTED) + f"{shortest.title} ({format_duration(shortest.duration)})",
            paint("Played now   ", MUTED) + f"{self.session_plays} songs this session",
        ], title="The numbers")
        genres = self.genres()
        box([paint(pad(genre, 13), genre_style(genre))
             + bar(count, genres[0][1], 30, genre_style(genre)) + paint(f" {count}", MUTED)
             for genre, count in genres], title="Songs per genre")

    def options_screen(self):
        """Screen: colours, animations, songs per page and colour theme."""
        while True:
            heading("Options")
            box([
                paint("1 ", "bold", GOLD) + pad("Colours", 16) + ("ON" if SETTINGS["color"] else "off"),
                paint("2 ", "bold", GOLD) + pad("Animations", 16) + ("ON" if SETTINGS["animations"] else "off"),
                paint("3 ", "bold", GOLD) + pad("Songs per page", 16) + str(SETTINGS["page_size"]),
                paint("4 ", "bold", GOLD) + pad("Colour theme", 16) + SETTINGS["theme"],
            ], title="Settings")
            choice = ask("Change which? (Enter = back)")
            if choice == "1":
                SETTINGS["color"] = not SETTINGS["color"]
            elif choice == "2":
                SETTINGS["animations"] = not SETTINGS["animations"]
            elif choice == "3":
                number = ask_int("Songs per page (5 to 30)")
                if number and 5 <= number <= 30:
                    SETTINGS["page_size"] = number
                else:
                    say("bad", "Please choose a number from 5 to 30.")
            elif choice == "4":
                names = list(THEMES)
                box([paint(f"{n} ", "bold", GOLD) + paint("███ ", f"38;5;{THEMES[name]['accent']}")
                     + paint("███ ", f"38;5;{THEMES[name]['gold']}")
                     + paint("███  ", f"38;5;{THEMES[name]['hot']}") + name
                     for n, name in enumerate(names, start=1)], title="Themes")
                number = ask_int("Theme number")
                if number and 1 <= number <= len(names):
                    apply_theme(names[number - 1])
                    say("ok", f"Theme: {names[number - 1]}")
                elif number is not None:
                    say("bad", "Please choose a number from the list.")
            else:
                return

    def help_screen(self):
        """Screen: how PyTunes works."""
        heading("Help")
        box([
            "Type the " + paint("number", "bold", GOLD) + " of a menu item and press Enter.",
            "In any list, type a " + paint("song number", "bold", GOLD) + " to open that song.",
            "Where it asks for a song, you can also " + paint("type part of its name", "bold", GOLD) + ".",
            "Press " + paint("Enter", "bold", GOLD) + " on an empty line to go back.",
            "Press " + paint("L", "bold", GOLD) + " on the menu for the live player: songs play one after the other.",
            "",
            paint("♪", GOLD) + " in a list = queued in Up Next    " + paint("▶", "bold", HOT) + " = playing now",
        ], title="How PyTunes works")

    # ------------------------------------------------------------------
    # HOME SCREEN AND MAIN LOOP
    # ------------------------------------------------------------------

    def show_home(self):
        """Draw the home screen: the logo, what is playing and the menu."""
        clear_screen()
        colors = THEMES[SETTINGS["theme"]]["logo"]
        for number, line in enumerate(LOGO.strip("\n").split("\n")):
            print("  " + paint(line, "bold", f"38;5;{colors[number % len(colors)]}"))
        print("  " + paint("Your music, in your terminal.", MUTED))
        print()

        now = self.player.now_playing
        if now:
            icon = "❚❚  " if self.paused else "▶  "
            status = [paint(icon, "bold", HOT) + paint(now.title, "bold", "white")
                      + paint(" - " + now.artist, ACCENT),
                      self.progress_line(36)]
        else:
            status = [paint("Nothing playing yet. Pick a song, or press L for the live player.", MUTED)]
        status.append(paint(f"Up Next: {len(self.player.up_next)}    Library: "
                            f"{len(self.library.songs)} songs    Playlists: {len(self.playlists)}", MUTED))
        box(status, title="Now", color=HOT)

        # the menu: one feature per line, with a short description
        menu = [paint(pad(key, 2, "right"), "bold", ACCENT) + "  " + pad(name, 16)
                + paint(what, MUTED) for key, name, what, _ in MENU_ITEMS]
        menu.append("")
        menu.append("   ".join(paint(k, "bold", ACCENT) + " " + label
                               for k, label, _ in EXTRA_KEYS if k in SHOWN_KEYS))
        box(menu, title="Menu")

    def splash(self):
        """A short start-up animation (only in a real terminal)."""
        clear_screen()
        colors = THEMES[SETTINGS["theme"]]["logo"]
        print()
        for number, line in enumerate(LOGO.strip("\n").split("\n")):
            print("  " + paint(line, "bold", f"38;5;{colors[number % len(colors)]}"))
            time.sleep(0.07)
        print("  " + paint("Your music, in your terminal.", MUTED))
        print()
        steps = [f"{len(self.library.songs)} songs loaded",
                 f"{len(self.graph)} artists in the graph",
                 "player, playlists and charts ready"]
        size = 30
        for number, step in enumerate(steps, start=1):
            for filled in range(size * (number - 1) // 3, size * number // 3 + 1):
                sys.stdout.write("\r  " + paint("█" * filled, ACCENT) + paint("░" * (size - filled), MUTED)
                                 + "  " + paint(f"{filled * 100 // size:>3}%", MUTED))
                sys.stdout.flush()
                time.sleep(0.015)
            sys.stdout.write("\r" + " " * 60 + "\r")
            say("ok", step)
        time.sleep(0.4)

    def run(self):
        """Start the app: show the menu and run the screen the user chooses until they quit."""
        if SETTINGS["animations"] and sys.stdout.isatty():
            self.splash()
        actions = {}
        for key, _, _, method in MENU_ITEMS:
            actions[key] = method
        for key, _, method in EXTRA_KEYS:
            actions[key.lower()] = method
        try:
            while True:
                self.show_home()
                choice = ask("Choose").lower()
                if choice == "0":
                    break
                method = actions.get(choice)
                if method is None:
                    say("bad", "Please choose a number from the menu.")
                    pause()
                    continue
                print()
                getattr(self, method)()
                if method in NEEDS_PAUSE:          # let the user read the result first
                    print()
                    pause()
        except (EOFError, KeyboardInterrupt):
            print()
        box([paint("Thanks for listening!", "bold", GOLD),
             paint(f"You played {self.session_plays} songs this session.", MUTED)],
            title="Goodbye ♪")


if __name__ == "__main__":
    App().run()
