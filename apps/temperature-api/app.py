import random
import uvicorn
from fastapi import FastAPI, Query
from datetime import datetime, timezone

app = FastAPI(title="Temperature API", version="1.0.0")

LOCATION_BY_SENSOR = {
    "1": "Living Room",
    "2": "Bedroom",
    "3": "Kitchen"
}

SENSOR_BY_LOCATION = {v: k for k, v in LOCATION_BY_SENSOR.items()}

@app.get("/temperature")
async def get_temperature(
    location: str = Query(None, description="Название комнаты"),
    sensorID: str = Query(None, description="Идентификатор датчика"),
):
    """
    Возвращает случайную температуру.

    - Если передан location, но нет sensorID → sensorID подставляется по location.
    - Если передан sensorID, но нет location → location подставляется по sensorID.
    - Если не передано ничего → значения по умолчанию.
    """
    if sensorID is not None and location is None:
        location = LOCATION_BY_SENSOR.get(sensorID, "Unknown")
        if location == "Unknown":
            sensorID = "0"
    elif location is not None and sensorID is None:
        sensorID = SENSOR_BY_LOCATION.get(location, "0")
        if sensorID == "0":
            location = "Unknown"
    else:
        location = "Unknown"
        sensorID = "0"

    return {
        "location": location,
        "sensor_id": sensorID,
        "value": round(random.uniform(-30.0, 40.0), 1),
        "unit": "°C",
        "status": "active",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "description": ""
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8081)