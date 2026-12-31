from typing import ClassVar

from django import forms

from .schedule_util import validate_schedule


class ScheduleWidget(forms.TextInput):
    template_name = "django_schedule_presets/schedule.html"

    class Media:
        css: ClassVar = {"all": ["django_schedule_presets/schedule-presets.css"]}
        js: ClassVar = [forms.Script("django_schedule_presets/schedule-presets.js", defer=True)]


class ScheduleField(forms.CharField):
    """Use this form field to accept a preset, a cron expression or an interval. The shortcuts update
    the editable schedule without submitting the form.

    When the user submits, Django validates the schedule and places it in `cleaned_data`. Presets expand
    to cron expressions unless you set `normalize=False`.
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
