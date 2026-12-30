# django-schedule-presets

[![Tests](https://github.com/ArchiveBox/django-schedule-presets/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-schedule-presets/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

📅 Your team reviews new [Django announcements](https://www.djangoproject.com/weblog/) every Monday. When should your app check the news feed? A dropdown works if everyone chooses either daily or weekly. To catch weekend posts before the meeting, the editor needs to pick a time on Monday and check the next import date.

This Django form gives the editor **daily** and **weekly** shortcuts and an editable text box. The form checks the schedule and calculates the next date. Pass that date to the part of your app that runs imports.

![Checking when the next daily import of Django news would run](docs/images/daily.png)

```sh
uv add git+https://github.com/ArchiveBox/django-schedule-presets.git
```

```mermaid
flowchart LR
    A["Weekly shortcut"] --> B["Editable schedule"]
    C["Cron or interval"] --> B
    B --> D["Next run"]
```

Add `"django_schedule_presets"` to `INSTALLED_APPS` in your Django project’s `settings.py`. The **widget** draws the input and shortcuts. Django calls `clean_schedule()` to check the submitted text and display an error if the schedule is invalid.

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

In the [example template](tests/templates/schedule.html), `{{ form.media }}` loads the styles and scripts and `{{ form.as_div }}` displays the form fields. Click a shortcut or press Enter on it to fill the field. **Weekly** means midnight on Sunday. You can also type any of the [built-in names](django_schedule_presets/schedule_util.py), from `minutely` to `yearly`.

![Weekly schedule and next run on mobile](docs/images/weekly.png)

For a Monday import, type `0 3 * * 1`. This is a **cron expression**, a calendar rule giving the minute, hour, day of the month, month and weekday. The two stars match every date and month, and `1` selects Monday. The [example form](tests/test_schedule_presets.py) shows the next run at 3 a.m. UTC.

![Checking the next Monday import at 3 a.m. UTC on a phone](docs/images/monday.png)

For a fixed delay, enter `48h` to count 48 elapsed hours from the starting time. Here the server reads the submitted form and calculates the next run from the current time.

```python
from django.utils import timezone
from django_schedule_presets.schedule_util import next_run_for_schedule

form = ScheduleForm(request.GET or None)
if form.is_valid():
    next_run = next_run_for_schedule(form.cleaned_data["schedule"], timezone.now())
```

[Django’s form validation guide](https://docs.djangoproject.com/en/5.2/ref/forms/validation/) explains how the field gets checked, and [croniter on PyPI](https://pypi.org/project/croniter/) ([GitHub](https://github.com/pallets-eco/croniter)) handles the calendar calculations. See [ArchiveBox’s importer form](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/importers/forms.py) for how an app saves the next run when someone enables an import.
