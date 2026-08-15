cmake_minimum_required(VERSION 3.8)
project(warehouse_gz)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch config worlds
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
