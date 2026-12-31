# django-schedule-presets

[![Tests](https://github.com/ArchiveBox/django-schedule-presets/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-schedule-presets/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

📅 **Let people schedule recurring work and check when it will run next.** Use the same Django field for a daily news import, a weekly report or a backup every 48 hours.

- **Daily** and **Weekly** fill the input and keep it editable. People can adjust the time before saving.
- **Calendar schedules** use cron, a short expression for dates and times. `0 3 * * 1` means Monday at 3 a.m.
- **Intervals** count elapsed hours. A `48h` backup stays 48 hours apart across daylight saving changes.
- **Validation** checks that a future run exists. February 31 triggers a form error. February 29 is valid.

![Checking when the next daily import of Django news would run](https://raw.githubusercontent.com/ArchiveBox/django-schedule-presets/main/docs/images/daily.png)

1. **Install**

   ```sh
   uv add git+https://github.com/ArchiveBox/django-schedule-presets.git
   ```

2. **`settings.py`**

   ```python
   INSTALLED_APPS += ["django_schedule_presets"]
   ```

3. **`forms.py`**

   ```python
   from django import forms
   from django_schedule_presets.widgets import ScheduleField


   class ScheduleForm(forms.Form):
       schedule = ScheduleField()
   ```

4. **[Form template](https://github.com/ArchiveBox/django-schedule-presets/blob/main/tests/templates/schedule.html)**

   ```django
   {{ form.media }}
   {{ form.schedule.errors }}
   {{ form.schedule }}
   ```

5. **`views.py` · [Next run](https://github.com/ArchiveBox/django-schedule-presets/blob/main/tests/test_schedule_presets.py) after form validation**

   ```python
   from django.utils import timezone
   from django_schedule_presets.schedule_util import next_run_for_schedule

   if form.is_valid():
       next_run = next_run_for_schedule(form.cleaned_data["schedule"], timezone.localtime())
   ```

| [Schedule](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/schedule_util.py) | Next run in the starting time’s time zone |
|---|---|
| `minutely` or `hourly` | Start of the next minute or hour |
| `daily` or `weekly` | Midnight each day or each Sunday |
| `monthly` or `yearly` | Midnight on the first day of the month or year |
| `0 */6 * * *` | Midnight, 6 a.m., noon or 6 p.m. |
| `48h` | 48 hours later |

![Weekly schedule and next run on mobile](https://raw.githubusercontent.com/ArchiveBox/django-schedule-presets/main/docs/images/weekly.png)

For a Monday report, enter `0 3 * * 1` and display the next run alongside the form.

![Checking the next Monday import at 3 a.m. UTC on a phone](https://raw.githubusercontent.com/ArchiveBox/django-schedule-presets/main/docs/images/monday.png)

If a date never occurs, the field keeps the submitted schedule visible so the user can correct it.

![The schedule field rejects February 31 and suggests valid formats](https://raw.githubusercontent.com/ArchiveBox/django-schedule-presets/main/docs/images/invalid.png)

[Django field validation](https://docs.djangoproject.com/en/5.2/ref/forms/validation/) · croniter ([PyPI](https://pypi.org/project/croniter/), [GitHub](https://github.com/pallets-eco/croniter))

[ArchiveBox import schedule form](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/importers/forms.py) · [Scheduled imports](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/importers/service.py)

## API Reference

[`ScheduleWidget`](#schedulewidget) · [`next_run_for_schedule`](#next_run_for_schedule) · [`ScheduleField`](#schedulefield)

### `ScheduleWidget`

Django renders this [text input](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/widgets.py) for `ScheduleField`.
Include `{{ form.media }}` to load the [shortcut buttons](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/static/django_schedule_presets/schedule-presets.js).
Selecting a preset fills the input, fires `input` and `change` events, and returns focus to the
field so the user can edit the schedule before submitting.

### `next_run_for_schedule`

[`from django_schedule_presets.schedule_util import next_run_for_schedule`](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/schedule_util.py#L49)

Call from your scheduler with a saved schedule and a starting time. It returns the next run as a datetime.

Cron uses calendar time. An interval such as `48h` counts elapsed hours across clock changes. Your
scheduler stores the result and starts the job when it is due.

`next_run_for_schedule(schedule: str, after: datetime) -> datetime`

### `ScheduleField`

[`from django_schedule_presets.widgets import ScheduleField`](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/widgets.py#L28)

Use this form field to accept a preset, a cron expression or an interval. The daily and weekly buttons
fill the input without submitting the form.

When the user submits, Django validates the schedule and places it in `cleaned_data`. Presets expand
to cron expressions unless you set `normalize=False`.

- `ScheduleField().clean("weekly")` returns `"0 0 * * 0"` for a scheduler that accepts cron.
- `ScheduleField(normalize=False).clean("weekly")` keeps `"weekly"` for a readable schedule.
- `ScheduleField(required=False)` accepts a blank schedule.
