import argparse
import re
import sys
from itertools import groupby
from pathlib import Path


TIMESTAMP = r"[0-9]{2,}:[0-5][0-9]:[0-5][0-9],[0-9]{3}"
TIMING_LINE = re.compile(rf"^({TIMESTAMP})[ \t]+-->[ \t]+({TIMESTAMP})([ \t].*)?$")
OFFSET = re.compile(r"([+-]?)([0-9]+)(?:\.([0-9]{1,3}))?")


def offset_in_milliseconds(value: str) -> int:
    match = OFFSET.fullmatch(value)
    if not match:
        raise argparse.ArgumentTypeError("enter seconds with up to three decimal places")
    sign, seconds, fraction = match.groups()
    milliseconds = int(seconds) * 1000 + int((fraction or "").ljust(3, "0"))
    return -milliseconds if sign == "-" else milliseconds


def time_in_milliseconds(value: str) -> int:
    hours, minutes, seconds, milliseconds = map(int, re.split("[:,]", value))
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + milliseconds


def format_time(value: int) -> str:
    whole_seconds, milliseconds = divmod(value, 1000)
    whole_minutes, seconds = divmod(whole_seconds, 60)
    hours, minutes = divmod(whole_minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"


def shift_cues(source: str, offset: int) -> str:
    cues = []
    for blank, lines in groupby(source.split("\n"), key=lambda line: not line.strip()):
        if blank:
            continue
        block = list(lines)
        index = block[0].strip()
        if len(block) < 3 or not re.fullmatch(r"[0-9]+", index):
            raise ValueError(f"expected a cue number, timing line, and subtitle text near {index!r}")
        timing = TIMING_LINE.fullmatch(block[1])
        if not timing:
            raise ValueError(f"invalid timing line in cue {index}")

        start_text, end_text, coordinates = timing.groups()
        start = time_in_milliseconds(start_text) + offset
        end = time_in_milliseconds(end_text) + offset
        if end < start:
            raise ValueError(f"cue {index} ends before it starts")
        if end <= 0:
            continue

        timing_line = f"{format_time(max(0, start))} --> {format_time(end)}{coordinates or ''}"
        cue_lines = [str(len(cues) + 1), timing_line, *block[2:]]
        cues.append("\n".join(cue_lines))
    return "\n\n".join(cues) + ("\n\n" if cues else "")


def main() -> int:
    parser = argparse.ArgumentParser(description="Shift SubRip subtitle cues by a fixed offset.")
    parser.add_argument("seconds", type=offset_in_milliseconds, help="signed offset in seconds")
    parser.add_argument("input", nargs="?", default="-", help="UTF-8 SRT path, or - for stdin")
    args = parser.parse_args()

    try:
        if args.input == "-":
            source = sys.stdin.buffer.read().decode("utf-8-sig")
        else:
            source = Path(args.input).read_text(encoding="utf-8-sig")
        source = source.replace("\r\n", "\n").replace("\r", "\n")
        shifted = shift_cues(source, args.seconds)
    except (OSError, ValueError) as error:
        print(f"srt-time-shift: {error}", file=sys.stderr)
        return 2
    sys.stdout.write(shifted)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
