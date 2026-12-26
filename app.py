
import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field


class BookingRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    id: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    room: str
    start: int
    end: int


class BookingService:
    def __init__(self, config_path="examples/config.json"):
        self.config_path = Path(os.getenv("APP_CONFIG", config_path))

        with open(self.config_path, encoding="utf-8") as file:
            config = json.load(file)

        self.rooms = set(config["rooms"])
        self.bookings = {}
        self.used_ids = set()

    def create_booking(self, booking_id, room, start, end):
        if booking_id in self.used_ids:
            return 409, "duplicate_id"

        if room not in self.rooms:
            return 404, "unknown_room"

        if not (0 <= start < end <= 24):
            return 422, "invalid_interval"

        for booking in self.bookings.values():
            if booking["room"] == room:
                if start < booking["end"] and end > booking["start"]:
                    return 409, "overlap"

        self.bookings[booking_id] = {
            "room": room,
            "start": start,
            "end": end
        }

        self.used_ids.add(booking_id)

        return 201, {"id": booking_id}

    def cancel_booking(self, booking_id):
        if booking_id not in self.bookings:
            return 404, "not_active"

        del self.bookings[booking_id]
        return 204, None

    def get_state(self):
        return {"active_ids": sorted(self.bookings.keys())}


service = BookingService()
app = FastAPI(title="Meeting Room Booking Service")


@app.post("/bookings", status_code=201)
def create_booking(data: BookingRequest):
    status, result = service.create_booking(
        data.id, data.room, data.start, data.end
    )

    if status != 201:
        raise HTTPException(status_code=status, detail=result)

    return result


@app.delete("/bookings/{booking_id}", status_code=204)
def cancel_booking(booking_id: str):
    status, result = service.cancel_booking(booking_id)

    if status != 204:
        raise HTTPException(status_code=status, detail=result)

    return Response(status_code=204)


@app.get("/state")
def get_state():
    return service.get_state()
