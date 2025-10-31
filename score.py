from pathlib import Path

wind_mapping = {
    1: [4],
    2: [4],
    3: [4],
    4: [4],
    5: [4, 6],
    6: [6],
    7: [6, 8],
    8: [8],
    9: [8, 10],
    10: [10],
    11: [10, 12],
    12: [12],
    13: [12, 16],
    14: [12, 16],
    15: [12, 16],
    16: [16],
    17: [16, 20],
    18: [16, 20],
    19: [16, 20],
    20: [20],
    21: [20, 24],
    22: [20, 24],
    23: [20, 24],
    24: [24]
}


def avg(nums):
    return sum(nums) / len(nums)


def parse_and_avg_times(seconds_tuple):
    return avg([float(seconds) for seconds in seconds_tuple])


def times_at_winds(_4, _6, _8, _10, _12, _16, _20, _24):
    return {
        4: parse_and_avg_times(_4),
        6: parse_and_avg_times(_6),
        8: parse_and_avg_times(_8),
        10: parse_and_avg_times(_10),
        12: parse_and_avg_times(_12),
        16: parse_and_avg_times(_16),
        20: parse_and_avg_times(_20),
        24: parse_and_avg_times(_24)
    }


class Polar:
    def __init__(self, beat, close_reach, beam_reach, broad_reach, run):
        self.beat = beat
        self.close_reach = close_reach
        self.beam_reach = beam_reach
        self.broad_reach = broad_reach
        self.run = run


class Leg:
    def __init__(self, direction, percent, wind):
        self.direction = direction.lower()
        self.percent = float(percent)
        self.wind = int(wind)


class Finish:
    def __init__(self, start_seconds, name, boat, number, hour, min, sec):
        self.name = name
        self.boat = boat
        self.number = number
        finish_seconds = int(hour) * 60 * 60 + int(min) * 60 + int(sec)
        self.elapsed_seconds = finish_seconds - start_seconds

    def get_key(self):
        return f'{self.name}_{self.boat}_{self.number}'


class Config:
    def __init__(self, distance, course_file, start_timestamp):
        self.distance = float(distance) if distance is not None else None
        self.course_file = course_file

        time_parts = start_timestamp.split(":")
        if (len(time_parts) != 2 and len(time_parts) != 3):
            log_quit("Start time should be formated as hh:mm:ss")

        hour = int(time_parts[0])
        min = int(time_parts[1])
        sec = int(time_parts[2]) if len(time_parts) == 3 else 0

        self.start_seconds = hour * 60 * 60 + min * 60 + sec


class ToDResult:
    def __init__(self, finish: Finish, allowed_seconds: float, rated_at_phrf: float, sailed_at_phrf: float):
        self.finish = finish
        self.allowed_seconds = allowed_seconds
        self.difference = finish.elapsed_seconds - allowed_seconds
        self.rated_at_phrf = rated_at_phrf
        self.sailed_at_phrf = sailed_at_phrf
        


class ToTResult:
    def __init__(self, finish: Finish, base_distance: float, sailed_distance: float, allowed_seconds: float, rated_at_phrf: float, sailed_at_phrf: float):
        self.finish = finish
        self.allowed_seconds = allowed_seconds
        self.difference = finish.elapsed_seconds - allowed_seconds
        self.base_distance = base_distance
        self.sailed_distance = sailed_distance
        self.rated_at_phrf = rated_at_phrf
        self.sailed_at_phrf = sailed_at_phrf


def log_quit(message: str):
    print(message)
    exit(-1)


def parse_config(lines: [str]) -> Config:
    d = {}
    for line in lines:
        parts = line.split(',')
        if not len(parts) == 2:
            log_quit(f'Config line should have exactly 2 parts: {line}')

        d[parts[0]] = parts[1]

    distance = d.get("Distance", None)
    config = Config(distance, d["Course"], d["Start"])

    return config


def parse_finishes(lines: [str], start_seconds) -> [Finish]:
    if (len(lines) < 2):
        log_quit('Finishes file should have header row and at least 1 entry')

    idx_name_map = {}

    header_parts = lines[0].split(',')
    for idx in range(len(header_parts)):
        header_name = header_parts[idx]
        idx_name_map[idx] = header_name

    finishes = []

    rest = lines[1:]
    for row_num in range(len(rest)):
        row = rest[row_num].split(',')
        row_data = {}
        for value_idx in range(len(row)):
            value = row[value_idx]
            row_data[idx_name_map[value_idx]] = value

        finish = Finish(start_seconds, row_data["Skipper"], row_data["Boat"], row_data["Number"], row_data["Hours"], row_data["Minutes"], row_data["Seconds"])
        finishes.append(finish)

    return finishes


