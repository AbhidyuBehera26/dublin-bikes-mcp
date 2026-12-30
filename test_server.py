import json
import pytest
from server import (
    find_station_logic,
    emptiest_logic,
    fullest_logic,
    near_logic,
    all_stations,
    plan_bike_trip,
    STATIONS,
)

TRINITY = (53.3438, -6.2546)


def test_all_stations_loaded():
    assert len(STATIONS) == 116


def test_find_station_case_insensitive():
    lower = find_station_logic("fitzwilliam")
    upper = find_station_logic("FITZWILLIAM")
    assert len(lower) > 0
    assert lower == upper


def test_find_station_no_match():
    assert find_station_logic("zzzz") == []


def test_find_station_empty_name():
    with pytest.raises(ValueError):
        find_station_logic("   ")


def test_find_station_too_long():
    with pytest.raises(ValueError):
        find_station_logic("a" * 51)


def test_emptiest_sorted():
    res = emptiest_logic(5)
    assert len(res) == 5
    for i in range(len(res) - 1):
        assert res[i]["pct_full"] <= res[i + 1]["pct_full"]


def test_n_boundaries():
    assert len(emptiest_logic(1)) == 1
    assert len(emptiest_logic(20)) == 20
    with pytest.raises(ValueError):
        emptiest_logic(0)
    with pytest.raises(ValueError):
        emptiest_logic(21)


def test_near_closest_first():
    res = near_logic(TRINITY[0], TRINITY[1], 3)
    assert res[0]["km_away"] <= res[1]["km_away"] <= res[2]["km_away"]


def test_near_outside_dublin():
    with pytest.raises(ValueError):
        near_logic(51.89, -8.47, 3)  # Cork


def test_near_does_not_change_shared_data():
    near_logic(TRINITY[0], TRINITY[1], 3)
    assert "km_away" not in STATIONS[0]

def test_fullest_sorted():
    res = fullest_logic(5)
    assert len(res) == 5
    for i in range(len(res) - 1):
        assert res[i]["pct_full"] >= res[i + 1]["pct_full"]


def test_fullest_is_opposite_of_emptiest():
    # the fullest station should never also be the emptiest
    assert fullest_logic(1)[0]["pct_full"] >= emptiest_logic(1)[0]["pct_full"]


def test_fullest_n_boundaries():
    assert len(fullest_logic(1)) == 1
    assert len(fullest_logic(20)) == 20
    with pytest.raises(ValueError):
        fullest_logic(0)
    with pytest.raises(ValueError):
        fullest_logic(21)


def test_find_station_limit():
    default_res = find_station_logic("street")
    assert len(default_res) == 5
    more_res = find_station_logic("street", limit=10)
    assert len(more_res) == 10
    all_res = find_station_logic("street", limit=len(STATIONS))
    assert len(all_res) > 10
    with pytest.raises(ValueError):
        find_station_logic("street", limit=0)
    with pytest.raises(ValueError):
        find_station_logic("street", limit=len(STATIONS) + 1)


def test_all_stations_resource():
    data = json.loads(all_stations())
    assert len(data) == len(STATIONS)
    assert data[0]["name"] == STATIONS[0]["name"]


def test_plan_bike_trip_prompt():
    text = plan_bike_trip("Trinity College", "Heuston Station")
    assert "Trinity College" in text
    assert "Heuston Station" in text