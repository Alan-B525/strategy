#!/usr/bin/env python3
import argparse
import sys
import time

import serial


def parse_args():
    parser = argparse.ArgumentParser(description="Envia lineas stdin -> serial ESP32 TX")
    parser.add_argument("--serial-port", required=True)
    parser.add_argument("--baud", type=int, default=115200)
    return parser.parse_args()


def main():
    args = parse_args()
    ser = serial.Serial(args.serial_port, args.baud, timeout=0.0)
    print("[PASS] Listo. Ingresa lineas como: seq,left,right,alive")
    print("[PASS] Ctrl+C para salir")

    try:
        seq = 0
        for raw in sys.stdin:
            line = raw.strip()
            if not line:
                continue
            if line.count(",") == 1:
                line = f"{seq},{line},1"
                seq = (seq + 1) & 0xFFFF
            if not line.endswith("\n"):
                line += "\n"
            ser.write(line.encode("ascii", errors="ignore"))
            print(f"[PASS] tx: {line.strip()}")
            time.sleep(0.001)
    except KeyboardInterrupt:
        print("\n[PASS] Saliendo")
    finally:
        ser.close()


if __name__ == "__main__":
    main()
