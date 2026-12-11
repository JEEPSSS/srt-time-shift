# SRT Time Shift

Move every cue in a UTF-8 SubRip subtitle file by the same offset. Use a
positive offset when subtitles appear too early and a negative offset when
they appear too late.

## Install

With Python 3.10 or newer, run this command from the repository directory,
preferably in a virtual environment.

```sh
python -m pip install .
```

## Usage

```sh
srt-time-shift 2.5 original.srt > delayed.srt
srt-time-shift -1.250 original.srt > earlier.srt
```

Enter the offset in seconds with up to three decimal places. Use `-` or omit the
path to read from standard input. The result goes to standard output.

With an offset of `-1.250`, a cue spanning `00:00:01,000` to `00:00:03,000`
becomes `00:00:00,000` to `00:00:01,750`. Cues that end at or before zero are
dropped, and the surviving cues are numbered consecutively.

## License

[MIT](LICENSE)
