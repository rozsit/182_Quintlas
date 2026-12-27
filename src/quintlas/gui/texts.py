"""Short English texts for dates."""

from datetime import date, datetime

_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def short_date(moment: datetime, today: date | None = None) -> str:
    """'today 13:40', 'yesterday 9:05', '25 Dec' or '25 Dec 2025'."""
    today = today or date.today()
    days_ago = (today - moment.date()).days
    if days_ago in (0, 1):
        return f"{('today', 'yesterday')[days_ago]} {moment.hour}:{moment.minute:02}"
    text = f"{moment.day} {_MONTHS[moment.month - 1]}"
    return text if moment.year == today.year else f"{text} {moment.year}"
