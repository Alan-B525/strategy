#!/usr/bin/env python3
import argparse
import math
import socket
import sys
import time
from pathlib import Path

import serial

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import packet_pb2


def clip(value, lo, hi):
    return max(lo, min(hi, value))


class VirtualRobotController:
    def __init__(self, wheel_base, max_v, max_w, kv, kw):
        self.wheel_base = wheel_base
        self.max_v = max_v
        self.max_w = max_w
        self.kv = kv
        self.kw = kw

        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0

    def trajectory_lemniscate(self, t, amp, period):
        # Lemniscata de Gerono: x = a sin(wt), y = a sin(wt) cos(wt)
        w = 2.0 * math.pi / period
        wt = w * t
        x = amp * math.sin(wt)
        y = amp * math.sin(wt) * math.cos(wt)
        return x, y

    def control_to_target(self, x_ref, y_ref):
        dx = x_ref - self.x
        dy = y_ref - self.y

        c = math.cos(self.theta)
        s = math.sin(self.theta)

        ex = c * dx + s * dy
        ey = -s * dx + c * dy

        v = self.kv * ex
        w = self.kw * math.atan2(ey, max(0.02, abs(ex)))

        v = clip(v, -self.max_v, self.max_v)
        w = clip(w, -self.max_w, self.max_w)
        return v, w

    def unicycle_to_diff_commands(self, v, w):
        v_l = v - (w * self.wheel_base * 0.5)
        v_r = v + (w * self.wheel_base * 0.5)

        cmd_l = clip((v_l / self.max_v) * 100.0, -100.0, 100.0)
        cmd_r = clip((v_r / self.max_v) * 100.0, -100.0, 100.0)
        return cmd_l, cmd_r

    def integrate(self, v, w, dt):
        self.x += v * math.cos(self.theta) * dt
        self.y += v * math.sin(self.theta) * dt
        self.theta += w * dt
        while self.theta > math.pi:
            self.theta -= 2.0 * math.pi
        while self.theta < -math.pi:
            self.theta += 2.0 * math.pi


def build_sim_packet(robot_id, team_yellow, left, right):
    packet = packet_pb2.Packet()
    cmd = packet.cmd.robot_commands.add()
    cmd.id = robot_id
    cmd.yellowteam = team_yellow
    cmd.wheel_left = float(left)
    cmd.wheel_right = float(right)
    return packet.SerializeToString()


def parse_args():
    parser = argparse.ArgumentParser(description="Puente lemniscata -> serial ESP32 TX (+ opcional simulador)")
    parser.add_argument("--serial-port", required=True, help="Puerto serial del ESP32 TX, ej: /dev/ttyUSB0")
    parser.add_argument("--baud", type=int, default=115200)

    parser.add_argument("--dt", type=float, default=0.02, help="Periodo de control en segundos")
    parser.add_argument("--amp", type=float, default=0.25, help="Amplitud de lemniscata en metros")
    parser.add_argument("--period", type=float, default=10.0, help="Periodo completo de la lemniscata en segundos")

    parser.add_argument("--wheel-base", type=float, default=0.12, help="Distancia entre ruedas (m)")
    parser.add_argument("--max-v", type=float, default=0.5, help="Velocidad lineal maxima virtual (m/s)")
    parser.add_argument("--max-w", type=float, default=4.0, help="Velocidad angular maxima virtual (rad/s)")
    parser.add_argument("--kv", type=float, default=2.2, help="Ganancia lineal")
    parser.add_argument("--kw", type=float, default=3.2, help="Ganancia angular")

    parser.add_argument("--send-sim", action="store_true", help="Tambien envia comando al simulador por UDP")
    parser.add_argument("--sim-ip", default="127.0.0.1")
    parser.add_argument("--sim-port", type=int, default=20011)
    parser.add_argument("--robot-id", type=int, default=0)
    parser.add_argument("--team", choices=["yellow", "blue"], default="yellow")

    return parser.parse_args()


def main():
    args = parse_args()

    controller = VirtualRobotController(
        wheel_base=args.wheel_base,
        max_v=args.max_v,
        max_w=args.max_w,
        kv=args.kv,
        kw=args.kw,
    )

    ser = serial.Serial(args.serial_port, args.baud, timeout=0.0)
    udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) if args.send_sim else None
    team_yellow = args.team == "yellow"

    print("[LEM] Iniciado")
    print(f"[LEM] Serial={args.serial_port} baud={args.baud}")
    if args.send_sim:
        print(f"[LEM] Sim UDP={args.sim_ip}:{args.sim_port}")

    seq = 0
    t0 = time.time()
    last_log = 0.0

    try:
        while True:
            loop_start = time.time()
            t = loop_start - t0

            x_ref, y_ref = controller.trajectory_lemniscate(t, args.amp, args.period)
            v, w = controller.control_to_target(x_ref, y_ref)
            cmd_l, cmd_r = controller.unicycle_to_diff_commands(v, w)
            controller.integrate(v, w, args.dt)

            line = f"{seq},{cmd_l:.2f},{cmd_r:.2f},1\\n"
            ser.write(line.encode("ascii"))

            if udp_sock is not None:
                data = build_sim_packet(args.robot_id, team_yellow, cmd_l, cmd_r)
                udp_sock.sendto(data, (args.sim_ip, args.sim_port))

            now = time.time()
            if now - last_log >= 0.2:
                last_log = now
                print(
                    f"[LEM] seq={seq} ref=({x_ref:+.3f},{y_ref:+.3f}) "
                    f"pose=({controller.x:+.3f},{controller.y:+.3f},{controller.theta:+.2f}) "
                    f"cmd=({cmd_l:+.2f},{cmd_r:+.2f})"
                )

            seq = (seq + 1) & 0xFFFF

            elapsed = time.time() - loop_start
            remaining = args.dt - elapsed
            if remaining > 0:
                time.sleep(remaining)

    except KeyboardInterrupt:
        print("\\n[LEM] Deteniendo y enviando STOP...")
        for _ in range(8):
            ser.write(f"{seq},0,0,0\\n".encode("ascii"))
            seq = (seq + 1) & 0xFFFF
            time.sleep(0.03)

    finally:
        if udp_sock is not None:
            udp_sock.close()
        ser.close()
        print("[LEM] Fin")


if __name__ == "__main__":
    main()
