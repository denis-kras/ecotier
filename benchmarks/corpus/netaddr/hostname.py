"""Host name checks and domain label handling for plain DNS-style names.

Names are strings such as "www.example.com". One trailing dot, which marks a
fully qualified name, is always allowed and never counts as a label.
"""


def is_valid_hostname(name):
    """Check a host name against the usual DNS label rules.

    One trailing dot is allowed and ignored. The name without that dot must
    be 1 to 253 characters long. Each label between dots must be 1 to 63
    characters long, may contain only ASCII letters, digits and hyphens, and
    must not start or end with a hyphen. Case does not matter.

    Args:
        name: The host name text.

    Returns:
        True if the name follows all of the rules, False otherwise.

    >>> is_valid_hostname("www.example.com")
    True
    >>> is_valid_hostname("-bad-.example.com")
    False
    """
    if name.endswith("."):
        name = name[:-1]
    if not name or len(name) > 253:
        return False
    for label in name.split("."):
        if not 1 <= len(label) <= 63:
            return False
        if label[0] == "-" or label[-1] == "-":
            return False
        if not all(ch.isascii() and (ch.isalnum() or ch == "-") for ch in label):
            return False
    return True


def reverse_labels(name):
    """List the labels of a name with the top level label first.

    The labels are lowercased and one trailing dot is ignored. An empty name
    gives an empty list. The name is not checked for validity.

    Args:
        name: The host name text.

    Returns:
        A list of lowercase label strings, last label of the name first.

    >>> reverse_labels("www.Example.com")
    ['com', 'example', 'www']
    >>> reverse_labels("localhost.")
    ['localhost']
    """
    if name.endswith("."):
        name = name[:-1]
    if not name:
        return []
    return name.lower().split(".")[::-1]


def parent_domain(name, levels=1):
    """Remove labels from the left of a name.

    The leftmost levels labels are dropped and the rest is returned with its
    original letter case and without a trailing dot. When levels is as large
    as the number of labels or larger, the result is the empty string.

    Args:
        name: The host name text.
        levels: How many labels to drop, an int of at least 1. Defaults to 1.

    Returns:
        The remaining name as a string, possibly empty.

    Raises:
        ValueError: If levels is below 1.

    >>> parent_domain("a.b.example.com")
    'b.example.com'
    >>> parent_domain("a.b.example.com", 2)
    'example.com'
    """
    if levels < 1:
        raise ValueError("levels must be at least 1")
    if name.endswith("."):
        name = name[:-1]
    labels = name.split(".") if name else []
    return ".".join(labels[levels:])


def same_domain(host, domain):
    """Tell whether a host belongs to a domain.

    A host belongs to a domain when it equals the domain or is a subdomain of
    it, compared without regard to case and ignoring any trailing dots on
    either name. A name that merely ends with the same characters, such as
    "fooexample.com" against "example.com", is not a subdomain. An empty
    domain matches nothing.

    Args:
        host: The host name to test.
        domain: The domain name to test against.

    Returns:
        True if host is the domain or one of its subdomains, else False.

    >>> same_domain("www.example.com", "example.com")
    True
    >>> same_domain("example.org", "example.com")
    False
    """
    host = host.lower().rstrip(".")
    domain = domain.lower().rstrip(".")
    if not domain:
        return False
    return host == domain or host.endswith("." + domain)
