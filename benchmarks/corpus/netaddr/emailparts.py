"""E-mail address parts: splitting, tag removal, masking and domain checks.

Addresses are plain strings such as "alice@example.com". Only the shape of the
text is examined; no mailbox rules beyond that are applied.
"""


def split_address(address):
    """Split an address into its local part and its domain.

    Surrounding whitespace is ignored. The address is cut at its last "@", so
    a local part may itself contain "@". Both parts must be non-empty. The
    text of the parts is returned as written, with no case change.

    Args:
        address: The address text.

    Returns:
        A tuple (local, domain) of two strings.

    Raises:
        ValueError: If there is no "@", or the local part or the domain is
            empty.

    >>> split_address("alice@example.com")
    ('alice', 'example.com')
    >>> split_address(" bob@Mail.Example.org ")
    ('bob', 'Mail.Example.org')
    """
    text = address.strip()
    at = text.rfind("@")
    if at < 1 or at == len(text) - 1:
        raise ValueError("not an address: %r" % address)
    return text[:at], text[at + 1:]


def strip_plus_tag(address):
    """Remove a "+tag" suffix from the local part of an address.

    The first "+" in the local part and everything after it up to the "@"
    are removed. A "+" that is the very first character of the local part is
    not a tag and is left alone. An address without a tag is returned
    unchanged apart from trimmed whitespace.

    Args:
        address: The address text.

    Returns:
        The address text without the tag.

    Raises:
        ValueError: If the address cannot be split by split_address.

    >>> strip_plus_tag("bob+news@example.com")
    'bob@example.com'
    >>> strip_plus_tag("bob@example.com")
    'bob@example.com'
    """
    local, domain = split_address(address)
    plus = local.find("+")
    if plus > 0:
        local = local[:plus]
    return local + "@" + domain


def mask_address(address, keep=None):
    """Hide the local part of an address except for its first characters.

    The first keep characters of the local part are shown and every other
    character of it is replaced by "*", one star per masked character. The
    domain is never changed. If keep is at least as long as the local part,
    nothing is masked.

    Args:
        address: The address text.
        keep: How many leading characters to show, an int of 0 or more.
            Defaults to 1.

    Returns:
        The masked address text.

    Raises:
        ValueError: If keep is negative or the address cannot be split.

    >>> mask_address("alice@example.com", 2)
    'al***@example.com'
    >>> mask_address("bo@example.com", 5)
    'bo@example.com'
    """
    if keep is None:
        keep = 1
    if keep < 0:
        raise ValueError("keep must not be negative")
    local, domain = split_address(address)
    shown = local[:keep]
    return shown + "*" * (len(local) - len(shown)) + "@" + domain


def domain_allowed(address, allowed):
    """Check the domain of an address against a list of allowed domains.

    The comparison ignores case and needs the whole domain to match: a
    subdomain such as "mail.example.com" is not allowed by "example.com". An
    address that cannot be split is not allowed, and no error is raised.

    Args:
        address: The address text.
        allowed: A list of domain strings.

    Returns:
        True if the domain of the address is in the list, False otherwise.

    >>> domain_allowed("a@Example.com", ["example.com"])
    True
    >>> domain_allowed("a@mail.example.com", ["example.com"])
    False
    """
    try:
        domain = split_address(address)[1].lower()
    except ValueError:
        return False
    return domain in {item.lower() for item in allowed}
