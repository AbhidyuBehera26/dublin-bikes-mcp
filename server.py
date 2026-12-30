import csv
import json
import math
import os
from mcp.server import MCPServer

mcp = MCPServer(
    "dublin-bikes",
    instructions="Read-only tools for Dublin Bikes stations: average % full and number of docks, Jan-Jun 2026.",
)

CSV_PATH = os.path.join(os.path.dirname(__file__), "station_summary.csv")
MAX_RESULTS = 20

# rough box around Dublin so people can't send random coordinates
MIN_LAT, MAX_LAT = 53.20, 53.45
MIN_LON, MAX_LON = -6.45, -6.05


def load_stations():
    stations = []
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            stations.append({
                "id": int(row["STATION_ID"]),
                "name": row["NAME"],
                "capacity": int(row["CAPACITY"]),
                "pct_full": round(float(row["AVG_PCT_FULL"]), 1),
                "lat": float(row["LAT"]),
                "lon": float(row["LON"]),
            })
    return stations


# load once when the server starts, not on every call
STATIONS = load_stations()


def dist_km(lat1, lon1, lat2, lon2):
    # haversine formula
    r = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return r * 2 * math.asin(math.sqrt(a))


def check_n(n):
    if n < 1 or n > MAX_RESULTS:
        raise ValueError(f"n must be between 1 and {MAX_RESULTS}")


# plain functions so pytest can test them without MCP

def find_station_logic(name, limit=5):
    name = name.strip()
    if len(name) == 0 or len(name) > 50:
        raise ValueError("name must be 1-50 characters")
    if limit < 1 or limit > len(STATIONS):
        raise ValueError(f"limit must be between 1 and {len(STATIONS)}")
    matches = []
    for s in STATIONS:
        if name.lower() in s["name"].lower():
            matches.append(s)
    return matches[:limit]


def emptiest_logic(n):
    check_n(n)
    sorted_st = sorted(STATIONS, key=lambda s: s["pct_full"])
    return sorted_st[:n]

def fullest_logic(n):
    check_n(n)
    # same as emptiest, but highest % full first
    sorted_st = sorted(STATIONS, key=lambda s: s["pct_full"], reverse=True)
    return sorted_st[:n]


def near_logic(lat, lon, n):
    check_n(n)
    if not (MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON):
        raise ValueError("location must be in the Dublin area")
    results = []
    for s in STATIONS:
        temp = dict(s)  # copy so we don't change the shared list
        temp["km_away"] = round(dist_km(lat, lon, s["lat"], s["lon"]), 2)
        results.append(temp)
    results.sort(key=lambda s: s["km_away"])
    return results[:n]


# MCP tools: the model reads these docstrings to decide what to call

@mcp.tool()
def find_station(name: str, limit: int = 5) -> list:
    """Find Dublin Bikes stations whose name contains the given text (not case sensitive).
    Returns up to limit stations (default 5) with average % full (Jan-Jun 2026) and number of docks. Read-only."""
    return find_station_logic(name, limit)


@mcp.tool()
def emptiest_stations(n: int = 5) -> list:
    """Return the n Dublin Bikes stations with the lowest average % full (Jan-Jun 2026),
    with number of docks. n must be 1-20. Read-only."""
    return emptiest_logic(n)


@mcp.tool()
def stations_near(lat: float, lon: float, n: int = 3) -> list:
    """Return the n Dublin Bikes stations closest to a point in Dublin, with distance in km,
    average % full and number of docks. n must be 1-20. Read-only."""
    return near_logic(lat, lon, n)

@mcp.tool()
def fullest_stations(n: int = 5) -> list:
    """Return the n Dublin Bikes stations with the highest average % full (Jan-Jun 2026),
    with number of docks. Useful for finding where bikes are usually easy to get
    but docks may be hard to find. n must be 1-20. Read-only."""
    return fullest_logic(n)


@mcp.resource("dublin-bikes://stations", mime_type="application/json")
def all_stations() -> str:
    """All Dublin Bikes stations with average % full (Jan-Jun 2026), capacity, and coordinates."""
    return json.dumps(STATIONS)


@mcp.prompt()
def plan_bike_trip(origin: str, destination: str) -> str:
    """Plan a Dublin Bikes trip from origin to destination."""
    return (
        f"Plan a Dublin Bikes trip from '{origin}' to '{destination}'. "
        "Use find_station or stations_near to check stations near both locations. "
        "For pickup near the origin, prefer stations with a higher average % full so bikes are likely available. "
        "For drop-off near the destination, prefer stations with a lower average % full so empty docks are likely available. "
        "Include station names, capacities, and average % full in your recommendation."
    )


# used when hosting online: uvicorn server:app
app = mcp.streamable_http_app()

if __name__ == "__main__":
    # local mode for Claude Desktop (stdio)
    mcp.run()