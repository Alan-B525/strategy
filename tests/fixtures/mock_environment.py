from core.protobuf import packet_pb2


def build_environment(team_yellow=True):
    env = packet_pb2.Environment()

    env.field.length = 1.5
    env.field.width = 1.3

    ball = env.frame.ball
    ball.x = 0.0
    ball.y = 0.0

    yellow_positions = [(-0.4, -0.2), (-0.25, 0.0), (-0.1, 0.2)]
    blue_positions = [(0.4, -0.2), (0.25, 0.0), (0.1, 0.2)]

    for rid, (x, y) in enumerate(yellow_positions):
        robot = env.frame.robots_yellow.add()
        robot.robot_id = rid
        robot.x = x
        robot.y = y
        robot.orientation = 0.0

    for rid, (x, y) in enumerate(blue_positions):
        robot = env.frame.robots_blue.add()
        robot.robot_id = rid
        robot.x = x
        robot.y = y
        robot.orientation = 3.14159

    return env
