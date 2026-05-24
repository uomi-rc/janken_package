cmake_minimum_required(VERSION 3.5)
project(janken_package)

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclpy REQUIRED)
find_package(std_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)

# アクションの生成
rosidl_generate_interfaces(${PROJECT_NAME}
  "action/Janken.action"
  "srv/GetScore.srv"
)

# Pythonファイルのインストール設定
install(PROGRAMS
  janken_package/referee_node.py
  janken_package/player_node.py
  janken_package/score_logger_node.py
  DESTINATION lib/${PROJECT_NAME}
)

# ament環境のセットアップ
ament_package()