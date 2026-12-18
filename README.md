<h1 align="center">console-snow</h1>

<p align="center">
  <img src="assets/demo.gif" alt="console-snow demo" width="100%" />
</p>

<p align="center">
 ❄️ A cozy snowfall animation right inside your Linux terminal — like <code>cmatrix</code>, but with gentle drifting snow.<br />
  Written in pure Python 3 (<code>curses</code>, <strong>zero external dependencies</strong>). ❄️
</p>

## Quick Start

Run directly without installing anything:

```bash
git clone https://github.com/KoffikUwU/console-snow.git
cd console-snow
./snow.py
```

## Install as `console-snow`

Install globally so you can run `console-snow` from anywhere:

```bash
# Option 1: pipx (recommended)
pipx install git+https://github.com/KoffikUwU/console-snow.git

# Option 2: pip (user install)
pip install --user git+https://github.com/KoffikUwU/console-snow.git

# Option 3: copy the single file directly into /usr/local/bin
sudo install -m 755 snow.py /usr/local/bin/console-snow
```

Then simply run:

```bash
console-snow
```

## Options

```bash
console-snow                      # Default gentle white + cyan snowfall
console-snow -c magenta           # Magenta + white palette (NilixOS style)
console-snow -p                   # Enable soft accumulating snowdrifts at the bottom
console-snow -d 1.8 -s 1.3        # Heavier, faster blizzard
console-snow --ascii              # Pure ASCII flakes (great for bare Linux TTY)
console-snow --help               # Show all flags
```

| Flag | Description | Default |
|---|---|---|
| `-c, --color` | Palette: `default`, `white`, `cyan`, `magenta`, `blue`, `green`, `rainbow` | `default` |
| `-s, --speed` | Fall speed multiplier (`0.2` – `4.0`) | `1.0` |
| `-d, --density` | Snowflake density multiplier (`0.2` – `4.0`) | `1.0` |
| `-f, --fps` | Frame rate (`5` – `60`) | `20` |
| `-p, --pile` | Accumulate soft snowdrifts at the bottom of the screen | off |
| `--ascii` | Pure ASCII characters (`*`, `+`, `o`, `.`, `,`) | off |

## Controls

| Key | Action |
|---|---|
| `←` / `→` | Blow wind left / right |
| `↑` / `↓` | Speed up / slow down |
| `+` / `-` | More / fewer snowflakes |
| `c` | Cycle color palette live |
| `p` | Toggle bottom snowdrifts |
| `Space` | Pause / resume |
| `r` | Reset wind, speed, density, and snowdrifts |
| `q` / `Esc` / `Ctrl+C` | Quit |

## License

[MIT](LICENSE)
