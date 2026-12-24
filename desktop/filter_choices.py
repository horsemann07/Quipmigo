"""Map checkbox selections to the existing renderer-compatible settings."""
LANGUAGE_CHOICES = ('en', 'hi-Latn')
HUMOUR_CHOICES = ('friendly', 'savage')


def selected_choices(value, *, humour=False):
    choices = HUMOUR_CHOICES if humour else LANGUAGE_CHOICES
    valid_all = ('all', 'smart') if humour else ('all',)
    if value in valid_all:
        return choices
    if value in choices:
        return (value,)
    raise ValueError('Invalid dialogue filter')


def filter_value(selected, *, humour=False, smart=True):
    choices = HUMOUR_CHOICES if humour else LANGUAGE_CHOICES
    selected = set(selected)
    if not selected or not selected.issubset(choices):
        raise ValueError('Select at least one valid option')
    if len(selected) == len(choices):
        return 'smart' if humour and smart else 'all'
    return next(iter(selected))


def toggle_choice(selected, choice, checked, *, humour=False):
    """Prevent a click from leaving an empty dialogue pool."""
    choices = HUMOUR_CHOICES if humour else LANGUAGE_CHOICES
    selected = set(selected)
    if not selected or not selected.issubset(choices) or choice not in choices:
        raise ValueError('Invalid dialogue selection')
    if checked:
        selected.add(choice)
    elif len(selected) > 1:
        selected.discard(choice)
    return tuple(c for c in choices if c in selected)
