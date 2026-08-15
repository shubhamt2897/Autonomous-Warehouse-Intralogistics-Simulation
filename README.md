# Autonomous Warehouse Intralogistics Simulation

<img src="media/top_view_layout.png" alt="Top-down layout of the full simulation" width="100%">

A complete Gazebo (gz-sim 8 / Harmonic) simulation of an autonomous
warehouse cargo-loading and sortation pipeline, built as an intralogistics
implementation study: infeed conveyors feed an AGV-carried collection bin
→ a real FANUC 6-axis arm sorts each parcel to a conveyor or a hold buffer
→ an omni-directional T-junction sorter routes it to the correct truck lane
→ telescopic conveyors deliver it deep into the trailer → a bimanual
mobile-manipulator robot stages it on the in-truck shelving. **No robot
motion, no controllers, no ROS 2 nodes beyond launching the static world**
— this phase models the environment and equipment layout only.

## Purpose

This layout is a concept study for **end-to-end goods-to-truck automation**
— removing manual handling from the entire parcel journey, from inbound
arrival to final placement inside the delivery vehicle. Every stage in the
pipeline (infeed, sortation, buffering, rejection handling, truck loading,
and in-truck placement) is modeled as a candidate for autonomous material
handling equipment or mobile robotics, with the FANUC sort arm and the
bimanual in-truck manipulator standing in for the two points where robotic
manipulation replaces a human picker.

## Intended process flow

```mermaid
flowchart TD
    A[Inbound AGV / infeed conveyor] --> B[Collection bin]
    B --> C[FANUC sort robot + vacuum gripper]
    C -->|send| D[Routing conveyor<br/>Camera A/B vision check]
    C -->|hold| E[Buffer rack 1 / 2]
    E -.->|re-pick when scheduled| C
    D --> F[T-junction omni sorter]
    F -->|lane 1 / lane 2| G[Telescopic conveyor]
    F -->|reject| H[Reject station]
    G --> I[Truck interior]
    I --> J[Bimanual mobile-manipulator robot]
    J --> K[Shelf placement]
```

The FANUC sort robot is the only manipulator at the sort station — a
third-party decision layer (not modeled here) would decide, per parcel,
whether to send it straight through or hold it on a buffer rack for
later re-sequencing; there's no separate robot at the buffer.

## Environment note

This was built against what's actually installed on this machine: **Ubuntu
22.04 + ROS 2 Humble**, with `ros-gz` built against **Gazebo Harmonic
(gz-sim 8.14)** rather than Humble's default Fortress. Nothing here is
distro-specific; the same packages, launch file, and worlds should work
unmodified on ROS 2 Jazzy / Ubuntu 24.04 too (`ros_gz_sim` has the same
launch API on Jazzy).

## Dependencies

- ROS 2 (Humble, as installed here) with `ros_gz_sim`, `ros_gz_bridge` (the
  `ros-gz` Harmonic meta-package: `ros-humble-ros-gzharmonic*` on this
  machine).
- `colcon` (`python3-colcon-common-extensions`).
- `gz sim` 8.x on `PATH` (confirm with `gz sim --version`).

