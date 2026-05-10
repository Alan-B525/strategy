import socket
import time
import os
import sys
import ipaddress
import argparse

# Aseguramos que la raíz del proyecto esté en el path para poder importar módulos de otros directorios
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.protobuf import packet_pb2
from strategies.beginner.strategy_follow_ball import StrategyFollowBall
from strategies.beginner.strategy_roles import StrategyRoles
from strategies.intermediate.strategy_attack_defense import StrategyAttackDefense
from strategies.competitive.strategy_pro_tactical import StrategyProTactical
from strategies.competitive.strategy_press_counter import StrategyPressCounter
from strategies.competitive.strategy_layered_competitive import StrategyLayeredCompetitive
from core.runtime_metrics import RuntimeMetrics

# Configuraciones de red predeterminadas
VISION_IP = os.getenv("VISION_IP", "0.0.0.0")
VISION_PORT = int(os.getenv("VISION_PORT", "10002"))
VISION_MULTICAST_ADDRESS = os.getenv("VISION_MULTICAST_ADDRESS", "224.0.0.1")
COMMAND_IP = os.getenv("COMMAND_IP", "127.0.0.1")
COMMAND_PORT = int(os.getenv("COMMAND_PORT", "20011"))


def parse_args():
    parser = argparse.ArgumentParser(description="Runner de estrategias VSSS para FiraSim")
    parser.add_argument("team", choices=["yellow", "blue"], help="Equipo a controlar")
    parser.add_argument(
        "strategy",
        choices=["follow", "roles", "attack", "pro", "press", "layered"],
        help="Estrategia a ejecutar",
    )
    parser.add_argument(
        "--metrics-interval",
        type=float,
        default=10.0,
        help="Intervalo en segundos para imprimir metricas runtime",
    )
    parser.add_argument(
        "--metrics-file",
        default="",
        help="Ruta para exportar metricas en JSONL (opcional)",
    )
    parser.add_argument(
        "--max-seconds",
        type=float,
        default=0.0,
        help="Detiene el runner automaticamente luego de N segundos (0 = sin limite)",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    team_str = args.team.lower()
    strategy_str = args.strategy.lower()

    is_yellow = (team_str == "yellow")
    metrics = RuntimeMetrics()
    
    # Seleccionamos la estrategia
    if strategy_str == "follow":
        strategy = StrategyFollowBall(team_yellow=is_yellow)
        print(f"Iniciando Estrategia 'Seguir Pelota' para el equipo {team_str}")
    elif strategy_str == "roles":
        strategy = StrategyRoles(team_yellow=is_yellow)
        print(f"Iniciando Estrategia 'Roles' para el equipo {team_str}")
    elif strategy_str == "attack":
        strategy = StrategyAttackDefense(team_yellow=is_yellow)
        print(f"Iniciando Estrategia 'Ataque-Defensa' para el equipo {team_str}")
    elif strategy_str == "pro":
        strategy = StrategyProTactical(team_yellow=is_yellow)
        print(f"Iniciando Estrategia 'Pro Tactical' para el equipo {team_str}")
    elif strategy_str == "press":
        strategy = StrategyPressCounter(team_yellow=is_yellow)
        print(f"Iniciando Estrategia 'Press Counter' para el equipo {team_str}")
    elif strategy_str == "layered":
        strategy = StrategyLayeredCompetitive(team_yellow=is_yellow)
        print(f"Iniciando Estrategia 'Layered Competitive' para el equipo {team_str}")
    else:
        print("Estrategia no reconocida. Usa 'follow', 'roles', 'attack', 'pro', 'press' o 'layered'.")
        return

    print(
        f"[INFO] Vision={VISION_IP}:{VISION_PORT} | "
        f"Command={COMMAND_IP}:{COMMAND_PORT} | "
        f"VisionMulticast={VISION_MULTICAST_ADDRESS}"
    )

    # Sockets UDP
    vision_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # Permitir que múltiples procesos escuchen el mismo puerto
    vision_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        vision_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
    except AttributeError:
        pass # SO_REUSEPORT puede no estar disponible en todos los sistemas

    vision_socket.bind((VISION_IP, VISION_PORT))
    vision_socket.setblocking(False)

    # FiraSim suele publicar vision por multicast (ej. 224.0.0.1:10002).
    try:
        multicast_ip = ipaddress.ip_address(VISION_MULTICAST_ADDRESS)
        if multicast_ip.is_multicast:
            mreq = socket.inet_aton(VISION_MULTICAST_ADDRESS) + socket.inet_aton("0.0.0.0")
            vision_socket.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
            print(f"[INFO] Suscrito a multicast de vision en {VISION_MULTICAST_ADDRESS}:{VISION_PORT}")
    except ValueError:
        print(f"[WARN] VISION_MULTICAST_ADDRESS invalida: {VISION_MULTICAST_ADDRESS}")
    except OSError as e:
        print(f"[WARN] No se pudo unir al multicast {VISION_MULTICAST_ADDRESS}: {e}")

    command_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    last_vision_ts = time.time()
    no_vision_warn_ts = 0.0
    runner_start = time.time()

    try:
        while True:
            metrics.tick_loop()

            if args.max_seconds > 0 and (time.time() - runner_start) >= args.max_seconds:
                print(f"[INFO] max-seconds={args.max_seconds} alcanzado. Cerrando runner.")
                break

            # 1. Recibir datos de visión
            try:
                data, addr = vision_socket.recvfrom(65535)
                env = packet_pb2.Environment()
                env.ParseFromString(data)
                metrics.on_vision_packet()
                last_vision_ts = time.time()
                
                # Depuración: imprimir cada 60 frames (aprox 1 seg)
                if not hasattr(main, "counter"): main.counter = 0
                main.counter += 1
                if main.counter % 60 == 0:
                    y_count = len(env.frame.robots_yellow)
                    b_count = len(env.frame.robots_blue)
                    print(f"[DEBUG] Datos recibidos. Robots: Amarillo={y_count}, Azul={b_count}. Pelota detectada: {'Sí' if env.frame.ball else 'No'}")

                # 2. Calcular comandos usando la estrategia seleccionada
                robot_commands = strategy.calculate_commands(env)

                # 3. Empaquetar y enviar
                packet = packet_pb2.Packet()
                for cmd in robot_commands:
                    new_cmd = packet.cmd.robot_commands.add()
                    new_cmd.CopyFrom(cmd)

                if len(robot_commands) > 0:
                    command_socket.sendto(packet.SerializeToString(), (COMMAND_IP, COMMAND_PORT))
                    metrics.on_command_packet(robot_commands)
                    if main.counter % 60 == 0:
                        sample = robot_commands[0]
                        print(
                            f"[DEBUG] Comandos enviados: {len(robot_commands)} | "
                            f"R{sample.id} L={sample.wheel_left:.1f} R={sample.wheel_right:.1f}"
                        )

            except BlockingIOError:
                now = time.time()
                if (now - last_vision_ts) > 2.0 and (now - no_vision_warn_ts) > 2.0:
                    print(
                        "[WARN] Sin paquetes de vision por >2s. "
                        "Revisa FiraSim multicast 224.0.0.1:10002, VISION_MULTICAST_ADDRESS y firewall local."
                    )
                    metrics.on_no_vision_warning()
                    no_vision_warn_ts = now
            except Exception as e:
                metrics.on_parse_error()
                print(f"Error: {e}")

            if metrics.should_report(args.metrics_interval):
                print(metrics.format_human())
                if args.metrics_file:
                    metrics.append_jsonl(
                        args.metrics_file,
                        extra_fields={
                            "team": team_str,
                            "strategy": strategy_str,
                            "event": "periodic",
                        },
                    )

            time.sleep(0.016) # ~60 FPS

    except KeyboardInterrupt:
        print("\nDeteniendo estrategia...")
    finally:
        print(metrics.format_human())
        if args.metrics_file:
            metrics.append_jsonl(
                args.metrics_file,
                extra_fields={
                    "team": team_str,
                    "strategy": strategy_str,
                    "event": "final",
                },
            )
        vision_socket.close()
        command_socket.close()

if __name__ == "__main__":
    main()
