# django-schedule-presets

[![Tests](https://github.com/ArchiveBox/django-schedule-presets/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-schedule-presets/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

📅 **Set a recurring schedule and check the next run time in a Django form.**

- Choose hourly, daily or weekly repeats.
- Pick a weekday and time.
- Repeat every 2 to 12 weeks.
- Enter custom schedules under **Advanced** with the [Cron Format Helper](https://crontab.guru/).
- Check for invalid dates before saving.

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
![Next run after a four-week interval](https://raw.githubusercontent.com/ArchiveBox/django-schedule-presets/main/docs/images/four-weeks.png)

**Weekly → Monday → 03:00** · `0 3 * * 1`

![Checking the next Monday import at 3 a.m. UTC on a phone](https://raw.githubusercontent.com/ArchiveBox/django-schedule-presets/main/docs/images/monday.png)

**Weekdays at 8:15 a.m.** · `15 8 * * 1-5`

![Custom weekday schedule with the Cron Format Helper](https://raw.githubusercontent.com/ArchiveBox/django-schedule-presets/main/docs/images/cron.png)

![The schedule field rejects February 31 and suggests valid formats](https://raw.githubusercontent.com/ArchiveBox/django-schedule-presets/main/docs/images/invalid.png)

[Django field validation](https://docs.djangoproject.com/en/5.2/ref/forms/validation/) · croniter ([PyPI](https://pypi.org/project/croniter/), [GitHub](https://github.com/pallets-eco/croniter))

[ArchiveBox import schedule form](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/importers/forms.py) · [Scheduled imports](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/importers/service.py)

## API Reference

[`normalize_schedule`](#normalize_schedule) · [`validate_schedule`](#validate_schedule) · [`next_run_for_schedule`](#next_run_for_schedule) · [`ScheduleWidget`](#schedulewidget) · [`ScheduleField`](#schedulefield)

### `normalize_schedule`

[`from django_schedule_presets.schedule_util import normalize_schedule`](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/schedule_util.py#L26)

```python
def normalize_schedule(schedule: str) -> str: ...
```

Trim the schedule and expand a name like `weekly` into a cron expression. Blank input raises `ValueError`.

### `validate_schedule`

[`from django_schedule_presets.schedule_util import validate_schedule`](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/schedule_util.py#L35)

```python
def validate_schedule(schedule: str) -> str: ...
```

Return the normalized schedule if it has a future run time. Invalid expressions raise `ValueError`.

### `next_run_for_schedule`

[`from django_schedule_presets.schedule_util import next_run_for_schedule`](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/schedule_util.py#L49)

```python
def next_run_for_schedule(schedule: str, after: datetime) -> datetime: ...
```

Calculate the next run from a schedule and a starting time. Calendar schedules follow local clock time. A
fixed interval such as `48h` stays 48 hours apart across daylight saving changes. The application’s scheduler
starts the job when it’s due.

### `ScheduleWidget`

[`from django_schedule_presets.widgets import ScheduleWidget`](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/widgets.py#L8)

```python
class ScheduleWidget(forms.TextInput): ...
```

Include `{{ form.media }}` for the [schedule controls](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/static/django_schedule_presets/schedule-presets.js). The [form field](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/widgets.py) shows the relevant day and time choices for each frequency. **Advanced** reveals the editable expression.

### `ScheduleField`

[`from django_schedule_presets.widgets import ScheduleField`](https://github.com/ArchiveBox/django-schedule-presets/blob/main/django_schedule_presets/widgets.py#L18)

```python
class ScheduleField(forms.CharField):
    def __init__(self, *, normalize=True, **kwargs): ...

    def clean(self, value): ...
```

Accept a preset, a cron expression or an interval. After validation, `cleaned_data` contains the schedule.
Set `normalize=False` to keep a preset name instead of converting it to cron.

- `ScheduleField().clean("weekly")` returns `"0 0 * * 0"` for a scheduler that accepts cron.
- `ScheduleField(normalize=False).clean("weekly")` keeps `"weekly"` for a readable schedule.
- `ScheduleField(required=False)` accepts a blank schedule.
