# Dublin Bikes MCP Server

A student-built **Model Context Protocol (MCP)** server in Python for exploring Dublin Bikes station availability and dock capacity using historical station data (`station_summary.csv`, Jan–Jun 2026).

Built to demonstrate all three core MCP primitives—**Tools**, **Resources**, and **Prompts**—along with automated `pytest` unit tests and GitHub Actions CI.

---

## Project Structure

```text
dublin-bikes-mcp/
├── .github/workflows/tests.yml  # GitHub Actions CI (Python 3.13 + pytest)
├── .gitignore                   # Ignores venv/, __pycache__/, .pytest_cache/
├── server.py                    # MCP server (tools, resource, prompt, logic)
├── station_summary.csv          # Summary dataset for 116 Dublin Bikes stations
├── test_server.py               # 16 pytest unit tests
└── README.md                    # Project documentation
```

---

## MCP Features Implemented

### 1. Tools (`@mcp.tool()`)
| Tool | Parameters | Description |
| :--- | :--- | :--- |
| `find_station` | `name: str`, `limit: int = 5` | Case-insensitive search by station name. Returns up to `limit` matches (`1`–`116`). |
| `emptiest_stations` | `n: int = 5` | Returns the `n` (`1`–`20`) stations with the lowest average `% full` (easier to find empty docks). |
| `fullest_stations` | `n: int = 5` | Returns the `n` (`1`–`20`) stations with the highest average `% full` (easier to find bikes). |
| `stations_near` | `lat: float`, `lon: float`, `n: int = 3` | Uses the Haversine formula to return the `n` (`1`–`20`) closest stations within the Dublin bounding box (`53.20–53.45`, `-6.45–-6.05`). |

### 2. Resource (`@mcp.resource()`)
- **`dublin-bikes://stations`** (`application/json`) — Returns the full list of all **116** stations with `id`, `name`, `capacity`, `pct_full`, `lat`, and `lon`.

### 3. Prompt (`@mcp.prompt()`)
- **`plan_bike_trip(origin, destination)`** — Guides an AI assistant to plan a trip by checking stations near both locations, recommending fuller stations near the origin (for bike pickup) and emptier stations near the destination (for dock drop-off).

---

## Dataset & Sample Results

From `station_summary.csv` (**116 stations**, Jan–Jun 2026):

### Emptiest Stations (Best for Finding Docks)
| Rank | Station | ID | Capacity | Avg % Full |
| :--- | :--- | :---: | :---: | :---: |
| 1 | FITZWILLIAM SQUARE EAST | 89 | 40 | 8.7% |
| 2 | HARDWICKE PLACE | 61 | 25 | 10.5% |
| 3 | MOUNTJOY SQUARE EAST | 111 | 40 | 11.1% |

### Fullest Stations (Best for Finding Bikes)
| Rank | Station | ID | Capacity | Avg % Full |
| :--- | :--- | :---: | :---: | :---: |
| 1 | HEUSTON BRIDGE (NORTH) | 92 | 40 | 69.8% |
| 2 | HEUSTON BRIDGE (SOUTH) | 100 | 25 | 69.4% |
| 3 | DAME STREET | 10 | 16 | 68.3% |

### Stations Near Trinity College (`53.3438, -6.2546`)
| Station | Distance | Capacity | Avg % Full |
| :--- | :---: | :---: | :---: |
| LEINSTER STREET SOUTH | 0.19 km | 30 | 47.3% |
| TOWNSEND STREET | 0.24 km | 20 | 58.8% |
| PEARSE STREET | 0.28 km | 30 | 47.3% |

### Search Example (`find_station`)
- Searching `"street"` returns **5** stations by default, and **49** stations total when `limit=116`.

---

## Setup & Running Locally

### 1. Create a virtual environment & install dependencies
```bash
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS / Linux:
source venv/bin/activate

pip install mcp pytest
```

### 2. Run the MCP server
- **Stdio mode** (for Claude Desktop / local MCP clients):
  ```bash
  python server.py
  ```
- **MCP Inspector** (interactive browser UI to test tools, resources, and prompts):
  ```bash
  mcp dev server.py
  ```
- **Streamable HTTP mode**:
  ```bash
  uvicorn server:app
  ```

---

## Testing & CI Results

Run the test suite locally:
```bash
pytest -v
```

### Latest Test Run (`16 passed in 0.81s`)
All 16 tests in `test_server.py` pass, covering:
- Station loading (`116` stations)
- Case-insensitive search, empty/long-name validation, and `limit` bounds
- Sorting and `1–20` boundary checks for `emptiest_logic` and `fullest_logic`
- Haversine distance ordering, Dublin bounding-box validation, and non-mutation of shared `STATIONS` data in `near_logic`
- `dublin-bikes://stations` resource JSON output and `plan_bike_trip` prompt formatting

GitHub Actions automatically runs `pytest -v` on Python `3.13` on every push and pull request via `.github/workflows/tests.yml`.
