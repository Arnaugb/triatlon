import pytest

from app.services.metrics import (
    calc_bike_speed_kmh,
    calc_run_pace_sec_per_km,
    calc_swim_pace_sec_per_100m,
    format_sec_to_pace,
    parse_pace_to_sec,
)


@pytest.mark.parametrize(
    ("pace_str", "expected"),
    [
        ("4:25", 265),
        ("4:00", 240),
        ("0:58", 58),
        (" 5:05 ", 305),
        ("12:30", 750),
    ],
)
def test_parse_pace_to_sec_valid(pace_str, expected):
    assert parse_pace_to_sec(pace_str) == expected


@pytest.mark.parametrize(
    "invalid_pace",
    [
        "0:00",      
        "4:60",      
        "4:75",      
        "-1:20",     
        "4:-5",      
        "1:04:15",   
        "425",       
        "abc:10",    
        "",          
    ],
)
def test_parse_pace_to_sec_invalid(invalid_pace):
    with pytest.raises(ValueError):
        parse_pace_to_sec(invalid_pace)



@pytest.mark.parametrize(
    ("total_sec", "expected"),
    [
        (265, "4:25"),
        (245, "4:05"),     
        (0, "0:00"),
        (58, "0:58"),
        (265.4, "4:25"),   
        (265.6, "4:26"),   
        (59.6, "1:00"),    
    ],
)
def test_format_sec_to_pace_valid(total_sec, expected):
    assert format_sec_to_pace(total_sec) == expected


@pytest.mark.parametrize("invalid_sec", [-1, -0.1, -120])
def test_format_sec_to_pace_invalid(invalid_sec):
    with pytest.raises(ValueError):
        format_sec_to_pace(invalid_sec)




@pytest.mark.parametrize(
    ("duration_sec", "distance_m", "expected"),
    [
        (300, 1000, 300.0),      
        (1325, 5000, 265.0),     
        (2400, 10000, 240.0),    
    ],
)
def test_calc_run_pace_valid(duration_sec, distance_m, expected):
    assert calc_run_pace_sec_per_km(duration_sec, distance_m) == pytest.approx(expected)




@pytest.mark.parametrize(
    ("duration_sec", "distance_m", "expected"),
    [
        (120, 100, 120.0),       
        (1500, 1500, 100.0),     
        (75, 100, 75.0),         
    ],
)
def test_calc_swim_pace_valid(duration_sec, distance_m, expected):
    assert calc_swim_pace_sec_per_100m(duration_sec, distance_m) == pytest.approx(expected)





@pytest.mark.parametrize(
    ("duration_sec", "distance_m", "expected"),
    [
        (3600, 30000, 30.0),     
        (1800, 12500, 25.0),     
    ],
)
def test_calc_bike_speed_valid(duration_sec, distance_m, expected):
    assert calc_bike_speed_kmh(duration_sec, distance_m) == pytest.approx(expected)




@pytest.mark.parametrize(
    "calc_fn",
    [
        calc_run_pace_sec_per_km,
        calc_swim_pace_sec_per_100m,
        calc_bike_speed_kmh,
    ],
)
@pytest.mark.parametrize(
    ("duration_sec", "distance_m"),
    [
        (300, 0),
        (0, 1000),
        (0, 0),
        (-10, 1000),
        (300, -50),
    ],
)
def test_calc_metrics_invalid_inputs_raise_value_error(calc_fn, duration_sec, distance_m):
    with pytest.raises(ValueError):
        calc_fn(duration_sec, distance_m)