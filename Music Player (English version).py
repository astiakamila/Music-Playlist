## IMPLEMENTATION OF CIRCULAR DOUBLY LINKED LIST AND QUEUE DATA STRUCTURES IN A MUSIC PLAYER
### Group Members:
#### Namira Rachmi A.
#### Astia Kamila D.S

import os           # Used to read folders and files from the computer
import pygame       # Library used for audio playback
import threading    # Enables two processes to run simultaneously (music playback + user input)

# PYGAME INITIALIZATION
pygame.init()                               # Initialize all pygame modules
pygame.mixer.init()                         # Initialize the audio mixer module

# Create a custom event that is triggered when a song finishes playing
SONG_FINISHED = pygame.USEREVENT + 1                    # Unique event identifier
pygame.mixer.music.set_endevent(SONG_FINISHED)          # Register the event in pygame

# Represents a single song as a NODE in a Circular Doubly Linked List
# Each node contains references to both the previous (prev) and next (next) songs
class Song:
    def __init__(self, title, file_path):
        self.title = title          # Song title (string)
        self.file_path = file_path  # Path to the .mp3 file (string)
        self.next = None            # Reference to the next song (initially empty)
        self.prev = None            # Reference to the previous song (initially empty)

# Collection of songs organized as a Circular Doubly Linked List
# "Circular" means the last song is linked back to the first song
# Therefore, tail.next = head and head.prev = tail
class Playlist:
    def __init__(self, name):
        self.name              = name       # Playlist name (e.g., "Sad Songs", "Romance")
        self.head              = None       # First song node in the linked list
        self.tail              = None       # Last song node in the linked list
        self.current_song      = None       # Currently playing song
        self.playlist_pointer  = None       # Playlist position marker (separate from the queue)
        self.queue             = []         # Priority queue: songs to be played first
        self.lock              = threading.Lock()  # Ensures thread-safe access to the queue

    # Adds a new song node to the end of the linked list
    # After insertion, the circular links are updated to maintain the loop
    def add_song(self, title, file_path):
        new_song = Song(title, file_path)   # Create a new song node

        if self.head is None:
            # The playlist is empty, so the first song becomes both the head and tail
            self.head = self.tail = new_song    # Head and tail point to the same node
            new_song.next = new_song            # Next points to itself (circular)
            new_song.prev = new_song            # Previous points to itself (circular)
        else:
            # The playlist already contains songs, so append the new song at the end
            new_song.prev      = self.tail      # Previous points to the current tail
            new_song.next      = self.head      # Next points to the head (circular)
            self.tail.next     = new_song       # Current tail points to the new node
            self.head.prev     = new_song       # Head's previous pointer becomes the new node
            self.tail          = new_song       # Update the tail reference

    # Traverses the linked list starting from the head until it returns to the head
    # Displays the song number and title, then returns the list of song nodes
    def display_all_songs(self):
        if not self.head:           # Return an empty list if the playlist is empty
            return []

        song_list = []              # List used to store song nodes
        current = self.head         # Start traversal from the first song
        index = 1                   # Song numbering for display

        while True:
            song_list.append(current)                   # Store the current song node
            print(f"{index}. 🎵 {current.title}")       # Display the song title
            current = current.next                      # Move to the next song
            index += 1                                 # Increment the song number
            if current == self.head:                   # Stop after completing one full cycle
                break

        return song_list       # Return the list of song nodes for use by other methods

    # Displays the list of songs, prompts the user to choose one,
    # and immediately plays the selected song
    def select_and_play(self):
        song_list = self.display_all_songs()           # Display the song list and store the result

        while True:
            choice = input("\nSelect a song number: ")     # Prompt the user for input

            if not choice.isdigit():                       # Check whether the input is numeric
                print("Please enter a valid number!")
                continue

            index = int(choice) - 1                        # Convert to zero-based index

            if 0 <= index < len(song_list):                # Verify that the index is valid
                self.current_song     = song_list[index]   # Set the selected song as the active song
                self.playlist_pointer = song_list[index]   # Update the playlist pointer
                with self.lock:
                    self.queue.clear()                     # Clear the queue when a new song is selected
                self.play()                               # Start playback
                return                                    # Exit the loop
            else:
                print("Invalid song number!")

    # Displays the song list and allows the user to select one, but DOES NOT start playback
    # Used when switching playlists —> the user selects a song before playback begins
    # Returns True if a song is selected successfully, or False if the user cancels (input 0)
    def select_song(self):
        song_list = self.display_all_songs()      # Display the list of songs
        print("0. Cancel")

        while True:
            choice = input("\nSelect the song number to play: ")

            if choice == "0":                             # User cancels playlist selection
                return False

            if not choice.isdigit():
                print("Please enter a valid number!")
                continue

            index = int(choice) - 1

            if 0 <= index < len(song_list):
                self.current_song     = song_list[index]  # Set the active song (without playback)
                self.playlist_pointer = song_list[index]  # Update the playlist pointer
                with self.lock:
                    self.queue.clear()                    # Clear the queue
                print(f"\n✅ Selected Song : {self.current_song.title}")
                print(f"📁 Playlist      : {self.name}")
                return True                               # Song selected successfully (not yet playing)
            else:
                print("Invalid song number!")

    # Loads the currently selected .mp3 file and starts playback
    def play(self):
        if self.current_song:                                    # Ensure an active song exists
            print(f"\n▶ Now Playing: {self.current_song.title}")
            pygame.mixer.music.load(self.current_song.file_path) # Load the audio file into pygame
            pygame.mixer.music.play()                            # Start playback

    # Determines which song should be played next based on two priorities:
    # PRIORITY 1: Retrieve the next song from the queue if available
    # PRIORITY 2: Continue with the next song in the circular playlist
    def play_next_song(self):
        with self.lock:                                 # Ensure thread-safe access

            if self.queue:
                # The queue contains songs: retrieve the first queued song (FIFO)
                self.current_song = self.queue.pop(0)
                print(f"▶ Playing from Queue: {self.current_song.title}")

            else:
                # The queue is empty: move one step forward in the playlist
                # Circular behavior: the last song is followed by the first song
                self.playlist_pointer = self.playlist_pointer.next    # Move the playlist pointer forward
                self.current_song     = self.playlist_pointer         # Set as the active song
                print(f"▶ Now Playing: {self.current_song.title}")

        pygame.mixer.music.load(self.current_song.file_path)     # Load the next song
        pygame.mixer.music.play()                                # Start playback immediately

    # Moves one step backward to the previous song in the playlist
    # The queue remains unchanged to preserve queued songs
    def play_previous_song(self):
        with self.lock:                                               # Ensure thread-safe access
            self.playlist_pointer = self.playlist_pointer.prev         # Move one step backward (circular)
            self.current_song     = self.playlist_pointer              # Set as the active song

        print(f"◀ Now Playing: {self.current_song.title}")
        pygame.mixer.music.load(self.current_song.file_path)           # Load the previous song
        pygame.mixer.music.play()                                     # Start playback immediately

    # Allows the user to select a song from the CURRENT playlist and add it to the queue
    # Queued songs are played before the playlist continues normally
    # The circular traversal applies only within the current playlist and cannot span multiple playlists
    def add_to_queue(self):
        print(f"\n--- ADD TO QUEUE [📁 {active_playlist.name}] ---")
        song_list = self.display_all_songs()      # Display songs in the currently active playlist
        print(f"\n0. Back")

        while True:
            choice = input("\nEnter the song number to add to the queue: ")

            if choice == "0":
                return                            # Exit the queue menu

            elif choice.isdigit():
                index = int(choice) - 1           # Convert to a zero-based index
                if 0 <= index < len(song_list):
                    selected_song = song_list[index]      # Retrieve the selected song node
                    with self.lock:
                        self.queue.append(selected_song)  # Add the song to the end of the queue
                    print(f"\n✅ Added to Queue")
                    print(f"   📁 Playlist : {self.name}")
                    print(f"   🎵 Song     : {selected_song.title}")
                else:
                    print("Invalid song number!")
            else:
                print("Please enter a valid number!")

    def view_queue(self):
    # Displays the complete playback order:
    # 1. The currently playing song
    # 2. Songs in the priority queue (if any)
    # 3. Remaining songs in the playlist following the circular order

        print(f"\n--- PLAYBACK QUEUE [📁 {active_playlist.name}] ---")  # Menu title
        with self.lock:                         # Ensure thread-safe access to the queue

            # Check whether there is an active song
            if not self.current_song:
                print("No song is currently playing.")
                return

            # Retrieve all songs from the playlist
            # while preserving the original playlist order
            song_list = self.display_all_songs()

            # Find the position (index) of the currently playing song
            # Add 1 so numbering starts from 1 instead of 0
            current_index = song_list.index(self.current_song)

            # Display the currently playing song
            print(
                f"\n▶ {current_index + 1}. "
                f"{self.current_song.title} (Now Playing)"
            )

            # Display priority queue if it contains songs
            if self.queue:
                print("\n📌 Priority Queue:")

                # Traverse every song in the queue
                for song in self.queue:

                    # Find the song's original position in the playlist
                    idx = song_list.index(song) + 1

                    # Display the queued song
                    print(f"{idx}. 🎵 {song.title}")

            # Display the remaining songs following the circular playlist order
            print("\nUpcoming Songs:")

            # Start from the song after the playlist pointer
            song = self.playlist_pointer.next

            # Continue until the traversal returns to the active song
            # indicating one complete circular traversal
            while song != self.current_song:

                # Skip songs that already exist in the queue
                if song not in self.queue:

                    # Find the song's original position in the playlist
                    idx = song_list.index(song) + 1

                    # Display the upcoming song
                    print(f"{idx}. 🎵 {song.title}")

                # Move to the next song (circular traversal)
                song = song.next


