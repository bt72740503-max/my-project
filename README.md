# pomo-cli

A tiny, dependency-free Pomodoro timer for your terminal.

## Features

- Classic 25 / 5 / 15 Pomodoro cycle with configurable durations
- Long break after every N focus sessions
- Focus statistics saved locally to `~/.pomo_stats.json`
- Zero runtime dependencies — Python standard library only
- Unit-tested on Python 3.10 – 3.13

## Installation

```bash
git clone https://github.com/bt72740503-max/my-project.git
cd pomo-cli
pip install .
```

Or run it straight from a checkout without installing:

```bash
python -m pomo start
```

## Usage

```bash
# One classic 25-minute focus session followed by a 5-minute break
pomo start

# Custom schedule: 50-minute focus, 10-minute break, 2 cycles, 2 rounds
pomo start --focus 50 --short-break 10 --cycles 2 --rounds 2

# Show your focus statistics
pomo stats
pomo stats --json
```

### `pomo start` options

| Option | Default | Description |
| --- | --- | --- |
| `--focus` | `25` | Focus length in minutes |
| `--short-break` | `5` | Short break in minutes |
| `--long-break` | `15` | Long break after every `--cycles` focus sessions |
| `--cycles` | `4` | Focus sessions before a long break |
| `--rounds` | `1` | How many times to repeat the cycle |

## Project layout

```text
pomo/
  timer.py     phase planning and countdown loop
  storage.py   local JSON statistics
  cli.py       argparse command line interface
tests/         unittest suite
```

## Development

```bash
python -m unittest discover -s tests -v
```

Requires Python 3.10 or newer.

## License

MIT — see [LICENSE](LICENSE).