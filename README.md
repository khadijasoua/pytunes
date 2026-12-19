# PyTunes 🎵

**A music player for the terminal, built on the data structures behind it.** Every
feature uses a structure from our *Algorithms and Data Structures with Python* course:
linked lists for playlists, a stack and a queue for history and Up Next, a binary
search tree for the timeline, a heap for the charts, and a graph with BFS for artist radio.

Pure Python, standard library only: no installs, no outside files.

Group project, SRH University Heidelberg, winter semester 2026/27.

```
   ____        _____
  |  _ \ _   _|_   _|   _ _ __   ___  ___
  | |_) | | | | | || | | | '_ \ / _ \/ __|
  |  __/| |_| | | || |_| | | | |  __/\__ \
  |_|    \__, | |_| \__,_|_| |_|\___||___/
         |___/
  Your music, in your terminal.

╭─ Menu ───────────────────────────────────────────────────────────────────────╮
│  1  Browse songs    see the whole library                                    │
│  2  Find a song     search by title or artist                                │
│  3  Playlists       make and play your own lists                             │
│  4  Up Next         what plays next, and what played before                  │
│  5  Timeline        songs by year or decade                                  │
│  6  Top charts      the most played songs                                    │
│  7  Artist radio    discover artists and how they connect                    │
│  8  Manage songs    add, edit or remove a song                               │
│                                                                              │
│ L Live player   H Help   0 Quit                                              │
╰──────────────────────────────────────────────────────────────────────────────╯
```

## Run it

Python 3.10 or newer. From the project folder:

```bash
python3 main.py
```

Type a menu number and press Enter. `H` opens help, `0` quits, and an empty line goes
back. Set `NO_COLOR=1` to turn colours off.

## Data structures: what, where and why

| Feature | Data structure | File | Why this structure |
| --- | --- | --- | --- |
| Song library | Dictionary (`id → Song`) | `library.py` | O(1) lookup, add and remove by id |
| Search and filters | Strings, list comprehensions | `search.py` | Multi-word search with genre and year filters |
| Playlists | Doubly linked list | `playlist.py` | Next / previous in O(1), insert and remove without shifting |
| History | Stack | `player.py` | "Back" returns to the most recent song (LIFO) |
| Up Next | Queue (`deque`) | `player.py` | Songs play in the order added (FIFO), `popleft()` is O(1) |
| Timeline | Binary search tree, keyed by year | `bst.py` | Year and range queries skip whole branches |
| Top charts | Min-heap of size k | `ranking.py` | Top-k most played in one pass, O(n log k) instead of a full sort |
| Artist radio | Graph (dict of sets) + BFS | `graph.py` | Closest artists first, and the shortest link between two artists |

### Example: artist radio

Artists are nodes, and two artists are linked when they appear on the same song.
Breadth-first search finds the shortest chain between any two artists:

```python
>>> shortest_path(graph, "Eminem", "Michael Jackson")
['Eminem', 'Rihanna', 'Paul McCartney', 'Michael Jackson']
```

*Love the Way You Lie* → *FourFiveSeconds* → *Say Say Say*.

## Tests

15 tests cover every data structure (linked-list links after removal, FIFO/LIFO order,
BST ordering and ranges, heap results against a full sort, graph symmetry and shortest
paths):

```bash
python3 -m unittest discover tests
```

## Project structure

```
pytunes/
├── main.py          starts the app
├── app.py           terminal interface: menus, colours, screens, live player
├── song.py          Song class, validation and helpers
├── library.py       song library (dictionary)
├── songs_data.py    pre-loaded songs (real credits, invented play counts)
├── search.py        search and filters
├── playlist.py      playlists (doubly linked list)
├── player.py        history (stack) and Up Next (queue)
├── bst.py           timeline (binary search tree)
├── ranking.py       top charts (heap)
├── graph.py         artist radio (graph + BFS)
└── tests/           unit tests
```

The interface (`app.py`) only handles what you see and type. Each data structure lives
in its own file with one job, so the logic can be tested without the menus.

## Team

| Member | Part |
| --- | --- |
| Khadija Soua | Artist graph and BFS (`graph.py`), terminal interface (`app.py`), repository |
| Yousef | Stack and queue (`player.py`) |
| Adam | Search (`search.py`) |
| Qumber | Doubly linked list (`playlist.py`) |
| Bach | Binary search tree and heap (`bst.py`, `ranking.py`) |
| Everyone | `song.py`, `library.py`, `songs_data.py`, `main.py` |