def parse_course(lines: [str]) -> [Leg]:
    if (len(lines) < 2):
        log_quit('Course file should have header row and at least 1 leg')

    idx_name_map = {}

    header_parts = lines[0].split(',')
    for idx in range(len(header_parts)):
        header_name = header_parts[idx]
        idx_name_map[idx] = header_name

    legs = []

    rest = lines[1:]
    for row_num in range(len(rest)):
        row = rest[row_num].split(',')
        row_data = {}
        for value_idx in range(len(row)):
            value = row[value_idx]
            row_data[idx_name_map[value_idx]] = value

        leg = Leg(row_data["Leg"], row_data["Percent"], row_data["Wind"])
        legs.append(leg)

    return legs


def parse_polar(lines: [str]):
    if not len(lines) == 14:
        log_quit('Polar file is not a valid EZ Racing Rule cert')

    table = []
    for i in range(2, 13):
        line = lines[i]

        parts = []
        part = ''
        for char in line:
            if char == ',':
                continue
            if char == '"':
                if part == '':
                    continue
                else:
                    parts.append(part)
                    part = ''
                    continue

            part += char

        parsed_row = []
        for j in range(1, 9):
            str_val = parts[j]
            seconds = float(str_val.strip())
            parsed_row.append(seconds)

        table.append(parsed_row)

    beat = times_at_winds((table[0][0],), (table[0][1],), (table[0][2],), (table[0][3],), (table[0][4],), (table[0][5],), (table[0][6],), (table[0][7],))
    close_reach = times_at_winds((table[1][0], table[2][0]), (table[1][1], table[2][1]), (table[1][2], table[2][2]), (table[1][3], table[2][3]),
        (table[1][4], table[2][4]), (table[1][5], table[2][5]), (table[1][6], table[2][6]), (table[1][7], table[2][7]))
    beam_reach = times_at_winds((table[3][0], table[4][0], table[5][0]), (table[3][1], table[4][1], table[5][1]),
        (table[3][2], table[4][2], table[5][2]), (table[3][3], table[4][3], table[5][3]), (table[3][4], table[4][4], table[5][4]),
        (table[3][5], table[4][5], table[5][5]), (table[3][6], table[4][6], table[5][6]), (table[3][7], table[4][7], table[5][7]))
    broad_reach = times_at_winds((table[6][0], table[7][0], table[8][0], table[9][0]), (table[6][1], table[7][1], table[8][1], table[9][1]),
        (table[6][2], table[7][2], table[8][2], table[9][2]), (table[6][3], table[7][3], table[8][3], table[9][3]),
        (table[6][4], table[7][4], table[8][4], table[9][4]), (table[6][5], table[7][5], table[8][5], table[9][5]),
        (table[6][6], table[7][6], table[8][6], table[9][6]), (table[6][7], table[7][7], table[8][7], table[9][7]))
    run = times_at_winds((table[10][0],), (table[10][1],), (table[10][2],), (table[10][3],), (table[10][4],), (table[10][5],), (table[10][6],), (table[10][7],))

    return Polar(beat, close_reach, beam_reach, broad_reach, run)


def load_polars(finishes: [{}]) -> {}:
    boats = set([finish.boat for finish in finishes])
    boats.add("CONTROL")
    polars = {}

    for boat in boats:
        if not Path(f'polars/{boat}.csv').is_file():
            log_quit(f'Missing polar file for {boat}')

        with open(f'polars/{boat}.csv', 'r') as polar_file:
            lines = [line.strip() for line in polar_file]
            polar = parse_polar(lines)
            polars[boat] = polar

    return polars


def get_avg_time_at_direction(times_at_winds: {}, wind, percent_scale) -> float:
    winds_with_data: [int] = wind_mapping[wind]
    times = [times_at_winds[wind_with_data] for wind_with_data in winds_with_data]
    time = avg(times)
    scaled = time * percent_scale
    return scaled

def get_time_for_course(polar: Polar, course: [Leg]):
    allowed_seconds = 0

    for leg in course:
        if leg.direction == 'beat':
            allowed_seconds += get_avg_time_at_direction(polar.beat, leg.wind, leg.percent)
        elif leg.direction == 'close reach':
            allowed_seconds += get_avg_time_at_direction(polar.close_reach, leg.wind, leg.percent)
        elif leg.direction == 'beam reach':
            allowed_seconds += get_avg_time_at_direction(polar.beam_reach, leg.wind, leg.percent)
        elif leg.direction == 'broad reach':
            allowed_seconds += get_avg_time_at_direction(polar.broad_reach, leg.wind, leg.percent)
        elif leg.direction == 'run':
            allowed_seconds += get_avg_time_at_direction(polar.run, leg.wind, leg.percent)
        else:
            log_quit(f'Invalid leg of course: {leg.direction}')

    return allowed_seconds


