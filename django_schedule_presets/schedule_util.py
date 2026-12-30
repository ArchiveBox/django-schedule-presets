from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta

from croniter import croniter

HOUR_INTERVAL = re.compile(r"([1-9][0-9]{0,5})h")

SCHEDULE_ALIASES: dict[str, str] = {
    "minute": "* * * * *",
    "minutely": "* * * * *",
    "hour": "0 * * * *",
    "hourly": "0 * * * *",
    "day": "0 0 * * *",
    "daily": "0 0 * * *",
    "week": "0 0 * * 0",
    "weekly": "0 0 * * 0",
    "month": "0 0 1 * *",
    "monthly": "0 0 1 * *",
    "year": "0 0 1 1 *",
    "yearly": "0 0 1 1 *",
}


def normalize_schedule(schedule: str) -> str:
    # Trim the schedule and expand a name like `weekly` into a cron expression. Blank input raises `ValueError`.
    normalized = (schedule or "").strip()
    if not normalized:
        raise ValueError("Schedule cannot be empty.")

    return SCHEDULE_ALIASES.get(normalized.lower(), normalized)


def validate_schedule(schedule: str) -> str:
    # Return the normalized schedule if it has a future run time. Invalid expressions raise `ValueError`.
    normalized = normalize_schedule(schedule)
    try:
        # Syntax alone accepts dates like February 31. Check the same calendar
        # calculation the scheduler uses before saving a recurring job.
        next_run_for_schedule(normalized, datetime.now(UTC))
    except ValueError as error:
        raise ValueError(
            "Invalid schedule. Use an interval like '48h', an alias like 'daily', or a cron expression like '0 */6 * * *'.",
        ) from error
    return normalized


def next_run_for_schedule(schedule: str, after: datetime) -> datetime:
    """Call from your scheduler with a saved schedule and a starting time. It returns the next run as a datetime.

    Cron uses calendar time. An interval such as `48h` counts elapsed hours across clock changes. Your
    scheduler stores the result and starts the job when it is due.
    """
    normalized = normalize_schedule(schedule)
    if interval := HOUR_INTERVAL.fullmatch(normalized):
        delay = timedelta(hours=int(interval[1]))
        # Count elapsed hours across month boundaries and daylight-saving changes.
        if after.tzinfo is not None:
            return (after.astimezone(UTC) + delay).astimezone(after.tzinfo)
        return after + delay
    return croniter(normalized, after).get_next(datetime)
