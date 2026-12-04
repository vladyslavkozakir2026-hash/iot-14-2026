PAIRS = {"}": "{", "]": "["}


def _handle_string_char(char: str, *, escape: bool) -> tuple[bool, bool, str | None]:
    if escape:
        return True, False, None
    if char == "\\":
        return True, True, None
    if char == '"':
        return False, False, '"'
    return True, False, None


def _handle_closing_bracket(
    char: str,
    index: int,
    stack: list[str],
    last_significant: str,
) -> str | None:
    if last_significant in ",:":
        return f"Помилка на позиції {index}: некоректний символ '{last_significant}' перед '{char}'"
    if not stack:
        return f"Помилка на позиції {index}: зайва закриваюча дужка '{char}'"
    if stack.pop() != PAIRS[char]:
        return f"Не та дужка '{char}' на позиції {index}"
    return None


def _handle_structural_char(
    char: str,
    index: int,
    stack: list[str],
    last_significant: str,
) -> tuple[str | None, bool, str]:
    error: str | None = None
    entered_string = False
    new_last = char

    if char == '"':
        new_last = last_significant
        if last_significant not in "{[,:":
            error = f"Помилка на позиції {index}: неочікувані лапки після '{last_significant}'"
        else:
            entered_string = True
    elif char in "{[":
        stack.append(char)
    elif char in "]}":
        error = _handle_closing_bracket(char, index, stack, last_significant)
    elif char == ":":
        if last_significant != '"':
            error = f"Помилка на позиції {index}: перед ':' має стояти ключ у лапках"
    elif char == "," and last_significant in "{[:,":
        error = f"Помилка на позиції {index}: зайва кома після '{last_significant}'"

    return error, entered_string, new_last


def validate_json_structure(text: str) -> tuple[bool, str]:
    cleaned = text.strip()

    if not cleaned:
        return False, "Помилка: JSON-текст порожній."

    if cleaned[0] not in "{[" or cleaned[-1] not in "]}":
        return (
            False,
            "Помилка: JSON має починатися з '{' або '[' і закінчуватися '}' або ']'.",
        )

    stack: list[str] = []
    in_string = False
    escape = False
    last_significant = ""

    for index, char in enumerate(cleaned):
        if in_string:
            in_string, escape, updated_last = _handle_string_char(char, escape=escape)
            if updated_last is not None:
                last_significant = updated_last
            continue

        if char.isspace():
            continue

        error, in_string, last_significant = _handle_structural_char(
            char,
            index,
            stack,
            last_significant,
        )
        if error:
            return False, error

    if in_string:
        return False, "Незакриті лапки"
    if stack:
        return False, f"Залишилися незакриті дужки: {stack}"

    return True, "ОК"
