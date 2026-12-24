#!/usr/bin/env python3
"""AMSAT packet terminal. Default SIMULATE: nothing is transmitted.
Live mode (--live) sends AX.25/KISS frames to a local Direwolf TNC
(127.0.0.1:8001) connected to YOUR VHF/UHF radio. Transmitting on
amateur satellite frequencies requires a ham license and your real
callsign. A computer alone cannot reach a satellite.
"""
import argparse, json, socket, sys, threading, time, pathlib
FEND, FESC, TFEND, TFESC = 0xC0, 0xDB, 0xDC, 0xDD

def load():
    p = pathlib.Path(__file__).with_name("satellites.json")
    return json.loads(p.read_text())["satellites"]

def addr(call, ssid=0, last=False):
    call = call.upper().ljust(6)[:6]
    return bytearray([ord(c) << 1 for c in call]) + bytearray(
        [0x60 | ((ssid & 0xF) << 1) | (1 if last else 0)])

def ax25(src, dest, path, msg):
    nodes = [x.strip() for x in path.split(",") if x.strip()]
    f = bytearray()
    f += addr(dest, 0, False)
    f += addr(src, 0, not nodes)
    for i, n in enumerate(nodes):
        c, _, s = n.partition("-")
        f += addr(c, int(s) if s.isdigit() else 0, i == len(nodes) - 1)
    f += bytes([0x03, 0xF0]) + msg.encode("ascii", "replace")
    return f

def kiss(frame):
    out = bytearray([FEND, 0x00])
    for b in frame:
        if b == FEND: out += bytes([FESC, TFEND])
        elif b == FESC: out += bytes([FESC, TFESC])
        else: out.append(b)
    out.append(FEND)
    return out

def listen(sock):
    buf = bytearray()
    while True:
        try: data = sock.recv(1024)
        except OSError: break
        if not data: break
        buf += data
        while FEND in buf:
            i = buf.index(FEND); frame = bytes(buf[:i]); buf = buf[i+1:]
            if len(frame) > 17:
                print("\n[DOWNLINK] " + frame[17:].decode("ascii", "ignore") + "\n> ", end="", flush=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="send to Direwolf KISS 127.0.0.1:8001 (needs license, callsign, radio)")
    ap.add_argument("--simulate", action="store_true", help="simulate forward-back (default)")
    ap.add_argument("--callsign", default="")
    ap.add_argument("--select", default="", help="comma numbers/ids or ALL; prompt if omitted")
    ap.add_argument("--message", default="", help="send one message then exit")
    a = ap.parse_args()
    sats = load()
    print("=== AMSAT PACKET TERMINAL ===")
    print("[LIVE TNC]" if a.live else "[SIMULATE - no radio, nothing transmitted]")
    call = (a.callsign or input("Your ham callsign (simulate: N0CALL ok): ")).strip().upper() or "N0CALL"
    if a.live and call in ("N0CALL", ""):
        sys.exit("Live mode needs your real licensed callsign.")
    for i, s in enumerate(sats, 1):
        up = s.get("uplink_mhz", s.get("uplink")); dn = s.get("downlink_mhz", s.get("downlink"))
        print(f"[{i}] {s['id']:<9} {s['type']:<8} up {up} down {dn}  {s['name']}  ({s['status']})")
    choice = (a.select or input("Pick numbers/ids comma-separated, or ALL: ")).strip().upper()
    if choice == "ALL": sel = sats
    else:
        sel = []
        for tok in choice.split(","):
            tok = tok.strip()
            if tok.isdigit() and 1 <= int(tok) <= len(sats): sel.append(sats[int(tok)-1])
            else: sel += [s for s in sats if s["id"].upper() == tok]
    if not sel: sys.exit("No valid satellites selected.")
    print("Locked:", ", ".join(s["id"] for s in sel))
    sock = None
    if a.live:
        sock = socket.socket(); 
        try: sock.connect(("127.0.0.1", 8001))
        except OSError as e: sys.exit(f"Cannot connect Direwolf KISS 127.0.0.1:8001: {e}")
        threading.Thread(target=listen, args=(sock,), daemon=True).start()
    def send(msg):
        for s in sel:
            frame = ax25(call, "CQ", s.get("digipeater_path") or "WIDE1-1", f"[{s['id']}] {msg}")
            data = kiss(frame)
            up = s.get("uplink_mhz", s.get("uplink"))
            print(f"[TX -> {s['id']}] up {up} MHz path {s.get('digipeater_path') or '-'} bytes {len(data)}")
            if a.live: sock.sendall(data); print(f"[sent to TNC for {s['id']}; tune radio, wait for pass/downlink]")
            else:
                time.sleep(0.2)
                print(f"[SIMULATED RX <- {s['id']} forwarded back] {call}>{s.get('digipeater_path') or 'DIRECT'}*: [{s['id']}] {msg}")
    if a.message: send(a.message); return
    print("Type message, ENTER to send. /quit exits.")
    while True:
        try: msg = input("> ").strip()
        except EOFError: break
        if msg.lower() in ("/quit", "/exit"): break
        if msg: send(msg)
    if sock: sock.close()

if __name__ == "__main__":
    main()