# Runs in a separate background thread
# Responsible for listening to the SONG_FINISHED event from pygame
# Automatically starts the next song when the event is received
def auto_continue(playlist_ref):
    global program_running, active_playlist      # Access global variables

    while program_running:                       # Continue until the program is terminated
        for event in pygame.event.get():         # Process all events from pygame
            if event.type == SONG_FINISHED:      # Check whether the song has finished
                active_playlist.play_next_song() # Automatically continue with the active playlist

        pygame.time.wait(100)                    # Pause for 0.1 seconds to reduce CPU usage

# Stores all playlists in a dictionary
# Structure: { "folder_name": Playlist_object }
# Visualized as a folder tree structure
class PlaylistTree:
    def __init__(self):
        self.playlists = {}     # Dictionary used to store all playlists

    # Create a new playlist if it does not already exist
    # Then add the selected song to that playlist
    def add_song(self, playlist_name, title, file_path):
        if playlist_name not in self.playlists:                      # Playlist does not exist
            self.playlists[playlist_name] = Playlist(playlist_name)  # Create a new playlist
        self.playlists[playlist_name].add_song(title, file_path)     # Add the song to the playlist

    # Displays all playlists and their songs as a folder tree in the terminal
    def display_structure(self):
        print("\n📁 music")
        total_playlists = len(self.playlists)    # Total number of playlists
        current_order = 0                        # Counter used to determine branch symbols

        for name, playlist in self.playlists.items():
            current_order += 1

            # Use └── for the last item and ├── for all others
            branch_symbol = "└──" if current_order == total_playlists else "├──"
            print(f"│   {branch_symbol} 📁 {name}")

            if playlist.head:                    # Check whether the playlist contains songs
                song = playlist.head
                song_titles = []

                while True:
                    song_titles.append(song.title)    # Collect all song titles
                    song = song.next
                    if song == playlist.head:         # Stop after one complete circular traversal
                        break

                # If this is the last playlist, use spaces so the tree lines terminate properly.
                # Otherwise, continue using the vertical branch line '│'.
                parent_line = "    " if current_order == total_playlists else "│   "

                for i, title in enumerate(song_titles):
                    song_branch = "└──" if i == len(song_titles) - 1 else "├──"

                    # Display the song using the dynamically generated parent line
                    print(f"│   {parent_line}{song_branch} 🎵 {title}")

    # Displays all playlists and prompts the user to select one
    # Returns the selected Playlist object
    def select_playlist(self):
        playlist_list = list(self.playlists.keys())      # Retrieve all playlist names

        while True:
            print("\n--- SELECT PLAYLIST ---")
            for i, name in enumerate(playlist_list, start=1):
                print(f"{i}. 📁 {name}")

            choice = input("\nSelect a playlist number: ")

            if not choice.isdigit():                     # Validate that the input is numeric
                print("Please enter a valid number!")
                continue

            index = int(choice) - 1                      # Convert to a zero-based index
            if 0 <= index < len(playlist_list):
                return self.playlists[playlist_list[index]]   # Return the selected Playlist object
            else:
                print("Invalid playlist number!")

