#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from std_msgs.msg import String
from janken_package.action import Janken
import time

class JankenPlayer(Node):
    def __init__(self, node_name):
        super().__init__(node_name)
        self.subscription = self.create_subscription(String, 'janken_result', self.result_callback, 10)
        self.action_client = ActionClient(self, Janken, 'janken')

    def send_goal(self, name, hand):
        self.get_logger().info('Connecting to server...')
        self.action_client.wait_for_server()
        
        goal_msg = Janken.Goal()
        goal_msg.player_name = name
        goal_msg.hand = hand
        
        self._send_goal_future = self.action_client.send_goal_async(
            goal_msg, 
            feedback_callback=self.feedback_callback
        )
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected.')
            return
        
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        # 審判から「終了」を受け取ったらここに来る
        self.get_logger().info('Action complete. Result received.')
        time.sleep(1.5) # 結果表示を待つための余裕が欲しい
        rclpy.shutdown() 

    def feedback_callback(self, feedback_msg):
        self.get_logger().info(f'STATUS: {feedback_msg.feedback.status}')

    def result_callback(self, msg):
        print("\n" + "="*40 + "\n" + f" RESULT: {msg.data} " + "\n" + "="*40 + "\n")

def main(args=None):
    rclpy.init(args=args)
    print("=== ROS 2 JANKEN GAME ===")
    name = input("Enter Your Name: ")
    hand = input("Enter Hand (GU / CHOKI / PA): ").upper()
    
    node = JankenPlayer(f'player_{name.lower()}')
    node.send_goal(name, hand)
    
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        if rclpy.ok():
            node.destroy_node()
            rclpy.shutdown()

if __name__ == '__main__':
    main()