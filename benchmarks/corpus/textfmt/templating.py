"""A tiny template language with {name} placeholders.

A placeholder name is made of letters, digits and underscores. Doubled braces
stand for one literal brace, so "{{" is written as "{" and "}}" as "}".
"""
import re

_TOKEN = re.compile(r"\{\{|\}\}|\{(\w+)\}")


def render_template(template, values):
    """Fill the placeholders of a template from a mapping.

    Every {name} whose name is a key of values is replaced by str() of its
    value. A placeholder whose name is not in values is left unchanged,
    braces included. Doubled braces become single literal braces, and text
    inside them is never treated as a placeholder.

    Args:
        template: The template text.
        values: A mapping from names to values.

    Returns:
        The rendered text.

    >>> render_template("Hi {user}, you have {n} new", {"user": "Ann", "n": 3})
    'Hi Ann, you have 3 new'
    >>> render_template("{{{a}}}", {"a": "x"})
    '{x}'
    """
    def replace(match):
        token = match.group(0)
        if token == "{{":
            return "{"
        if token == "}}":
            return "}"
        name = match.group(1)
        if name in values:
            return str(values[name])
        return token

    return _TOKEN.sub(replace, template)


def placeholders(template):
    """List the placeholder names that a template uses.

    The names come in the order of their first appearance and each name is
    listed once, however often it occurs. Doubled braces are literal text and
    do not count as placeholders. A template without placeholders gives an
    empty list.

    Args:
        template: The template text.

    Returns:
        A list of names.

    >>> placeholders("{b} {a} {b}")
    ['b', 'a']
    >>> placeholders("{{a}}")
    []
    """
    names = []
    for match in _TOKEN.finditer(template):
        name = match.group(1)
        if name is not None and name not in names:
            names.append(name)
    return names


def missing_values(template, values):
    """Find the placeholders of a template that a mapping cannot fill.

    A name is missing when it is used as a placeholder and is not a key of
    values. A key whose value is None is not missing. The names are returned
    sorted alphabetically, each once.

    Args:
        template: The template text.
        values: A mapping from names to values.

    Returns:
        A sorted list of the missing names, empty when nothing is missing.

    >>> missing_values("{b} {a} {c}", {"c": None})
    ['a', 'b']
    >>> missing_values("plain", {})
    []
    """
    return sorted(name for name in placeholders(template) if name not in values)


def fill_defaults(values, defaults):
    """Combine a mapping of values with a mapping of defaults.

    The result is a new dictionary with every key of both mappings. A key from
    values wins over the same key in defaults, except that a value of None
    counts as not given, so the default is used instead. When a key is only in
    values, a None value stays None. Neither argument is modified.

    Args:
        values: The mapping with the wanted values.
        defaults: The mapping with fallback values.

    Returns:
        A new dict.

    >>> fill_defaults({"a": 1, "b": None}, {"b": 2, "c": 3})
    {'a': 1, 'b': 2, 'c': 3}
    >>> fill_defaults({}, {})
    {}
    """
    merged = dict(values)
    for key, fallback in defaults.items():
        if merged.get(key) is None:
            merged[key] = fallback
    return merged
