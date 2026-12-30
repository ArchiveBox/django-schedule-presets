"""### `ScheduleWidget`

Django renders this [text input](django_schedule_presets/widgets.py) for `ScheduleField`.
Include `{{ form.media }}` to load the [shortcut buttons](django_schedule_presets/static/django_schedule_presets/schedule-presets.js).
Selecting a preset fills the input, fires `input` and `change` events, and returns focus to the
field so the user can edit the schedule before submitting.
"""
