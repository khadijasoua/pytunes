# Owner: Khadija
# File: graph.py
# Lab: L08 - Graphs, BFS (artist radio)
#
# Description:
# Artists as a graph (a dictionary of sets): build the graph, artist radio
# with BFS, the songs of a radio, and the shortest path between two artists.

from collections import deque


def build_graph(songs):
    """Artists are nodes; two artists are linked if they share a song."""
    graph = {}
    for song in songs:
        names = [song["artist"]] + song["featured"]

        for name in names:
            graph.setdefault(name, set())

        for a in names:
            for b in names:
                if a != b:
                    graph[a].add(b)
    return graph


def radio(graph, start, max_hops=2):
    """BFS: return the artists within max_hops of start, closest first."""
    result = []
    visited = {start}
    queue = deque([(start, 0)])
    while queue:
        artist, hops = queue.popleft()
        if hops < max_hops:
            for neighbour in sorted(graph[artist]):
                if neighbour not in visited:
                    visited.add(neighbour)
                    result.append(neighbour)
                    queue.append((neighbour, hops + 1))
    return result


def radio_songs(songs, artists):
    """Return the songs credited to any of the given artists."""
    result = []
    for song in songs:
        credited = [song["artist"]] + song["featured"]
        if any(name in artists for name in credited):
            result.append(song)
    return result


def shortest_path(graph, start, goal):
    """Shortest chain of artists from start to goal (BFS), or None if not connected."""
    if start not in graph or goal not in graph:
        return None
    parent = {start: None}                    # who we came from (also marks visited)
    queue = deque([start])
    while queue:
        artist = queue.popleft()
        if artist == goal:
            path = []
            while artist is not None:         # walk back from the goal to the start
                path.append(artist)
                artist = parent[artist]
            return path[::-1]
        for neighbour in sorted(graph[artist]):
            if neighbour not in parent:
                parent[neighbour] = artist
                queue.append(neighbour)
    return None
