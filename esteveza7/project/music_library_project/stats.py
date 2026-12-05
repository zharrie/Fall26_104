if __package__:
    from .media import Song, format_duration
else:
    from media import Song, format_duration


def merge_sort(items, key_fn, reverse=False):
    """
    Sort items using hand-written recursive Merge Sort.
    Time Complexity: O(n log n) in best, average, and worst cases.
    Space Complexity: O(n) auxiliary space.
    """
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left = merge_sort(items[:mid], key_fn, reverse)
    right = merge_sort(items[mid:], key_fn, reverse)
    return _merge(left, right, key_fn, reverse)


def _merge(left, right, key_fn, reverse):
    merged = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        left_val = key_fn(left[i])
        right_val = key_fn(right[j])
        take_left = (left_val >= right_val) if reverse else (left_val <= right_val)
        if take_left:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def sort_library(items, criterion="title", reverse=False):
    if criterion == "artist":
        key_fn = lambda x: x.artist.name.lower() if isinstance(x, Song) else x.narrator.lower()
    elif criterion == "album":
        key_fn = lambda x: x.album.title.lower() if isinstance(x, Song) else x.show.lower()
    elif criterion == "duration":
        key_fn = lambda x: x.duration
    elif criterion == "play_count":
        key_fn = lambda x: x.play_count
    else:
        key_fn = lambda x: x.title.lower()

    return merge_sort(items, key_fn, reverse)


def compute_statistics(items):
    if not items:
        return "Library is empty."

    most_played = items[0]
    longest = items[0]
    total_seconds = 0
    genre_counts = {}

    for item in items:
        if item.play_count > most_played.play_count:
            most_played = item
        if item.duration > longest.duration:
            longest = item
        total_seconds += item.duration

        genre_name = item.genre if isinstance(item, Song) else "Podcast"
        genre_counts[genre_name] = genre_counts.get(genre_name, 0) + 1

    lines = [
        "\n=== Library Statistics ===",
        f"Total tracks        : {len(items)}",
        f"Total listening time: {format_duration(total_seconds)} ({total_seconds}s)",
        f"Most played         : {most_played.title} ({most_played.play_count} plays)",
        f"Longest track       : {longest.title} ({format_duration(longest.duration)})",
        "Genre breakdown     :",
    ]
    for genre, count in sorted(genre_counts.items()):
        lines.append(f"  - {genre}: {count}")
    return "\n".join(lines)
