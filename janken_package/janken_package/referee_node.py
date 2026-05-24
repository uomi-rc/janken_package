#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup
from std_msgs.msg import String
from janken_package.action import Janken
import time

class JankenReferee(Node):
    def __init__(self):
        super().__init__('janken_referee')
        self.callback_group = ReentrantCallbackGroup()
        self._action_server = ActionServer(
            self, Janken, 'janken',
            self.execute_callback,
            callback_group=self.callback_group
        )
        self.publisher_ = self.create_publisher(String, 'janken_result', 10)
        self.player_hands = {}
        self.get_logger().info('Referee Server is ready!')

    def execute_callback(self, goal_handle):
        name = goal_handle.request.player_name
        hand = goal_handle.request.hand.upper()
        
        self.player_hands[name] = hand
        self.get_logger().info(f'Received: {name} threw {hand}')

        # 2人揃うまで待機
        while len(self.player_hands) < 2:
            feedback_msg = Janken.Feedback()
            feedback_msg.status = f"Waiting for the other player... ({len(self.player_hands)}/2)"
            goal_handle.publish_feedback(feedback_msg)
            time.sleep(1.0) 

        # 判定処理
        names = list(self.player_hands.keys())
        hands = list(self.player_hands.values())
        result_text = self.judge(names[0], hands[0], names[1], hands[1])

        # 結果をTopicで放送
        msg = String()
        msg.data = result_text
        self.publisher_.publish(msg)
        
        # クライアントに終了を通知
        self.get_logger().info(f'Game Result: {result_text}')
        goal_handle.succeed()
        
        # 内部データをクリア（少し待ってから）
        time.sleep(1.0)
        self.player_hands.clear()
            
        return Janken.Result()

    def judge(self, p1, h1, p2, h2):
        if h1 == h2: return f"DRAW! Both threw {h1}"
        wins = {"GU": "CHOKI", "CHOKI": "PA", "PA": "GU"}
        if wins.get(h1) == h2:
            return f"WINNER: {p1} ({h1} vs {h2})"
        else:
            return f"WINNER: {p2} ({h2} vs {h1})"

def main(args=None):
    rclpy.init(args=args)
    node = JankenReferee()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()