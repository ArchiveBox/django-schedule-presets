from typing import ClassVar

from django import forms

from .schedule_util import validate_schedule


class ScheduleWidget(forms.TextInput):
    """Include `{{ form.media }}` for the [schedule controls](django_schedule_presets/static/django_schedule_presets/schedule-presets.js). The [form field](django_schedule_presets/widgets.py) shows the relevant day and time choices for each frequency. **Advanced** reveals the editable expression."""

    template_name = "django_schedule_presets/schedule.html"

    class Media:
        css: ClassVar = {"all": ["django_schedule_presets/schedule-presets.css"]}
        js: ClassVar = [forms.Script("django_schedule_presets/schedule-presets.js", defer=True)]


class ScheduleField(forms.CharField):
    """Accept a preset, a cron expression or an interval. After validation, `cleaned_data` contains the schedule.
    Set `normalize=False` to keep a preset name instead of converting it to cron.

    - `ScheduleField().clean("weekly")` returns `"0 0 * * 0"` for a scheduler that accepts cron.
    - `ScheduleField(normalize=False).clean("weekly")` keeps `"weekly"` for a readable schedule.
    - `ScheduleField(required=False)` accepts a blank schedule.
    """

    widget = ScheduleWidget

    def __init__(self, *, normalize=True, **kwargs):
        self.normalize = normalize
        super().__init__(**kwargs)

    def clean(self, value):
        value = super().clean(value)
        if not value:
            return value
        try:
            normalized = validate_schedule(value)
        except ValueError as error:
            raise forms.ValidationError(str(error)) from error
        return normalized if self.normalize else value
