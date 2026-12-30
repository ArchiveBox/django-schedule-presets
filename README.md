# django-schedule-presets

[![Tests](https://github.com/ArchiveBox/django-schedule-presets/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-schedule-presets/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

📅 Add daily and weekly shortcuts to a Django form. The schedule stays editable, so you can also type a cron expression or an interval like `48h`. The [built-in aliases](django_schedule_presets/schedule_util.py) range from minutely to yearly.

![Daily schedule in a Django form](docs/images/daily.png)

```sh
uv add git+https://github.com/ArchiveBox/django-schedule-presets.git
```

```mermaid
flowchart LR
    A["Weekly shortcut"] --> B["Editable schedule"]
    C["Cron or interval"] --> B
    B --> D["Next run"]
```

Add `"django_schedule_presets"` to `INSTALLED_APPS` and render `{{ form.media }}` with your form to load the widget’s CSS and JavaScript.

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

Click a shortcut or press Enter on it to fill the field and return focus to the input. The weekly preset resolves to midnight on Sunday.

![Weekly schedule and next run on mobile](docs/images/weekly.png)

Calculate the next run after a given time with `next_run_for_schedule`.

```python
from django.utils import timezone
from django_schedule_presets.schedule_util import next_run_for_schedule

if form.is_valid():
    next_run = next_run_for_schedule(form.cleaned_data["schedule"], timezone.now())
```
