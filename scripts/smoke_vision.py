import socket
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.protobuf import packet_pb2


VISION_IP = "127.0.0.1"
VISION_PORT = 10002


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
    except AttributeError:
        pass

    sock.bind((VISION_IP, VISION_PORT))
    sock.settimeout(5)

    print("[SMOKE] Esperando paquete de vision (timeout 5s)...")
    data, _ = sock.recvfrom(65535)

    env = packet_pb2.Environment()
    env.ParseFromString(data)

    print("[SMOKE] Vision OK")
    print(f"[SMOKE] Robots amarillos: {len(env.frame.robots_yellow)}")
    print(f"[SMOKE] Robots azules: {len(env.frame.robots_blue)}")
    print(f"[SMOKE] Pelota: ({env.frame.ball.x:.3f}, {env.frame.ball.y:.3f})")


if __name__ == "__main__":
    main()
