import socket
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.protobuf import packet_pb2


COMMAND_IP = "127.0.0.1"
COMMAND_PORT = 20011


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    packet = packet_pb2.Packet()
    cmd = packet.cmd.robot_commands.add()
    cmd.id = 0
    cmd.yellowteam = True
    cmd.wheel_left = 10.0
    cmd.wheel_right = 10.0

    sock.sendto(packet.SerializeToString(), (COMMAND_IP, COMMAND_PORT))
    print("[SMOKE] Comando enviado a FiraSim en 127.0.0.1:20011")


if __name__ == "__main__":
    main()
