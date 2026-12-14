# Software design description

## Components

The package lives in `src/terracore`. The launch file creates one Python node. Keeping sensor checks and motion decisions in one process avoids making motor actuation depend on external subscribers.

| Source | Responsibility |
| --- | --- |
| launch/rover.launch.py | Declare typed startup arguments and set the namespace |
| terracore/node.py | Handle ROS requests, schedule timers, publish snapshots and append CSV rows |
| terracore/core.py | Decide motion, validate ranges and convert metres to CircuitVault records |
| terracore/board.py | Own pigpio outputs, alternate sonar triggers and collect pulse widths |

## Control flow

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Armed: start with valid ranges
    Armed --> Active: next control tick
    state Active {
        [*] --> Moving
        Moving --> Avoiding: one side blocked in forward
        Avoiding --> Moving: clear or phase changes
        Moving --> Blocked: both blocked in forward
        Avoiding --> Blocked: both blocked
        Blocked --> Avoiding: one clears
        Blocked --> Moving: both clear
    }
    Active --> Halted: stop, timeout, fault or completion
    Armed --> Halted: stop or fault
    Halted --> Armed: fresh start
```

Active and Halted group behaviors in this diagram. The reported stop states are `stopped`, `complete`, `sensor_fault` and `loop_timeout`. The armed state may pass before a status report. Each new run resets the phase to forward. Time in avoidance consumes the phase budget. Time blocked pauses that budget while the overall deadline continues.

## Timing and ownership

The control timer requests a tick every 50 ms. Monotonic time drives deadlines. ROS time stamps published ranges, and wall-clock seconds timestamp the CSV. The code checks the runtime limit before the loop gap and range validity. Software timing depends on the process continuing to run.

The hardware timer triggers one sensor every 80 ms. Each side normally gets a turn every 160 ms. A lock protects samples shared with pigpio callbacks. The driver pairs rising and falling edges inside a 35 ms window and handles 32-bit tick wrap. Pulse width in microseconds multiplied by 0.0001715 yields metres. An unanswered ping is invalidated on the next trigger. Samples older than 350 ms expire.

On a direction change the driver clears both PWM duties and all direction pins before applying the new pattern. Left pivot reverses the left motors. Right pivot reverses the right motors. Repeated commands cause no new GPIO writes. There is no measured speed feedback or programmed reversal delay. Check the driver's switching requirements before powered tests.

## Failure boundaries

The single executor also handles disk writes. A slow file flush can delay control. The loop timeout takes effect only after execution resumes. Cleanup attempts individual output resets, cancels sonar callbacks and disconnects the client. A daemon failure can prevent these operations. The design requires independent physical control over motor power.
