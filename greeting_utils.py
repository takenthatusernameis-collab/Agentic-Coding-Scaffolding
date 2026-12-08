__all__ = [
    "format_apology",
    "format_birthday_wish",
    "format_congrats",
    "format_encouragement",
    "format_error",
    "format_farewell",
    "format_good_luck",
    "format_greeting",
    "format_info",
    "format_names",
    "format_success",
    "format_thanks",
    "format_warning",
    "format_welcome",
    "multi_greet",
]


def format_greeting(name: str, greeting: str = "Hello") -> str:
    """Return a formatted greeting string for the given name.

    Args:
        name: The name to greet.
        greeting: The greeting word to use. Defaults to "Hello".

    Returns:
        A string of the form "{greeting}, {name}!".

    Raises:
        TypeError: If ``name`` or ``greeting`` is not a str.
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(greeting, str):
        raise TypeError("greeting must be a str")
    return f"{greeting}, {name}!"


def format_names(names: list[str], greeting: str = "Hello") -> str:
    """Return a space-separated list of formatted greetings.

    Args:
        names: The names to greet.
        greeting: The greeting word to use. Defaults to "Hello".

    Returns:
        A string of the form "{greeting}, {name1}! {greeting}, {name2}!".

    Raises:
        TypeError: If ``names`` is not a list, contains non-str elements,
            or if ``greeting`` is not a str.
    """
    if not isinstance(names, list):
        raise TypeError("names must be a list")
    if not isinstance(greeting, str):
        raise TypeError("greeting must be a str")
    for name in names:
        if not isinstance(name, str):
            raise TypeError("names must contain only str elements")
    return " ".join(format_greeting(name, greeting) for name in names)


def format_farewell(name: str, farewell: str = "Goodbye") -> str:
    """Return a formatted farewell string for the given name.

    Args:
        name: The name to farewell.
        farewell: The farewell word to use. Defaults to "Goodbye".

    Returns:
        A string of the form "{farewell}, {name}!".

    Raises:
        TypeError: If ``name`` or ``farewell`` is not a str.
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(farewell, str):
        raise TypeError("farewell must be a str")
    return f"{farewell}, {name}!"


def format_welcome(name: str, welcome: str = "Welcome") -> str:
    """Return a formatted welcome string for the given name.

    Args:
        name: The name to welcome.
        welcome: The welcome word to use. Defaults to "Welcome".

    Returns:
        A string of the form "{welcome}, {name}!".

    Raises:
        TypeError: If ``name`` or ``welcome`` is not a str.
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(welcome, str):
        raise TypeError("welcome must be a str")
    return f"{welcome}, {name}!"


def format_thanks(name: str, thanks: str = "Thanks") -> str:
    """Return a formatted thanks string for the given name.

    Args:
        name: The name to thank.
        thanks: The thanks word to use. Defaults to "Thanks".

    Returns:
        A string of the form "{thanks}, {name}!".

    Raises:
        TypeError: If ``name`` or ``thanks`` is not a str.
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(thanks, str):
        raise TypeError("thanks must be a str")
    return f"{thanks}, {name}!"


def format_congrats(name: str, congrats: str = "Congratulations") -> str:
    """Return a formatted congratulations string for the given name.

    Args:
        name: The name to congratulate.
        congrats: The congratulations word to use. Defaults to "Congratulations".

    Returns:
        A string of the form "{congrats}, {name}!".

    Raises:
        TypeError: If ``name`` or ``congrats`` is not a str.
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(congrats, str):
        raise TypeError("congrats must be a str")
    return f"{congrats}, {name}!"


def format_apology(name: str, apology: str = "Sorry") -> str:
    """Return a formatted apology string for the given name.

    Args:
        name: The name to apologize to.
        apology: The apology word to use. Defaults to "Sorry".

    Returns:
        A string of the form "{apology}, {name}!".

    Raises:
        TypeError: If ``name`` or ``apology`` is not a str.
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(apology, str):
        raise TypeError("apology must be a str")
    return f"{apology}, {name}!"


