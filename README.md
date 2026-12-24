# AMSAT Packet Terminal

Pick one, many, or all AMSAT satellites, write a message in the terminal, and see it forwarded back in **simulate mode**.

**Live page:** https://alien-servant.github.io/amsat-packet-terminal/

## Plain truth
A web page / computer alone cannot transmit to a satellite. Live sending needs:
1. Amateur radio (ham) Technician license or higher + your real callsign
2. Direwolf software TNC (KISS, port 8001)
3. VHF/UHF radio + antenna connected to the computer
4. Satellite actually overhead — check passes (Gpredict, fresh TLEs from CelesTrak) and status at https://www.amsat.org/status/

Simulate mode is default and labeled. No fake live forwarding.

## Satellites included
`satellites.json` — FM, linear SSB/CW, packet/APRS digipeater, and ISS entries from:
- AMSAT FM Satellites, updated 2026-12-17: https://www.amsat.org/live-fm-satellites/
- AMSAT Linear Satellites, updated 2026-10-31: https://www.amsat.org/live-linear-satellites/

Frequencies are nominal — apply Doppler correction during a pass. Linear birds are SSB/CW voice, not packet digipeaters. QO-100 is geostationary at 25.9°E (not usable from most of the Americas).

## Run
Simulate (no hardware):
```bash
python3 amsat_terminal.py --simulate
python3 amsat_terminal.py --simulate --callsign N0CALL --select 1,3 --message "hello satellite"
python3 amsat_terminal.py --simulate --callsign N0CALL --select ALL --message "hello"
```

Live (licensed, Direwolf running, radio tuned):
```bash
python3 amsat_terminal.py --live --callsign YOURCALL
```

## Files
- `index.html` — web terminal (GitHub Pages)
- `amsat_terminal.py` — Python terminal, AX.25 + KISS framing
- `satellites.json` — satellite database
