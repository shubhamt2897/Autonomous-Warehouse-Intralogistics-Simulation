cmake_minimum_required(VERSION 3.8)
project(warehouse_description)

find_package(ament_cmake REQUIRED)

# Install the whole models/ tree (model.config + model.sdf.jinja + generated
# model.sdf once produced by warehouse_gz/scripts/generate_world.py).
install(
  DIRECTORY models
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
