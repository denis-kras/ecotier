"""URL path helpers working on absolute paths such as "/docs/guide/a.html".

Paths are plain strings with "/" separators. No percent decoding is done and
no query string or fragment may be present.
"""


def normalize_path(path):
    """Resolve dot segments and repeated slashes in an absolute path.

    The segments "." and empty segments are dropped and ".." removes the
    segment before it. A ".." directly below the root is ignored, so the
    result never leaves the root. A trailing slash is kept, and it is also
    added when the path ends with "/." or "/..". The root is "/".

    Args:
        path: An absolute path that starts with "/".

    Returns:
        The normalized path as a string that starts with "/".

    Raises:
        ValueError: If path does not start with "/".

    >>> normalize_path("/a/./b/../c")
    '/a/c'
    >>> normalize_path("/a//b/")
    '/a/b/'
    """
    if not path.startswith("/"):
        raise ValueError("path must be absolute")
    kept = []
    for segment in path.split("/"):
        if segment in ("", "."):
            continue
        if segment == "..":
            if kept:
                kept.pop()
        else:
            kept.append(segment)
    result = "/" + "/".join(kept)
    if kept and path.endswith(("/", "/.", "/..")):
        result += "/"
    return result


def split_path(path):
    """List the non-empty segments of a path as written.

    The path is cut at every "/" and empty pieces are skipped. Dot segments
    are not resolved, so ".." appears in the result like any other segment.
    The root and the empty string give an empty list.

    Args:
        path: A path string, absolute or relative.

    Returns:
        A list of segment strings in their original order.

    >>> split_path("/a//b/")
    ['a', 'b']
    >>> split_path("x/../y")
    ['x', '..', 'y']
    """
    return [piece for piece in path.split("/") if piece]


def join_path(base, ref):
    """Resolve a reference path against an absolute base path.

    A reference that starts with "/" replaces the base completely. Any other
    reference is appended to the directory of the base, which is everything up
    to and including the last "/" of the base (so the last segment of the
    base is replaced, as in a browser). The result is normalized.

    Args:
        base: An absolute path that starts with "/".
        ref: The path to resolve, absolute or relative.

    Returns:
        The resolved, normalized absolute path.

    Raises:
        ValueError: If base does not start with "/".

    >>> join_path("/docs/guide/index.html", "../img/a.png")
    '/docs/img/a.png'
    >>> join_path("/a/b/", "c")
    '/a/b/c'
    """
    if not base.startswith("/"):
        raise ValueError("base must be absolute")
    if ref.startswith("/"):
        return normalize_path(ref)
    directory = base[:base.rfind("/") + 1]
    return normalize_path(directory + ref)


def path_extension(path):
    """Return the file extension of the last segment of a path.

    The extension is the text after the last dot of the last segment,
    lowercased and without the dot. It is the empty string when the segment
    has no dot, when its only dot is the first character (a dotfile such as
    ".profile" has no extension) and when the segment ends with a dot.

    Args:
        path: A path string.

    Returns:
        The lowercase extension, or "" if there is none.

    >>> path_extension("/a/b/report.pdf")
    'pdf'
    >>> path_extension("/a/archive.tar.gz")
    'gz'
    """
    name = path.rsplit("/", 1)[-1]
    dot = name.rfind(".")
    if dot <= 0 or dot == len(name) - 1:
        return ""
    return name[dot + 1:].lower()
