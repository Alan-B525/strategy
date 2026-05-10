import socket
import time
import os
import sys
import subprocess
import json
import math
import argparse
from dataclasses import dataclass, asdict
from typing import List, Dict

# Raíz del proyecto
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.protobuf import packet_pb2, replacement_pb2

@dataclass
class RobotMetrics:
    robot_id: int
    stability_score: float = 100.0
    motor_stress: float = 0.0
    distance_traveled: float = 0.0
    last_pos: tuple = None
    last_orientation: float = None
    angular_jitter: float = 0.0

@dataclass
class SessionMetrics:
    level: int
    duration: float
    time_remaining: float
    score_yellow: int = 0
    score_blue: int = 0
    possession_yellow: float = 0.0  # % de tiempo en campo rival
    possession_blue: float = 0.0
    ball_in_yellow_half_time: float = 0.0
    ball_in_blue_half_time: float = 0.0
    robots: Dict[int, RobotMetrics] = None
    status: str = "running"  # running, finished

class VSSSEvaluator:
    def __init__(self, level: int, student_strategy: str, duration: int = 120):
        self.level = level
        self.student_strategy = student_strategy
        self.duration = duration
        self.start_time = None
        self.metrics_file = "session_metrics.json"
        
        # BOSS Mapping
        self.boss_strategies = {
            1: "follow",
            2: "roles",
            3: "attack",
            4: "pro",
            5: "layered"
        }
        
        self.metrics = SessionMetrics(
            level=level,
            duration=duration,
            time_remaining=duration,
            robots={i: RobotMetrics(robot_id=i) for i in range(3)}
        )
        
        # Sockets
        self.vision_sock = self._setup_vision_socket()
        self.command_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
    def _setup_vision_socket(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
        except AttributeError:
            pass
        sock.bind(("", 10002))
        mreq = socket.inet_aton("224.0.0.1") + socket.inet_aton("0.0.0.0")
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
        sock.setblocking(False)
        return sock

    def _reset_ball_pos(self):
        """Envía un paquete de reemplazo para poner la pelota en el centro."""
        packet = packet_pb2.Packet()
        packet.replace.ball.x = 0.0
        packet.replace.ball.y = 0.0
        packet.replace.ball.vx = 0.0
        packet.replace.ball.vy = 0.0
        
        self.command_sock.sendto(packet.SerializeToString(), ("127.0.0.1", 20011))
        time.sleep(0.5) 

    def run(self):
        print(f"--- INICIANDO DESAFÍO NIVEL {self.level} ---")
        print(f"Oponente: {self.boss_strategies[self.level]}")
        
        # Lanzar procesos
        student_proc = subprocess.Popen([sys.executable, "core/runner.py", "yellow", self.student_strategy])
        boss_proc = subprocess.Popen([sys.executable, "core/runner.py", "blue", self.boss_strategies[self.level]])
        
        self.start_time = time.time()
        last_save = 0
        
        try:
            while self.metrics.time_remaining > 0:
                now = time.time()
                self.metrics.time_remaining = max(0, self.duration - (now - self.start_time))
                
                try:
                    data, _ = self.vision_sock.recvfrom(65535)
                    env = packet_pb2.Environment()
                    env.ParseFromString(data)
                    self._update_metrics(env)
                except BlockingIOError:
                    pass
                
                # Guardar métricas cada 500ms para el Dashboard
                if now - last_save > 0.5:
                    self._save_metrics()
                    last_save = now
                    print(f"Tiempo: {self.metrics.time_remaining:.1f}s | Score: Y {self.metrics.score_yellow} - B {self.metrics.score_blue}", end="\r")
                
                time.sleep(0.016)
                
        except KeyboardInterrupt:
            print("\nDesafío interrumpido por el usuario.")
        finally:
            self.metrics.status = "finished"
            self._save_metrics()
            student_proc.terminate()
            boss_proc.terminate()
            print(f"\n--- DESAFÍO FINALIZADO ---")
            print(f"Reporte generado en: {self.metrics_file}")

    def _update_metrics(self, env):
        frame = env.frame
        ball = frame.ball
        
        half_length = 0.85 # FiraSim default half length (aprox)
        goal_width_half = 0.20
        
        # 1. Detección de Goles
        if abs(ball.y) < goal_width_half:
            if ball.x > half_length + 0.05:
                self.metrics.score_yellow += 1
                self._reset_ball_pos() 
            elif ball.x < -half_length - 0.05:
                self.metrics.score_blue += 1
                self._reset_ball_pos()

        # 2. Posesión Táctica
        if ball.x > 0:
            self.metrics.ball_in_blue_half_time += 0.016
        else:
            self.metrics.ball_in_yellow_half_time += 0.016
            
        total_time = max(1, self.metrics.ball_in_blue_half_time + self.metrics.ball_in_yellow_half_time)
        self.metrics.possession_yellow = (self.metrics.ball_in_blue_half_time / total_time) * 100
        
        # 3. Métricas de Robots (Estabilidad y Estrés)
        for robot in frame.robots_yellow:
            m = self.metrics.robots[robot.robot_id]
            
            # Distancia y Estabilidad Angular
            if m.last_pos:
                dist = math.hypot(robot.x - m.last_pos[0], robot.y - m.last_pos[1])
                m.distance_traveled += dist
                
                # Jitter Angular (Cambios bruscos de orientación no deseados)
                if m.last_orientation is not None:
                    ang_diff = abs(robot.orientation - m.last_orientation)
                    if ang_diff > math.pi: ang_diff = abs(ang_diff - 2*math.pi)
                    
                    if ang_diff > 0.3:
                        m.angular_jitter += ang_diff
                        m.stability_score = max(0, m.stability_score - 0.5)
            
            m.last_pos = (robot.x, robot.y)
            m.last_orientation = robot.orientation

    def _save_metrics(self):
        with open(self.metrics_file, "w") as f:
            data = asdict(self.metrics)
            json.dump(data, f, indent=4)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--level", type=int, default=1)
    parser.add_argument("--strategy", type=str, default="follow")
    parser.add_argument("--duration", type=int, default=60)
    args = parser.parse_args()
    
    evaluator = VSSSEvaluator(level=args.level, student_strategy=args.strategy, duration=args.duration)
    evaluator.run()