# MAIN PROGRAM
# Main workflow: read folders -> display playlists -> select playlist -> select song -> control playback
tree = PlaylistTree()           # Create a PlaylistTree object to store all playlists
folder = "music"                # Root folder containing all playlist subfolders

# Traverse all subfolders inside the "music" directory
for root, dirs, files in os.walk(folder):
    if root == folder:
        continue                                        # Skip the root folder itself

    playlist_name = os.path.basename(root)              # Subfolder name becomes the playlist name

    for file in files:
        if file.endswith(".mp3"):                       # Process only .mp3 files
            file_path = os.path.join(root, file)        # Generate the complete file path
            title = file.replace(".mp3", "")            # Use the filename (without extension) as the song title
            tree.add_song(playlist_name, title, file_path)   # Add the song to the playlist tree

# Display the folder structure, then allow the user to select a playlist and a song
tree.display_structure()
active_playlist = tree.select_playlist()        # User selects a playlist
active_playlist.select_and_play()               # User selects a song and playback starts immediately

# Run auto_continue() in a separate thread so it does not block user input
program_running = True
auto_thread = threading.Thread(target=auto_continue, args=(active_playlist,), daemon=True)
auto_thread.start()                             # Start the background thread

# Continue displaying the control menu while the program is running
while program_running:
    print(f"\n--- CONTROLS [📁 {active_playlist.name}] ---")
    print("1. Skip (Next Song)")
    print("2. Previous Song")
    print("3. Add to Queue (Play Next)")
    print("4. View Queue")
    print("5. Switch Playlist")
    print("0. Exit")

    choice = input("Select an option: ")

    if choice == "1":
        active_playlist.play_next_song()            # Skip to the next song

    elif choice == "2":
        active_playlist.play_previous_song()        # Return to the previous song

    elif choice == "3":
        active_playlist.add_to_queue()              # Open the Add to Queue menu

    elif choice == "4":
        active_playlist.view_queue()                # Display the playback queue

    elif choice == "5":
        # Switch playlists: select a new playlist and then select a song,
        # but DO NOT start playback until the selection is confirmed.
        # The current song continues playing until the user confirms.
        new_playlist = tree.select_playlist()           # User selects a new playlist

        if new_playlist.select_song():                  # User selects a song (or cancels with 0)
            pygame.mixer.music.stop()                   # Stop playback only after confirmation
            pygame.event.clear(SONG_FINISHED)
            active_playlist = new_playlist              # Update the active playlist
            active_playlist.play()                      # Start playing the selected song

    elif choice == "0":
        program_running = False                         # Stop the main loop and background thread
        pygame.mixer.music.stop()                       # Stop music playback
        print("\nGoodbye! 👋")