# Wiring and packet reference

Use a 5 V TTL-compatible USB adapter with a common ground. Disconnect power before rewiring. Keep the USB adapter and connectors dry.

| Sensor wire | Adapter |
|---|---|
| Red VCC | Regulated 5 V supply |
| Black GND | Ground |
| Yellow RX | TXD |
| White TX | RXD |

The tested PL2303GS appeared as COM6. Verify the voltage at the sensor. The UART settings are 115200 baud, 8N1. The logger reads device 1 with function 03, starting at 0x0123 for six registers.

~~~text
Request   01 03 01 23 00 06 35 FE
Response  01 03 0C 02 BD FF FD FF FD 09 2C 00 00 00 00 9C 2A
~~~

The response starts with device ID, function and payload length. Six unsigned big-endian words follow. The final two bytes are Modbus CRC16, low byte first.

| Registers | CSV fields | Example |
|---|---|---|
| 0x0123–0x0125 | D1_mm, D2_mm, D3_mm | 701, 65533, 65533 |
| 0x0126–0x0128 | A1_mV, A2_mV, A3_mV | 2348, 0, 0 |

The valid column describes the packet. For each echo the analysis accepts distances from 50 to 8000 mm inclusive. The observed 0xFFFD is outside this range. Its exact firmware meaning is unconfirmed. Amplitudes are device readings, not calibrated acoustic pressure. Time is host Unix time after reading. Missing replies have an empty rx field.

The early four-byte UART mode uses FF, distance high, distance low and the low byte of their sum. Those files use a separate CSV format and are excluded from six-register replay.

See the [manufacturer specification, sections 2 and 3](https://evelta.com/content/datasheets/DYP-L08-L08B-V3.0.pdf).
