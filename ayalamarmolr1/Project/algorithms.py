# Determines which song attribute to use for sorting.
def sort_value(song, field):
    if field == "title":
        return song.title.lower()
    elif field == "artist":
        return song.artist.lower()
    elif field == "album":
        return song.album.lower()
    elif field == "play_count":
        return song.play_count
    else:
        return song.duration


# Combines two sorted sections into one sorted section.
def merge(songs, i, j, k, field):

    # Calculates the size and creates a temporary list.
    merged_size = k - i + 1
    merged_songs = []

    # Fills the temporary list with empty placeholders.
    for l in range(merged_size):
        merged_songs.append(None)

    # Tracks positions in the temporary, left and right sections.
    merge_pos = 0
    left_pos = i
    right_pos = j + 1

    # Compares songs from both sections and places the smaller value first.
    while left_pos <= j and right_pos <= k:
        if sort_value(songs[left_pos], field) <= sort_value(songs[right_pos], field):
            merged_songs[merge_pos] = songs[left_pos]
            left_pos += 1
        else:
            merged_songs[merge_pos] = songs[right_pos]
            right_pos += 1
        merge_pos += 1

    # Copies any remaining songs from the left section.
    while left_pos <= j:
        merged_songs[merge_pos] = songs[left_pos]
        left_pos += 1
        merge_pos += 1

    # Copies any remaining songs from the right section.
    while right_pos <= k:
        merged_songs[merge_pos] = songs[right_pos]
        right_pos += 1
        merge_pos += 1

    # Copies the sorted songs back into the original list.
    merge_pos = 0
    while merge_pos < merged_size:
        songs[i + merge_pos] = merged_songs[merge_pos]
        merge_pos += 1


# recursively divides the song list and merges it in sorted order.
def merge_sort(songs, i, k, field):
    """Time complexity: O(n log n)."""
    j = 0

    # stops dividing when the section has one or zero songs.
    if i < k:

        # finds the middle index.
        j = (i + k) // 2

        # recursively sorts the left and right sections.
        merge_sort(songs, i, j, field)
        merge_sort(songs, j + 1, k, field)

        # combines both sorted sections.
        merge(songs, i, j, k, field)