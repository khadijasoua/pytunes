# Owner: Everyone
# File: songs_data.py
# Lab: L03 - Pre-populated song data (pure Python)
#
# Description:
# The pre-populated song data, as a Python list of dictionaries. No outside
# files are used. "featured" lists the extra credited artists (used by the
# artist graph). Years and credits are real; plays are invented demo numbers.

SONGS = [
    {"song_id": 1, "title": 'Umbrella', "artist": 'Rihanna', "featured": ['Jay-Z'],
     "genre": 'pop', "year": 2007, "duration": 276, "plays": 950},  # 4:36
    {"song_id": 2, "title": 'Run This Town', "artist": 'Jay-Z', "featured": ['Rihanna', 'Kanye West'],
     "genre": 'hip-hop', "year": 2009, "duration": 267, "plays": 620},  # 4:27
    {"song_id": 3, "title": 'Empire State of Mind', "artist": 'Jay-Z', "featured": ['Alicia Keys'],
     "genre": 'hip-hop', "year": 2009, "duration": 276, "plays": 880},  # 4:36
    {"song_id": 4, "title": 'Love the Way You Lie', "artist": 'Eminem', "featured": ['Rihanna'],
     "genre": 'hip-hop', "year": 2010, "duration": 263, "plays": 910},  # 4:23
    {"song_id": 5, "title": 'The Monster', "artist": 'Eminem', "featured": ['Rihanna'],
     "genre": 'hip-hop', "year": 2013, "duration": 250, "plays": 700},  # 4:10
    {"song_id": 6, "title": 'Stan', "artist": 'Eminem', "featured": ['Dido'],
     "genre": 'hip-hop', "year": 2000, "duration": 404, "plays": 540},  # 6:44
    {"song_id": 7, "title": 'FourFiveSeconds', "artist": 'Rihanna', "featured": ['Kanye West', 'Paul McCartney'],
     "genre": 'pop', "year": 2015, "duration": 188, "plays": 430},  # 3:08
    {"song_id": 8, "title": 'Say Say Say', "artist": 'Paul McCartney', "featured": ['Michael Jackson'],
     "genre": 'pop', "year": 1983, "duration": 235, "plays": 380},  # 3:55
    {"song_id": 9, "title": 'The Girl Is Mine', "artist": 'Michael Jackson', "featured": ['Paul McCartney'],
     "genre": 'pop', "year": 1982, "duration": 222, "plays": 350},  # 3:42
    {"song_id": 10, "title": 'Ebony and Ivory', "artist": 'Paul McCartney', "featured": ['Stevie Wonder'],
     "genre": 'pop', "year": 1982, "duration": 221, "plays": 300},  # 3:41
    {"song_id": 11, "title": 'Crazy in Love', "artist": 'Beyonce', "featured": ['Jay-Z'],
     "genre": 'r&b', "year": 2003, "duration": 236, "plays": 990},  # 3:56
    {"song_id": 12, "title": 'Drunk in Love', "artist": 'Beyonce', "featured": ['Jay-Z'],
     "genre": 'r&b', "year": 2013, "duration": 323, "plays": 660},  # 5:23
    {"song_id": 13, "title": 'Perfect Duet', "artist": 'Ed Sheeran', "featured": ['Beyonce'],
     "genre": 'pop', "year": 2017, "duration": 259, "plays": 520},  # 4:19
    {"song_id": 14, "title": "I Don't Care", "artist": 'Ed Sheeran', "featured": ['Justin Bieber'],
     "genre": 'pop', "year": 2019, "duration": 219, "plays": 840},  # 3:39
    {"song_id": 15, "title": 'Beautiful People', "artist": 'Ed Sheeran', "featured": ['Khalid'],
     "genre": 'pop', "year": 2019, "duration": 197, "plays": 470},  # 3:17
    {"song_id": 16, "title": 'Stay', "artist": 'The Kid LAROI', "featured": ['Justin Bieber'],
     "genre": 'pop', "year": 2021, "duration": 141, "plays": 970},  # 2:21
    {"song_id": 17, "title": 'Peaches', "artist": 'Justin Bieber', "featured": ['Daniel Caesar', 'Giveon'],
     "genre": 'r&b', "year": 2021, "duration": 198, "plays": 730},  # 3:18
    {"song_id": 18, "title": 'Telephone', "artist": 'Lady Gaga', "featured": ['Beyonce'],
     "genre": 'pop', "year": 2010, "duration": 220, "plays": 610},  # 3:40
    {"song_id": 19, "title": 'Rain on Me', "artist": 'Lady Gaga', "featured": ['Ariana Grande'],
     "genre": 'pop', "year": 2020, "duration": 182, "plays": 780},  # 3:02
    {"song_id": 20, "title": 'Shallow', "artist": 'Lady Gaga', "featured": ['Bradley Cooper'],
     "genre": 'pop', "year": 2018, "duration": 216, "plays": 900},  # 3:36
    {"song_id": 21, "title": 'Die with a Smile', "artist": 'Lady Gaga', "featured": ['Bruno Mars'],
     "genre": 'pop', "year": 2024, "duration": 251, "plays": 810},  # 4:11
    {"song_id": 22, "title": 'Uptown Funk', "artist": 'Mark Ronson', "featured": ['Bruno Mars'],
     "genre": 'funk', "year": 2014, "duration": 270, "plays": 960},  # 4:30
    {"song_id": 23, "title": 'Nothing Breaks Like a Heart', "artist": 'Mark Ronson', "featured": ['Miley Cyrus'],
     "genre": 'pop', "year": 2018, "duration": 217, "plays": 340},  # 3:37
    {"song_id": 24, "title": 'Under Pressure', "artist": 'Queen', "featured": ['David Bowie'],
     "genre": 'rock', "year": 1981, "duration": 248, "plays": 720},  # 4:08
    {"song_id": 25, "title": 'Dancing in the Street', "artist": 'David Bowie', "featured": ['Mick Jagger'],
     "genre": 'rock', "year": 1985, "duration": 194, "plays": 260},  # 3:14
    {"song_id": 26, "title": 'Old Town Road', "artist": 'Lil Nas X', "featured": ['Billy Ray Cyrus'],
     "genre": 'country rap', "year": 2019, "duration": 157, "plays": 930},  # 2:37
    {"song_id": 27, "title": 'Industry Baby', "artist": 'Lil Nas X', "featured": ['Jack Harlow'],
     "genre": 'hip-hop', "year": 2021, "duration": 212, "plays": 690},  # 3:32
    {"song_id": 28, "title": 'Barcelona', "artist": 'Freddie Mercury', "featured": ['Montserrat Caballe'],
     "genre": 'opera rock', "year": 1987, "duration": 338, "plays": 190},  # 5:38
    {"song_id": 29, "title": 'Hello', "artist": 'Adele', "featured": [],
     "genre": 'pop', "year": 2015, "duration": 295, "plays": 850},  # 4:55
    {"song_id": 30, "title": 'bad guy', "artist": 'Billie Eilish', "featured": [],
     "genre": 'pop', "year": 2019, "duration": 194, "plays": 890},  # 3:14
]
