"""
Date and Time tool — returns current system date/time information.
"""

from datetime import datetime
import platform
from .base_tool import BaseTool


class DateTimeTool(BaseTool):
    name = "get_datetime"
    description = "Get the current date, time, day of week, and timezone information."
    parameters_schema = {
        "type": "object",
        "properties": {
            "format": {
                "type": "string",
                "description": "Optional: 'date', 'time', 'full', or 'iso'. Default is 'full'.",
                "enum": ["date", "time", "full", "iso"],
            }
        },
        "required": [],
    }

    def execute(self, format: str = "full", **kwargs) -> dict:
        now = datetime.now()
        utc_now = datetime.utcnow()

        data = {
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "day_of_week": now.strftime("%A"),
            "month": now.strftime("%B"),
            "year": now.year,
            "iso": now.isoformat(),
            "utc_iso": utc_now.isoformat() + "Z",
            "timestamp": now.timestamp(),
            "platform": platform.system(),
        }

        if format == "date":
            message = f"Today is {data['day_of_week']}, {data['date']}"
        elif format == "time":
            message = f"Current time is {data['time']}"
        elif format == "iso":
            message = data["iso"]
        else:
            message = (
                f"Current date and time: {data['day_of_week']}, {data['date']} "
                f"at {data['time']}"
            )

        return {"success": True, "result": data, "message": message}
