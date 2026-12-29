# Cache Mapping Simulator: Direct vs Associative

A Python desktop app that runs a direct-mapped cache and a fully associative cache side by side on the same memory addresses, so you can see how placement rules affect hits and misses.

## Features

- Side-by-side view of both caches
- Step through one access at a time, or run the whole sequence
- Hits highlighted in green, misses in red
- Configurable cache lines (2 to 16) and block size (1 to 16 bytes)
- LRU, FIFO and random replacement for the associative cache
- Live hit, miss and hit ratio counts
- Decimal and hexadecimal addresses

## Requirements

Python 3 with Tkinter. No other packages are needed.

On Ubuntu or Debian, install Tkinter with `sudo apt install python3-tk`.

## Run

```bash
python code.py
```

## Usage

1. Choose the cache lines, block size and replacement policy.
2. Enter addresses separated by commas or spaces, such as `0, 4, 0x1F`.
3. Click **Step** or **Run all**.
4. Click **Reset** to start again.

## How it works

| | Direct mapping | Fully associative mapping |
|---|---|---|
| Placement | `block number mod number of lines` | Any line |
| Tag | `block number // number of lines` | Block number |
| Replacement policy | Not needed | LRU, FIFO or random |
| Strength | Simple and cheap hardware | No conflict misses |
| Weakness | Conflict misses | One comparator per line |

Here, `block number = address // block size`.

## Sample tests

All tests use 4 cache lines.

| Addresses | Block size | Policy | Direct hit ratio | Associative hit ratio |
|---|---|---|---|---|
| `0, 4, 0, 4, 0, 4` | 1 | LRU | 0% | 66.7% |
| `0, 1, 2, 3, 4, 0, 1, 2, 3, 4` | 1 | LRU | 30% | 0% |
| `0, 1, 2, 3, 4, 5, 6, 7` | 4 | LRU | 75% | 75% |
| `0, 1, 2, 3, 0, 4, 0` | 1 | LRU | 14.3% | 28.6% |
| `0, 1, 2, 3, 0, 4, 0` | 1 | FIFO | 14.3% | 14.3% |

The first two tests show that associative mapping avoids conflict misses, but it does not always win.

## Limitations

- Simulates read accesses only (no write policies)
- Does not model access time or hardware cost
- Set-associative mapping is not included