def time_on_distance(finishes: [Finish], course: [Leg], polars: {}, distance: float) -> [ToDResult]:
    results: [ToDResult] = []
    control_seconds = get_time_for_course(polars["CONTROL"], course) * distance
    for finish in finishes:
        polar: Polar = polars[finish.boat]

        allowed_seconds = get_time_for_course(polar, course)

        allowed_seconds *= distance

        rated_at_phrf = (allowed_seconds - control_seconds) / distance
        sailed_at_phrf = (finish.elapsed_seconds - control_seconds) / distance

        results.append(ToDResult(finish, allowed_seconds, rated_at_phrf, sailed_at_phrf))

    return sorted(results, key=lambda r: r.difference)


def time_on_time(finishes: [Finish], course: [Leg], polars: {}) -> [ToTResult]:
    results: [ToTResult] = []
    finish_with_distance = []
    boat_distance_mapping = {}
    for finish in finishes:
        polar: Polar = polars[finish.boat]

        allowed_seconds = get_time_for_course(polar, course)

        # total allowed seconds = allowed per mile * miles
        # miles estimate = ellapsed / allowed per mile
        distance = finish.elapsed_seconds / allowed_seconds
        finish_with_distance.append((finish, distance))
        boat_distance_mapping[finish.get_key()] = distance

    sorted_with_distance = sorted(finish_with_distance, key=lambda t: t[1]) # sort by distance
    shortest_distance = sorted_with_distance[0][1]

    # process ToD
    tods = time_on_distance(finishes, course, polars, shortest_distance)

    for tod in tods:
        results.append(ToTResult(tod.finish, shortest_distance, boat_distance_mapping[tod.finish.get_key()], tod.allowed_seconds, tod.rated_at_phrf, tod.sailed_at_phrf))

    return results


def write_csv(dir, fname: str, lines: [[str]]):
    with open(dir / fname, 'w') as f:
        for line in lines:
            f.write(f'{",".join(line)}\n')


def format_seconds(num: float) -> str:
    return "{:.1f}".format(num)


def format_distance(num: float) -> str:
    return "{:.3f}".format(num)


def output_tod(dir, results: [ToDResult]):
    lines = []
    lines.append(["Place", "Name", "Boat", "Number", "Elapsed Seconds", "Target Seconds", "Off Target By", "Rated At PHRF", "Sailed At PHRF"])
    for i in range(len(results)):
        result = results[i]
        lines.append([str(i + 1), result.finish.name, result.finish.boat, result.finish.number,
            format_seconds(result.finish.elapsed_seconds), format_seconds(result.allowed_seconds), format_seconds(result.difference),
            format_distance(result.rated_at_phrf), format_distance(result.sailed_at_phrf)])

    write_csv(dir, 'results.csv', lines)


def output_tot(dir, results: [ToTResult]):
    lines = []
    lines.append(["Place", "Name", "Boat", "Number", "Elapsed Seconds", "Target Seconds", "Off Target By", "Scored Distance", "Sailed Distance", "Rated At PHRF", "Sailed At PHRF"])
    for i in range(len(results)):
        result = results[i]
        lines.append([str(i + 1), result.finish.name, result.finish.boat, result.finish.number,
            format_seconds(result.finish.elapsed_seconds), format_seconds(result.allowed_seconds), format_seconds(result.difference),
            format_distance(result.base_distance), format_distance(result.sailed_distance),
            format_distance(result.rated_at_phrf), format_distance(result.sailed_at_phrf)])

    write_csv(dir, 'results.csv', lines)


def score_race(dir):
    if not Path(dir / 'config.csv').is_file():
        log_quit(f'Missing config.csv for {dir}')
    if not Path(dir / 'finishes.csv').is_file():
        log_quit(f'Missing finishes.csv for {dir}')

    with open(dir / 'config.csv', 'r') as config_file:
        lines = [line.strip() for line in config_file]
        config = parse_config(lines)

    with open(dir / 'finishes.csv', 'r') as finishes_file:
        lines = [line.strip() for line in finishes_file]
        finishes = parse_finishes(lines, config.start_seconds)

    polars = load_polars(finishes)

    course_filename = config.course_file
    if not Path(f'courses/{course_filename}').is_file():
        log_quit(f'Missing course file {course_filename}')

    with open(f'courses/{course_filename}', 'r') as course_file:
        lines = [line.strip() for line in course_file]
        course = parse_course(lines)

    if (config.distance is not None):
        tod_results = time_on_distance(finishes, course, polars, config.distance)
        output_tod(dir, tod_results)
    else:
        tot_results = time_on_time(finishes, course, polars)
        output_tot(dir, tot_results)

    print(f'Updated {dir / "results.csv"}')

for race_dir in Path('races').iterdir():
    score_race(race_dir)
