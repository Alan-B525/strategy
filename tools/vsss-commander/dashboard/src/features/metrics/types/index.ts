export interface RobotMetrics {
  robot_id: number;
  stability_score: number;
  motor_stress: number;
  distance_traveled: number;
  angular_jitter: number;
}

export interface SessionMetrics {
  level: number;
  duration: number;
  time_remaining: number;
  score_yellow: number;
  score_blue: number;
  possession_yellow: number;
  possession_blue: number;
  status: 'running' | 'finished';
  robots: Record<number, RobotMetrics>;
}
