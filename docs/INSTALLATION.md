# Build TerraCore on the Pi

The commands assume a checkout containing the ROS package. Check your branch and environment before installing anything.

```bash
git branch --show-current
test -f src/terracore/package.xml && echo "Package found"
uname -m
cat /etc/os-release
source /opt/ros/humble/setup.bash
echo "$ROS_DISTRO"
```

Expect the development branch, a package confirmation, aarch64, Ubuntu 22.04 and humble. If the manifest is missing, check for a nested TerraCore folder or a checkout of the older branch. Resolve any missing ROS installation using the [Humble Ubuntu instructions](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html).

## Build and test on the Pi

Commands assume Ubuntu Server 22.04 arm64 with ROS 2 Humble installed under /opt/ros/humble. Run them in Bash from the repository root on the Pi. Use a clean terminal for the first build. The workspace below stays outside the repository.

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1
sudo apt update
sudo apt install python3-colcon-common-extensions python3-pytest ros-humble-launch-ros ros-humble-sensor-msgs ros-humble-std-msgs ros-humble-std-srvs
mkdir -p ~/terracore_ws/src
ln -s "$PWD/src/terracore" ~/terracore_ws/src/terracore
cd ~/terracore_ws
colcon build --symlink-install --packages-select terracore
source install/setup.bash
python3 -m unittest discover -s src/terracore/test -v
```

Create the symlink once. If it already exists, verify its target with `readlink -f ~/terracore_ws/src/terracore`. Skip the symlink step if using an existing colcon workspace that already contains the package.

## Verify the overlay

```bash
ros2 pkg prefix terracore
ros2 pkg executables terracore
```

Expect a path under the workspace install tree and the executable `terracore rover`. If the package is missing, run `colcon list` in the workspace and check the link. If the executable is missing, rebuild after changing setup.py and source the overlay in a fresh terminal.

Continue with the [simulation](USER_GUIDE.md). Only hardware mode needs the [GPIO client and daemon](HARDWARE.md). The launch settings in this guide use localhost discovery. Apply the same settings to every terminal on the Pi.
