from datetime import UTC, datetime, timedelta
from os import environ
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from django import forms
from django.shortcuts import render
from django.urls import path
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from django_schedule_presets.schedule_util import next_run_for_schedule, validate_schedule
from django_schedule_presets.widgets import ScheduleField


class ScheduleForm(forms.Form):
    schedule = ScheduleField()


def test_schedule_field():
    assert ScheduleField(required=False).clean("") == ""
    assert ScheduleField(normalize=False).clean(" daily ") == "daily"
    assert ScheduleField().clean("weekly") == "0 0 * * 0"
    with pytest.raises(forms.ValidationError):
        ScheduleField().clean("0h")


def schedule(request):
    form = ScheduleForm(request.GET or None)
    next_run = next_run_for_schedule(form.cleaned_data["schedule"], timezone.now()) if form.is_valid() else None
    return render(request, "schedule.html", {"form": form, "next_run": next_run})


urlpatterns = [path("", schedule)]


def test_schedule_widget_preserves_field_and_media():
    form = ScheduleForm(prefix="first", initial={"schedule": "0 */6 * * *"})
    assert isinstance(form.fields["schedule"].widget, forms.TextInput)
    html = str(form["schedule"])
    assert 'name="first-schedule"' in html and 'id="id_first-schedule"' in html and 'value="0 */6 * * *"' in html
    assert html.count('type="button"') == 2
    media = str(form.media + ScheduleForm(prefix="second").media)
    assert media.count("schedule-presets.js") == media.count("schedule-presets.css") == 1


def test_next_run_for_schedule():
    after = datetime(2026, 3, 7, 12, tzinfo=ZoneInfo("America/Los_Angeles"))
    assert validate_schedule(" Daily ") == "0 0 * * *"
    assert validate_schedule("weekly") == "0 0 * * 0"
    assert next_run_for_schedule("weekly", after) == after.replace(day=8, hour=0)
    assert next_run_for_schedule("0 */6 * * *", after) == after.replace(hour=18)
    assert next_run_for_schedule("48h", after).astimezone(UTC) == after.astimezone(UTC) + timedelta(hours=48)
    with pytest.raises(ValueError):
        validate_schedule("0h")
    with pytest.raises(ValueError, match="Invalid schedule"):
        validate_schedule("0 0 31 2 *")
    assert validate_schedule("0 0 29 2 *") == "0 0 29 2 *"


def test_schedule_shortcuts_overwrite_without_submitting(live_server):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 600, "height": 400})
        url = f"{live_server.url}/"
        page.goto(url)
        expect(page.get_by_role("link", name="Django news")).to_have_attribute("href", "https://www.djangoproject.com/rss/weblog/")
        field = page.get_by_label("Schedule:", exact=True)
        field.fill("0 */6 * * *")
        for preset in ("daily", "weekly"):
            shortcut = page.get_by_role("button", name=f"Set schedule to {preset}")
            if preset == "daily":
                shortcut.click()
            else:
                page.set_viewport_size({"width": 390, "height": 844})
                shortcut.press("Enter")
            expect(field).to_have_value(preset)
            expect(field).to_be_focused()
            assert page.url == url
            buttons = page.get_by_role("group").bounding_box()
            assert buttons["y"] + buttons["height"] <= field.bounding_box()["y"]
            assert 0 <= buttons["x"] < buttons["x"] + buttons["width"] <= page.viewport_size["width"]
            page.get_by_role("button", name="Check schedule").click()
            expect(page.locator("output")).to_contain_text("Next run")
            expect(field).to_have_value(preset)
            if screenshots := environ.get("SCREENSHOT_DIR"):
                page.locator("form").screenshot(path=Path(screenshots) / f"{preset}.png")
            page.goto(url)
        field.fill("0h")
        page.get_by_role("button", name="Check schedule").click()
        expect(page.locator(".errorlist")).to_contain_text("Invalid schedule")
        field.fill("0 0 31 2 *")
        page.get_by_role("button", name="Check schedule").click()
        expect(page.locator(".errorlist")).to_contain_text("Invalid schedule")
        if screenshots:
            page.locator("form").screenshot(path=Path(screenshots) / "invalid.png")
        field.fill("0 3 * * 1")
        page.get_by_role("button", name="Check schedule").click()
        expect(page.locator("output")).to_contain_text("Mon,")
        expect(field).to_have_value("0 3 * * 1")
        if screenshots:
            page.locator("form").screenshot(path=Path(screenshots) / "monday.png")
        browser.close()
