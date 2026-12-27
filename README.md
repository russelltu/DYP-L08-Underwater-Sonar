# DYP-L08 Underwater Sonar

Python logger and pool-test recordings for the **DYP-L081MTW-V3.0**. Read three echo distances and amplitudes in a single Modbus RTU request over TTL UART.

[繁體中文操作說明與資料索引](docs/guide-zh.md) · [Wiring and protocol](docs/protocol.md) · [Raw CSV files](data/raw)

## Replay a test

From the repository root with Python 3.10 or later, run the following commands. No hardware or third-party packages are needed for replay.

~~~sh
python src/l08.py --analyze data/raw/vertical_30s.csv
python -m unittest discover -s tests -v
~~~

The CLI prints statistics in Traditional Chinese. Replay validates packet CRCs and uses only complete six-register requests. Single-register checks remain in the original files.

## Record a new run

Check [wiring](docs/protocol.md) first. Replace COM6 with your adapter port.

~~~sh
python -m pip install -r requirements.txt
python src/l08.py --port COM6 --seconds 30 --hz 10
~~~

The logger uses read-only requests. It saves timestamped CSVs in logs/ and retains timeouts. Ctrl+C stops capture. The rate is a target and may drop when responses are late.

## Pool tests

| Setup | Requests | Valid packets | Valid first echoes | Median distance | Median amplitude |
|---|---:|---:|---:|---:|---:|
| Steel plate, approx. 20 cm | 50 | 49 | 46 | 260 mm | 2211 mV |
| Steel plate, approx. 40 cm | 50 | 49 | 45 | 403 mm | 2387 mV |
| No plate, unknown distance | 50 | 49 | 0 | — | — |
| Angled, slower polling | 61 | 60 | 0 | — | — |
| Vertical toward pool floor | 300 | 299 | 298 | 700 mm | 2387 mV |

Medians use valid first echoes only. In the vertical run, 99.33% of requests yielded a first echo. The estimated separation was 840 mm, about 140 mm above the median reading. The reference distance was approximate. No correction factor was applied. The angled and vertical runs used different polling rates. There was no confirmed 60 cm plate trial.

![First echo distance and amplitude over 30 seconds](docs/vertical.png)

To regenerate the plot, install matplotlib and run python plot_vertical.py from the repository root. The [data index](docs/guide-zh.md) also covers the early UART and register diagnostics.