def format_birthday_wish(name: str, wish: str = "Happy Birthday") -> str:
    """Return a formatted birthday wish for the given name.

    Args:
        name: The name to wish.
        wish: The wish phrase to use. Defaults to "Happy Birthday".

    Returns:
        A string of the form "{wish}, {name}!".

    Raises:
        TypeError: If ``name`` or ``wish`` is not a str.
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(wish, str):
        raise TypeError("wish must be a str")
    return f"{wish}, {name}!"


def multi_greet(names: list[str], greeting: str = "Hello") -> dict[str, str]:
    """Return a dictionary mapping names to their greetings.

    Args:
        names: The names to greet.
        greeting: The greeting word to use. Defaults to "Hello".

    Returns:
        A dict mapping each name to ``format_greeting(name, greeting)``.

    Raises:
        TypeError: If ``names`` is not a list or contains non-str elements,
            or if ``greeting`` is not a str.
    """
    if not isinstance(names, list):
        raise TypeError("names must be a list")
    if not isinstance(greeting, str):
        raise TypeError("greeting must be a str")
    for name in names:
        if not isinstance(name, str):
            raise TypeError("names must contain only str elements")
    return {name: format_greeting(name, greeting) for name in names}


def format_encouragement(name: str, message: str = "You've got this") -> str:
    """Return a formatted encouragement string for the given name.

    Args:
        name: The name to encourage.
        message: The encouragement message to use. Defaults to "You've got this".

    Returns:
        A string of the form "{name}, {message}!".

    Raises:
        TypeError: If ``name`` or ``message`` is not a str.

    Examples:
        >>> format_encouragement("Alice")
        "Alice, You've got this!"
        >>> format_encouragement("Bob", "Keep going")
        'Bob, Keep going!'
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(message, str):
        raise TypeError("message must be a str")
    return f"{name}, {message}!"


def format_good_luck(name: str, wish: str = "Good luck") -> str:
    """Return a formatted good luck wish for the given name.

    Args:
        name: The name to wish luck to.
        wish: The wish phrase to use. Defaults to "Good luck".

    Returns:
        A string of the form "{wish}, {name}!".

    Raises:
        TypeError: If ``name`` or ``wish`` is not a str.

    Examples:
        >>> format_good_luck("Alice")
        'Good luck, Alice!'
        >>> format_good_luck("Bob", "Best of luck")
        'Best of luck, Bob!'
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(wish, str):
        raise TypeError("wish must be a str")
    return f"{wish}, {name}!"


def format_warning(name: str, message: str = "Warning") -> str:
    """Return a formatted warning string for the given name.

    Args:
        name: The name to address.
        message: The warning message to use. Defaults to "Warning".

    Returns:
        A string of the form "{name}, {message}!".

    Raises:
        TypeError: If ``name`` or ``message`` is not a str.

    Examples:
        >>> format_warning("Alice")
        'Alice, Warning!'
        >>> format_warning("Bob", "Disk full")
        'Bob, Disk full!'
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(message, str):
        raise TypeError("message must be a str")
    return f"{name}, {message}!"


def format_error(name: str, message: str = "Error") -> str:
    """Return a formatted error string for the given name.

    Args:
        name: The name to address.
        message: The error message to use. Defaults to "Error".

    Returns:
        A string of the form "{name}, {message}!".

    Raises:
        TypeError: If ``name`` or ``message`` is not a str.

    Examples:
        >>> format_error("Alice")
        'Alice, Error!'
        >>> format_error("Bob", "Connection failed")
        'Bob, Connection failed!'
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(message, str):
        raise TypeError("message must be a str")
    return f"{name}, {message}!"


def format_info(name: str, message: str = "Info") -> str:
    """Return a formatted info string for the given name.

    Args:
        name: The name to address.
        message: The info message to use. Defaults to "Info".

    Returns:
        A string of the form "{name}, {message}!".

    Raises:
        TypeError: If ``name`` or ``message`` is not a str.

    Examples:
        >>> format_info("Alice")
        'Alice, Info!'
        >>> format_info("Bob", "Deployment complete")
        'Bob, Deployment complete!'
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(message, str):
        raise TypeError("message must be a str")
    return f"{name}, {message}!"


def format_success(name: str, message: str = "Success") -> str:
    """Return a formatted success string for the given name.

    Args:
        name: The name to address.
        message: The success message to use. Defaults to "Success".

    Returns:
        A string of the form "{name}, {message}!".

    Raises:
        TypeError: If ``name`` or ``message`` is not a str.

    Examples:
        >>> format_success("Alice")
        'Alice, Success!'
        >>> format_success("Bob", "Build passed")
        'Bob, Build passed!'
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(message, str):
        raise TypeError("message must be a str")
    return f"{name}, {message}!"
