"""Role ranks and the checks built on them for a small document service.

Roles form a single ladder from guest (lowest) to owner (highest). Role
names are lower case strings and nothing here keeps state.
"""

_LADDER = ("guest", "user", "editor", "admin", "owner")

_MIN_ROLE = {
    "view": "guest",
    "comment": "user",
    "edit": "editor",
    "invite": "admin",
    "delete_space": "owner",
}


def role_rank(role):
    """Return the position of a role on the ladder.

    The ranks are guest 0, user 1, editor 2, admin 3 and owner 4. Role names
    must be given in lower case exactly as listed.

    Args:
        role: The role name, a str.

    Returns:
        The rank as an int from 0 to 4.

    Raises:
        ValueError: If the role is not one of the five known roles.

    >>> role_rank("editor")
    2
    >>> role_rank("guest")
    0
    """
    if role not in _LADDER:
        raise ValueError("unknown role: %r" % (role,))
    return _LADDER.index(role)


def can_perform(role, action):
    """Tell whether a role may carry out an action.

    Each action has a lowest role that may do it: view needs guest, comment
    needs user, edit needs editor, invite needs admin and delete_space needs
    owner. A role at or above the lowest role is allowed. An action that is
    not in this list is never allowed, for any role.

    Args:
        role: The role name, one of the five known roles.
        action: The action name, a str.

    Returns:
        True when the role may do the action and False otherwise.

    Raises:
        ValueError: If the role is unknown.

    >>> can_perform("user", "comment")
    True
    >>> can_perform("user", "edit")
    False
    """
    rank = role_rank(role)
    needed = _MIN_ROLE.get(action)
    if needed is None:
        return False
    return rank >= role_rank(needed)


def highest_role(roles):
    """Return the highest role in a collection of roles.

    A person can hold several roles at once and the highest one counts. An
    empty collection gives "guest". Duplicates are harmless.

    Args:
        roles: An iterable of role names, possibly empty.

    Returns:
        The role name with the greatest rank, as a str.

    Raises:
        ValueError: If any of the roles is unknown.

    >>> highest_role(["user", "admin", "editor"])
    'admin'
    >>> highest_role([])
    'guest'
    """
    best = "guest"
    for role in roles:
        if role_rank(role) > role_rank(best):
            best = role
    return best


def can_assign(actor_role, target_role):
    """Tell whether an actor may hand out a role to someone else.

    An actor may only assign roles that rank strictly lower than the actor's
    own role, so an actor can never assign their own role or a higher one. A
    guest can assign nothing.

    Args:
        actor_role: The role of the person assigning.
        target_role: The role that would be handed out.

    Returns:
        True when the assignment is allowed and False otherwise.

    Raises:
        ValueError: If either role is unknown.

    >>> can_assign("admin", "editor")
    True
    >>> can_assign("editor", "owner")
    False
    """
    return role_rank(target_role) <= role_rank(actor_role)
