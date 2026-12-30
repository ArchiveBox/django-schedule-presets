# django-schedule-presets

[![Tests](https://github.com/ArchiveBox/django-schedule-presets/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-schedule-presets/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

📅 Add daily and weekly shortcuts to a Django form. People can also enter a calendar schedule or a fixed interval. The library validates the schedule and calculates the next run time for your app’s scheduler.

![Checking when the next daily import of Django news would run](docs/images/daily.png)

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
   from django_schedule_presets.widgets import ScheduleWidget
   from django_schedule_presets.schedule_util import validate_schedule


   class ScheduleForm(forms.Form):
       schedule = forms.CharField(widget=ScheduleWidget)

       def clean_schedule(self):
           try:
               return validate_schedule(self.cleaned_data["schedule"])
           except ValueError as error:
               raise forms.ValidationError(str(error)) from error
   ```

4. **[Form template](tests/templates/schedule.html)**

   ```django
   {{ form.media }}
   {{ form.schedule.errors }}
   {{ form.schedule }}
   ```

5. **`views.py` · [Next run](tests/test_schedule_presets.py) after form validation**

   ```python
   from django.utils import timezone
   from django_schedule_presets.schedule_util import next_run_for_schedule

   next_run = next_run_for_schedule(form.cleaned_data["schedule"], timezone.now())
   ```

```mermaid
flowchart LR
    A["Weekly shortcut"] --> B["Editable schedule"]
    C["Cron or interval"] --> B
    B --> D["Next run"]
```

- **Daily** means midnight each day. **Weekly** means midnight on Sunday.
- [Built-in names](django_schedule_presets/schedule_util.py) range from `minutely` to `yearly`.

![Weekly schedule and next run on mobile](docs/images/weekly.png)

- **Cron** specifies calendar times. `0 3 * * 1` means every Monday at 3 a.m.
- **Intervals** count elapsed hours. `48h` means 48 hours after the starting time, including across daylight saving changes.

![Checking the next Monday import at 3 a.m. UTC on a phone](docs/images/monday.png)

[Django field validation](https://docs.djangoproject.com/en/5.2/ref/forms/validation/) · [ArchiveBox schedules](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/importers/forms.py) · croniter ([PyPI](https://pypi.org/project/croniter/), [GitHub](https://github.com/pallets-eco/croniter))
