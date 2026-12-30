from typing import ClassVar

from django import forms
from django.utils.html import format_html

from .schedule_util import validate_schedule


class ScheduleWidget(forms.TextInput):
    """Editable schedule with local, non-submitting alias shortcuts."""

    class Media:
        css: ClassVar = {"all": ["django_schedule_presets/schedule-presets.css"]}
        js: ClassVar = [forms.Script("django_schedule_presets/schedule-presets.js", defer=True)]

    def render(self, name, value, attrs=None, renderer=None):
        input_html = super().render(name, value, attrs, renderer)
        return format_html(
            '<span class="schedule-presets">{}'
            '<span class="schedule-presets-shortcuts" role="group" aria-label="Schedule shortcuts">'
            '<button type="button" data-schedule-preset="daily" aria-label="Set schedule to daily">[daily]</button>'
            '<button type="button" data-schedule-preset="weekly" aria-label="Set schedule to weekly">[weekly]</button>'
            "</span></span>",
            input_html,
        )


class ScheduleField(forms.CharField):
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
