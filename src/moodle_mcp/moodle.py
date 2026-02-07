from enum import Enum

import requests
from glom import delete

from .logger import logger
from .utils import getenv

MOODLE_URL = getenv("MOODLE_URL")
MOODLE_TOKEN = getenv("MOODLE_TOKEN")


class APIFunction(Enum):
    core_calendar_get_calendar_upcoming_view = (
        "core_calendar_get_calendar_upcoming_view"
    )


# Fields not needed for specific API functions
# Using `glom` to extract fields not needed
DELETE_FIELDS = {
    APIFunction.core_calendar_get_calendar_upcoming_view: [
        "events.*.course.courseimage"
    ]
}


def get_moodle_api_data(function: APIFunction, use_original_data=True):
    # Check if running in test mode with mock data
    test_mode = getenv("TEST_MODE", "false").lower() == "true"

    if test_mode:
        # Return mock data for testing
        logger.info(f"Using mock data for `{function.value}` in test mode")
        return {
            "events": [
                {
                    "id": 1,
                    "name": "Test Event 1",
                    "formattedtime": "Today, 10:00 AM",
                    "url": "https://example.com/event/1",
                    "description": "This is a test event for demonstration",
                    "popupname": "Test Event 1",
                    "course": {
                        "id": 1,
                        "fullname": "Test Course",
                        "courseimage": ""
                    }
                },
                {
                    "id": 2,
                    "name": "Test Event 2",
                    "formattedtime": "Tomorrow, 2:00 PM",
                    "url": "https://example.com/event/2",
                    "description": "Another test event",
                    "popupname": "Test Event 2",
                    "course": {
                        "id": 2,
                        "fullname": "Another Course",
                        "courseimage": ""
                    }
                }
            ]
        }

    params = {
        "wstoken": MOODLE_TOKEN,
        "wsfunction": function.value,
        "moodlewsrestformat": "json",
    }

    logger.info(f"Getting moodle data for `{function.value}`")
    rsp = requests.get(MOODLE_URL, params=params)

    data = rsp.json()

    if use_original_data:
        return data

    for field_path in DELETE_FIELDS.get(function, []):
        delete(data, field_path)

    return data