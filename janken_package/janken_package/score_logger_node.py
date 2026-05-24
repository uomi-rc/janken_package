#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from collections import Counter
import threading

class ScoreAnalyzer(Node):
    def __init__(self):
        super().__init__('score_analyzer')
        self.subscription = self.create_subscription(String, 'janken_result', self.listener_callback, 10)
        self.db = {}
        self.get_logger().info('--- Janken Analysis Terminal ---')
        self.get_logger().info('Recording in background. Type a name to see stats!')

    def listener_callback(self, msg):
        text = msg.data
        try:
            if "WINNER:" in text:
                parts = text.replace("(", "").replace(")", "").split()
                winner_name = parts[1]
                hand1 = parts[2]
                
                if winner_name not in self.db:
                    self.db[winner_name] = {'wins': 0, 'total': 0, 'hands': []}
                self.db[winner_name]['wins'] += 1
                self.db[winner_name]['total'] += 1
                self.db[winner_name]['hands'].append(hand1)
        except Exception:
            pass

    def show_stats(self, name):
        """入力された名前の統計を表示する"""
        if name not in self.db:
            print(f"\n[Error] '{name}' is not in the database yet.\n")
            return

        data = self.db[name]
        win_rate = (data['wins'] / data['total']) * 100.0
        most_common = Counter(data['hands']).most_common(1)[0][0]
        
        print(f"\n" + "="*30)
        print(f" USER: {name}")
        print(f" Win Rate: {win_rate:.1f}% ({data['total']} games)")
        print(f" Favorite Hand: {most_common}")
        print("="*30 + "\n")

def input_thread(node):
    """キーボード入力を待機するサブスレッド"""
    while rclpy.ok():
        try:
            user_input = input("Enter name to analyze (or Ctrl+C to quit): ").strip()
            if user_input:
                node.show_stats(user_input)
        except EOFError:
            break

def main(args=None):
    rclpy.init(args=args)
    node = ScoreAnalyzer()
    
    # 入力待ち用のスレッドを立てる
    thread = threading.Thread(target=input_thread, args=(node,), daemon=True)
    thread.start()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()