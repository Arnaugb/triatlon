def parse_pace_to_sec(pace_str: str) -> int:
    clean_pace = pace_str.strip().split(":")

    if len(clean_pace) != 2:
        raise ValueError("Input incorrecto")

    min_pace, sec_pace = int(clean_pace[0]) , int(clean_pace[1])

    if min_pace < 0 or sec_pace < 0 or sec_pace >= 60 or (min_pace == 0 and sec_pace == 0):
        raise ValueError("Input incorrecto")
    return min_pace * 60 + sec_pace


def format_sec_to_pace(total_sec: float) -> str:
    if total_sec < 0:
        raise ValueError("Input incorrecto")
    rounded_total_sec = round(total_sec)
    minutos, seconds = divmod(rounded_total_sec, 60)
    return f"{minutos}:{seconds:02d}"

def calc_run_pace_sec_per_km(duration_sec: float, distance_m: float) -> float: 
    if duration_sec <= 0 or distance_m <= 0:
        raise ValueError("Input incorrecto")
    return (duration_sec * 1000) / distance_m


def calc_swim_pace_sec_per_100m(duration_sec: float, distance_m: float) -> float:
    if duration_sec <= 0 or distance_m <= 0:
        raise ValueError("Input incorrecto")
    return (duration_sec * 100) / distance_m

def calc_bike_speed_kmh(duration_sec: float, distance_m: float) -> float:
    if duration_sec <= 0 or distance_m <= 0:
        raise ValueError("Input incorrecto")
    return (distance_m / duration_sec) * 3.6