**Python PATH gotcha**: if you have Anaconda/Miniconda installed, its
`python3` may shadow the system one on `PATH`. `colcon build` needs the
*system* `python3` (the one with ROS's `catkin_pkg` etc. installed). If
`colcon build` fails with `ModuleNotFoundError: No module named
'catkin_pkg'`, run:

```bash
export PATH="/usr/bin:$PATH"
```

before building, or otherwise make sure `which python3` resolves to
`/usr/bin/python3` in the shell you build from. If a previous build already
ran with the wrong interpreter, delete `build/ install/ log/` first —
CMake caches the interpreter path and won't pick up the PATH fix otherwise.

## Build

```bash
export PATH="/usr/bin:$PATH"       # see PATH gotcha above, skip if not needed
source /opt/ros/humble/setup.bash  # or your ROS 2 distro's setup.bash
colcon build --symlink-install
```

## Run

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch warehouse_gz world.launch.py
```

If you want to do it in one shell command from the workspace root:

```bash
bash -lc 'source /opt/ros/humble/setup.bash && source install/setup.bash && ros2 launch warehouse_gz world.launch.py'
```

This sets `GZ_SIM_RESOURCE_PATH` to `warehouse_description`'s installed
`models/` directory and starts `gz sim -r` on
`warehouse_gz/worlds/warehouse.world`. A Gazebo window should open on first
try, showing the full static scene already running (`-r`).

### Without ROS 2 / colcon at all

`gz sim` is a standalone binary — you can point it straight at the source
tree with no build step, which is useful for quick iteration on the SDF:

```bash
export GZ_SIM_RESOURCE_PATH="$PWD/src/warehouse_description/models"
gz sim -r src/warehouse_gz/worlds/warehouse.world
```

## Gallery

<table>
<tr>
<td align="center">
<img src="media/infeed_conveyor_and_agv.png" height="260"><br>
Infeed conveyors feeding the two collection AGVs, floor route markers
leading toward the sort station.
</td>
<td align="center">
<img src="media/sort_station_fanuc.png" height="260"><br>
FANUC sort robot on its linear rail, vacuum gripper mid-pick from the
collection bin, buffer racks in the background.
</td>
</tr>
<tr>
<td align="center">
<img src="media/camera_inspection.png" height="260"><br>
Camera A/B vision inspection over the routing conveyor, <code>BAY</code>
zone sign visible behind.
</td>
<td align="center">
<img src="media/t_junction_sorter.png" height="260"><br>
T-junction omni-wheel sorter routing parcels toward a telescopic
conveyor lane.
</td>
</tr>
<tr>
<td align="center" colspan="2">
<img src="media/bimanual_in_truck_sorting.png" height="320"><br>
Bimanual mobile-manipulator robot placing a parcel on the in-truck
shelving, telescopic conveyor delivering from behind.
</td>
</tr>
</table>

## Scene contents

- `agv_track_marker` (a floor marker only — the inbound AGV itself isn't
  modeled) feeds **1x** `sort_bin` (0.9x0.6x0.4 m open-top bin, sitting on
  its own tracked lift AGV).
- **1x** `fanuc_m20ia` — a **real** FANUC M-20iA 6-axis arm, pulled from
  [github.com/ros-industrial/fanuc](https://github.com/ros-industrial/fanuc)
  (real STL meshes, BSD-3-Clause), mounted on a raised linear-rail gantry
  with a 6-cup pneumatic vacuum gripper, statically posed reaching down
  into the bin. This one robot either drops a parcel on `routing_conveyor`
  (send) or rides the rail to place it on a hold buffer
  (`buffer_1_rack`/`buffer_2_rack`) — **no separate buffer robot**.
- **1x** `camera_unit` reused as `camera_A` (over the bin/pick area) and
  again as `camera_B` (over `routing_conveyor`, confirming destination
  for the sorter) + **1x** `operator_display` (a screen panel on a post).
- **1x** `routing_conveyor` → a T-junction sorter assembled from small
  reusable pieces (`omni_square_left`/`center`/`right`, 0.7x0.7 m
  omni-wheel transfer squares — reference:
  [BIFA omni conveyor](https://www.bifaconveyor.com/product/omni-conveyor/)
  — connected by `sort_arm_left`/`right` normal roller sections) spanning
  both truck lanes. `rejection_routing` branches off it to **1x**
  `reject_station` (a small counter + a hand-built "REJ" block-pixel
  sign).
- **2x** `lane_1`/`lane_2` (short straight feeder belts) → **2x**
  `telescopic_1`/`telescopic_2` (3-segment nested telescopic boom, shown
  extended, reaching deep into each truck's cargo interior) → **2x**
  `truck` (`trailer` model — cargo box + a simple cab + 6 wheels so it
  reads as a vehicle, not a storage room; wheels sit at outdoor
  yard-ground height, not warehouse-floor height), each with a center
  `aisle` clearance marker, **2x** `truck_shelf_rack`
  (`truckN_shelf_left`/`truckN_shelf_right`, tier spacing derived from
  the parcel height range), and **1x** `Bimanual_agv` — a single
  self-contained mobile-manipulator model (hand-authored wheeled base +
  torso + shoulder yoke, with two **real** arm chains from
  [github.com/Duatic/duatic_dynaarm](https://github.com/Duatic/duatic_dynaarm)
  welded on via fixed joints) statically posed reaching toward the shelf
  on each side, hands turned to face each other and holding a placeholder
  parcel between them.
- `dock_platform` (a raised metal-frame platform on beam legs,
  continuing the floor's Z=0 deck to the trucks) + **2x** `dock_plate`
  (a flush bridging plate at each truck's threshold).
- Perimeter framing: `wall_back` (~3 m nominal height) + `floor`, which
  **stops before the trucks** at the `dock_platform` boundary:
  `yard_floor` is the separate, lower outdoor ground beyond/below it
  where the trucks' wheels actually sit (real loading docks work this
  way — the elevated interior floor ends at the dock platform/door).
- `loading_bay`: a 10x10 m marshalling-floor marker, plus
  `sign_bay`/`sign_dock`: block-letter (primitives-only pixel font) signs
  labeling the loading bay and truck docking area.
- Floor-painted `agv_route_*` lane markers tracing each collection AGV's
  path from the infeed discharge point to the sort-bin pickup area,
  routed around the infeed conveyors' own footprint rather than through
  it.
- Static placeholder parcels scattered through the infeed conveyors,
  bins, buffer racks, T-junction sorter, telescopic conveyors, robot
  end-effector, and truck shelves, so the whole flow reads as an
  operation in progress rather than an empty stage.

Everything is primitives (box/cylinder/sphere/ellipsoid), flat
color-coded materials, one directional light with shadows off, **except**
`fanuc_m20ia` (real STL meshes, ~1.2 MB) and `Bimanual_agv` (real COLLADA
meshes, ~7.6 MB) — see "Scene contents" above for why those two use real
mesh geometry. Everything else stays primitives-only and runs on a
laptop iGPU.

**Memory note**: the real meshes are heavier than the rest of the scene
combined. On a memory-constrained machine (this was built/tested against
a ~2.8 GB WSL2 VM), launching the GUI with other memory-heavy apps
(an IDE, browser, etc.) already running can crash the Gazebo GUI process
during window/render-context creation — a Mesa software-GL segfault
under memory pressure, not an SDF or asset problem. If you hit this,
close other apps first or increase your VM's memory allocation; headless
runs (`gz sim -s`) are unaffected since they skip the renderer entirely.

## How to edit the config

**This phase is hand-authored SDF, not generated.**
`warehouse_gz/config/warehouse_config.yaml` is kept as the single
*documented reference* of every dimension/position — each value tagged
`STATED` (a fixed design requirement) or `ASSUMPTION` (a reasonable
choice where no requirement was given) — but there is no build-time
generator that reads it. If you change a value:

1. Edit the value in `warehouse_gz/config/warehouse_config.yaml` (keeps the
   documentation in sync).
2. Hand-edit the matching number(s) in the corresponding
   `warehouse_description/models/<name>/model.sdf` and/or
   `warehouse_gz/worlds/warehouse.world` — check the neighboring
   `<include>` poses in the world file to see what else depends on the
   value you're changing before shifting it.
3. Re-run `colcon build --symlink-install` (or just re-launch if you only
   touched `worlds/warehouse.world`/`models/*/model.sdf` directly under
   `--symlink-install`, since those are symlinked, not copied).


