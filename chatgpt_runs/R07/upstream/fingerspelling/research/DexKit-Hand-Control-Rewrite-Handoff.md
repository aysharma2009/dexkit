# DexKit hand control: research, engineering specification, and implementation assignment

**Prepared | 21 December 2026 | Intended first hardware session: 22 December 2026**

**To the next coding model:** Read this document completely before making changes. Your assignment is to research, design, implement, test and package a new hand-only control stack for the existing physical DexKit-derived foam hand. Do not simply improve the old normalized motor-position controller. The objective is reliable, repeatable physical finger motion, not impressive software complexity or fast demonstrations. Work through everything that can be verified offline; stop only at genuine hardware-dependent questions. Do not activate hardware yourself. The operator will perform supervised, low-force bench verification later.

## 1. What the owner actually wants

The owner has a right-handed anthropomorphic soft robotic hand. Every ordinary finger has two separately driven tendon strings: one pulls it closed (flexion) and one pulls it back open (extension). The thumb and index have additional sideways actuation. The strings cannot push. When one string is taken up, the antagonist must be let out. Simply moving the two motors the same number of ticks in opposite directions does not work: their spools, routing, starting slack, deformation and friction are different. The hand is soft; even when the motors reach the requested angles, the finger itself may be in a different physical position than last time. Previous tendon failures and repairs make protecting the strings especially important.

The user's priority is accurate control of the physical hand. The user is **not** asking for the gantry, object recognition, autonomous grasp planning, reinforcement learning, imitation learning, ROS, a mobile app, or a new mechanical design. The user plans to test the hand tomorrow. Deliver an actually runnable, mock-tested first version, with a short guided bench checklist and a clear path to improve accuracy after collecting real data. Keep the interface simple enough that the operator can select a finger and ask for a meaningful degree of curling or opening without thinking about 13 motor IDs.

The user previously explored camera calibration and fiducial tracking, and reported not having stickers. Do not make custom tags or a new sensor purchase prerequisites. A camera, if available and usable, is optional for the first session and strongly preferred for eventual measured pose accuracy; no claim of true physical accuracy without a physical measurement. Mechanical repairs since the last GitHub commit are possible.

### Success in priority order

1. Fail safely: no accidental motion on connection, no opposing motors running against each other, no unbounded search or unintended winding, no automatic movement after a fault or restart.
2. Get a single verified flexor/extensor pair to perform reproducible partial close and open movements without fighting, binding, losing its reference, or exceeding calibrated travel.
3. Calibrate each finger independently; find direction-specific, repeatable actuation curves. Use the load signal only as a cautiously qualified proxy, not a force sensor.
4. Repeat a target from both directions and measure how much the physical pose differs. Quantify both accuracy to the target and repeatability across trials.
5. Generalize to all five fingers, then thumb/index lateral motion. Support simple poses and an optional wrist, which remains disabled until separately verified.
6. Incorporate actual pose feedback when observable. Avoid pretending that a motor encoder is a fingertip sensor.

## 2. Repository, provenance, and scope

- Repository: https://github.com/aysharma2009/dexkit
- Default branch: `main`. Latest commit found in this audit: `b296c13834da0d7de28ae628cf93c00bc7f4c71c`, dated 2 October 2026, concerning automatic tight-limit calibration. Pin this as the historical baseline; recheck the branch and any newer local changes before implementation.
- No checkout was present in this chat's working folder. Repository files were readable through GitHub. The previous local November/December camera-control work could not be located in the repository during the audit. Do not assume that the October state is the complete or currently wired hardware state.
- Preserve the old branch and calibration data. Make a clean new package/branch (e.g. `hand-control-v2`) or an isolated project inside a new working tree. A full rewrite means redesigning high-level control and calibration. It does **not** mean discarding the validated servo protocol or repeating old mistakes in it. Reuse or reimplement proven transport semantics with parity tests; keep old software available as a historical comparator. Do not push destructive changes to `main` or overwrite the owner's existing calibration.
- Before coding, fetch the full repository and read `CONTEXT.md`, `CALIBRATION.md`, `HOW_TO_USE.md`, `README.md`, `config/hand.yaml`, `src/dexkit/config.py`, `src/dexkit/hw/feetech_protocol.py`, `src/dexkit/hw/feetech_hand.py`, `src/dexkit/hw/safety.py`, `src/dexkit/tools/calibrate_hand.py`, `tests/test_feetech_packets.py`, `tests/test_hand_driver.py`, `tests/test_servo_audit.py`, `tests/test_vendor_sdk_parity.py`, and `config/poses/`. Audit the code, not just its prose.

### Historical hardware observations

| Item | Repository evidence / status |
|---|---|
| Hand | Right hand; foam core, textile skin, routed tendons and servo winches; 12 tendon servos and one forearm-roll servo |
| Servo family | Feetech HLS; repository reports finger model number 3082, firmware 3.43; roll number 3594, firmware 3.41; configured roll model HLS3640M; confirm actual attached models |
| Bus | Waveshare Bus Servo Adapter (A), WCH CH343 USB, ID 1a86:55d3; 1,000,000 baud was observed working; historical fallback 115,200; only supervised read-only discovery initially |
| Power | Historical supply 7.4 V, measured reported servo 7.1–7.3 V; previous config voltage window 6.0–8.4 V; confirm suitability with actual equipment documentation and supervisor |
| Operating mode | Finger servos were in multi-turn position mode; EEPROM angle limits reportedly both zero. A roll-mode reading conflicted with later readback. Require explicit validated mode on any servo before motion. Do not alter persistent settings automatically. |
| Reference loss | Motor multi-turn count was observed to lose whole turns on power cycling (example: 22191 became 1711). Reconnection is NOT proof of known hand pose. |
| Operating systems | Old project was Python 3.10+ and macOS/Linux oriented; owner now uses Windows as well. Support COM ports and Windows terminal explicitly. |
| Prior mechanical issue | Tendon string breakage and re-anchoring were reported historically. Old spans and load ceilings are not certified safe after modifications. |

### Motor map (from historically bench-confirmed labels and current `config/hand.yaml`)

The following numbers are historical software data. They are NOT new motion commands or safety limits. Each motor must be checked against its actual tendon and verified unloaded reference. The signed difference `tight - slack` matters; do not assume every servo winds in the same count direction.

| ID | Name | Role | Old slack ticks | Old tight ticks | Old span ticks | Old enabled |
|---:|---|---|---:|---:|---:|---|
| 0 | pinky_flex | Pinky flex | 3944 | 12093 | +8149 | yes |
| 1 | thumb_extend | Thumb extend | 3572 | 5158 | +1586 | no |
| 2 | ring_flex | Ring flex | 369 | 3553 | +3184 | yes |
| 3 | index_adduct | Index toward thumb | 3329 | 2376 | -953 | yes |
| 4 | index_flex | Index flex | 299 | 4372 | +4073 | yes |
| 5 | middle_extend | Middle extend | 3986 | 5374 | +1388 | no |
| 6 | middle_flex | Middle flex | 2944 | 7954 | +5010 | yes |
| 7 | index_extend | Index extend | 2400 | 3541 | +1141 | no |
| 8 | thumb_flex | Thumb flex | -558 | -3062 | -2504 | yes |
| 9 | ring_extend | Ring extend | 725 | 2075 | +1350 | no |
| 10 | thumb_adduct | Thumb toward mid-palm | 3500 | 5403 | +1903 | yes |
| 11 | pinky_extend | Pinky extend | 2780 | 4052 | +1272 | no |
| 12 | roll | Forearm twist; historical neutral 1465 ticks, +/-90 deg | — | — | — | separate |

Pair map (flexor, extensor): **thumb (8,1); index (4,7); middle (6,5); ring (2,9); pinky (0,11)**. Extra tendons 3 and 10 are cross-axis actuators, not substitutes for any extensor. Treat these as coupled with relevant flexion pairs; isolate them until measured. `CONTEXT.md` includes early, inconsistent statements about guessed names, roll calibration and all-positive winding direction. Later wiring table plus current YAML are better evidence for historical mapping. Inverted signs on IDs 3 and 8 are an explicit warning to verify the hardware rather than copy the older prose. Keep IDs separate from array indices and from human-friendly finger names.

## 3. Root-cause analysis of the original software

The old software did not truly control physical finger pose. It represented user commands as 12 normalized motor pulls. `FeetechHand.fingers_to_ticks()` first computes `slack + u * span`; then, for active antagonist pairs, unwinds the opponent by a fixed fraction of the other motor's span, capped at 1000 ticks in the current YAML. `AntagonistLimit` reduces normalized opposing pulls when their sum exceeds a limit. This assumes that motor-space fractions and a fixed payout formula are reasonable proxies for tendon length and internal tension. In the repository's actual bench notes, active extensors resisted flexors so badly that the fist and open poses were unreliable. All five extensors were then disabled: the hand depended on elastic foam rebound to open. This may be an acceptable fallback, but it is not a solution to deliberate bidirectional control.

Additional issues and audit targets:

- The old open reference could be established from whatever pose happened to be present on connect. A curled hand was consequently mistaken for an open hand. A state-file restore estimated whole revolutions by comparing previous and new encoder counts; this is not a proof of physical reference when a tendon has slipped or a motor was moved unpowered.
- The old driver commanded positions and reported normalized motor actuation as `HandState.fingers`. It did not observe fingertip locations, finger curvature, or pose. Motor arrival is not pose arrival.
- `get_state()` could fill missing positions using previous readings or zero and missing load using zero; these substitutions are unsafe inputs into closed-loop tension decisions. In v2, missing must mean invalid/stale, never low force or known position.
- `connect()` in the old driver enabled torque after reading positions. The new connection lifecycle must be read-only by default and must not arm by implication. It must treat a missing mode read as unknown and check write acknowledgements/readback. An acknowledgement of a bus write is not movement confirmation.
- The old `LoadWatch` used absolute load and a high configured stall floor, sometimes in a regime where the position-mode torque cap prevented that trigger from being attainable; verify the exact actual register semantics before comparing them. The old auto tight routine used load or following error as a stop condition. Do not use deliberate end-stop loading or string strain to establish a new limit automatically.
- Audit a vector indexing risk: `ticks_to_fingers()` operates on the full `_slack` and `_span` vectors, but the old per-stall branch calls it with a one-element slice and then selects `[0]`. A broadcast may use finger zero's calibration for another ID; write a nonzero-ID regression test rather than relying on the old result.
- Position encoding is sign-magnitude, not signed two's complement, according to the existing implementation. A stale docstring says 0–4095 although the implementation and physical observations allow multi-turn positions. Test signed ranges, wraps, ambiguity, packet length, checksum, echo suppression and wrong-ID packets. Validate numeric ranges before encoding.
- Telemetry is currently polled separately from some command paths. No safe design should require a UI to happen to poll state for safety to run.

## 4. Research brief: what physics and the literature imply

### 4.1 Tendon displacement, joint motion, tension, and motor effort are different

Define `p_i` = measured motor encoder ticks, `s_i` = verified sign (+1 or -1), `x_i` = positive take-up relative to a reference, e.g. `x_i = s_i * (p_i - p_ref_i)` initially in ticks. An approximate physical conversion is `length_i = integral r_eff_i(theta) dtheta` where `dtheta = 2*pi*dp/4096` if the encoder interpretation is confirmed. Effective spool radius varies if string layers wind up. A physical millimeter conversion is optional until radius and winding geometry are measured. Calibrate independently in signed take-up ticks rather than incorrectly treating equal ticks as equal cable length.

Let `q` be a chosen physical finger pose feature, such as a projected bend angle, normalized curl measured from a camera, or fingertip location. Let `ell_i(q)` be the demanded tendon path length. A simple unilateral elastic model is `T_i = max(0, k_i * (ell_i(q) - (L_i - x_i)))`, where `L_i` is the reference free tendon length and `x_i` is take-up in physical length units. This is a conceptual model, not a calibrated force law for this hand. A tendon can be slack (zero tension), and shortening a slack tendon may yield no motion. If both tendon paths are too short simultaneously, internal stress can rise even if the finger stays still. Friction, foam compression, textile drag, deformation, changing geometry, creep, and direction of travel mean all these quantities vary.

A simple joint analogy: net bending torque is related to the difference in the opposing tensions weighted by their moment arms; a shared component of tension can alter stiffness and internal stress without moving the finger. In a soft continuum hand there is not necessarily one rigid hinge with a fixed moment arm. Therefore separating desired motion from internal tension management is the key insight. Do not use equal normalized pulls as a physical tension sum.

### 4.2 Research-supported controller families

**Antagonistic puller/follower control.** The literature addresses loss of tension and backlash in paired drives, including controllers in which the active tendon produces desired movement and the other follows to manage slack/tension [R4]. Use this as the conceptual basis for a guarded paired controller. There are no calibrated tendon force sensors on the present hand; therefore a follower using motor-load observations is only an approximate, conservative fallback, not a verified tension loop.

**Position-based coordination.** Abdallah et al. discuss position-controlled tendon actuators and constrain internal motion using a tendon map, rather than allowing antagonists to fight [R5]. This is a useful model for calibrated feedforward payout. Their rigid-joint assumptions and model accuracy cannot be transferred blindly to this foam hand. Avoid a simplistic equal-angle payout; estimate distinct per-finger paths and allow guarded corrections.

**Tension distribution.** Joint-space torque control with bounded tension allocation is supported by tendon-driven hand research [R6]. If calibrated load cells and a usable pose model are later available, develop constrained tension allocation or optimization. It is not the day-one baseline; no measured tendon tension or reliable moment-arm matrix is available.

**Soft-hand inverse mapping.** CMU researchers studied a foam hand and evaluated data-driven inverse mappings, including relatively simple regression and nearest-neighbor techniques, as well as simulation-assisted learning [R1, R2]. This supports using small empirical maps now instead of assuming rigid-joint kinematics or training a neural network requiring a large dataset. King’s 2026 thesis records limitations such as slack, routing mismatch, friction, relative glove motion, occlusion and material-history effects; the reported repeatability experiments were on their own test articles and setups, not this user's hand [R3].

**Observability.** With actuator position and effort only, multiple physical poses can produce the same readings. It is possible to improve actuator consistency and bound effort without adding sensors, but true physical pose error is unobservable in the general case. Load/current are influenced by motor dynamics, friction, spool radius, contact, temperature, supply and electronics. They may be useful for detecting unexpected resistance, loss of tension, or changes in the mechanism after empirical validation. They cannot directly establish a finger angle, identify a specific object contact, prove slack, or determine tendon force in newtons. Do not conflate load and goal torque register numbers with physical units.

### 4.3 Compare options, then implement the simplest adequate one

| Controller | Strength | Limitation | Decision |
|---|---|---|---|
| Flexor only + foam return | Known historical fallback; fewer active motors | No deliberate extension, foam rebound/hysteresis, drift | Benchmark and safe fallback, never claim full solution |
| Opposite equal ticks or fixed-ratio payout | Simple | Ignores changing geometry, slack and asymmetry; failed historically | Reject |
| Empirical paired position paths + low-effort follower + supervisory logic | Works with existing position-mode hardware; calibratable; explicit bounds | Needs careful telemetry and on-device verification | Recommended v2 inner controller |
| True tension feedback + bounded allocation | More direct control of internal forces | Needs sensors and calibration; not available tomorrow | Future option |
| Empirical pose mapping + visual feedback | Observes actual projected pose; corrects hysteresis and drift | Camera occlusion, view dependence, calibration and tracking | Build optional interface; prioritize after paired motion |
| FEM, MPC, deep learning or RL | May add value later | Too many unmeasured parameters and unrealistic data needs for initial session | Out of initial scope |

## 5. Required new control architecture

Use Python 3.10+ or 3.11+ as appropriate. Minimal dependencies: pyserial, numpy, a validated config format, pytest, optional OpenCV for camera. Use a deterministic simulator and a command-line interface first. No internet or cloud dependency for running the controller. Do not bury control logic inside a graphical interface. Proposed package names below may be adjusted with an explanation.

```text
hand_v2/
  config/             # historical wiring (read-only reference), new session calibration schema
  src/hand_v2/
    transport/        # byte transport, packet validation, group reads/writes, serial/mock
    hardware/         # HLS register definitions, readback, typed telemetry, limits
    calibration/      # reference validation, session profiles, fitting and versioning
    control/          # paired servo coordination, path map, pose estimator, scheduler
    safety/           # only path for any real command, fault state, watchdog, stop
    sensing/          # optional camera, manual labeling, observation confidence
    sim/              # physical-ish plant and fault injection; never secretly used for real tests
    cli.py            # doctor, inspect, simulate, calibrate, bench, pose, stop
  tests/              # transport, model, controller, safety, integration, replay
  docs/               # design rationale, quickstart, bench checklist, source register
  pyproject.toml
```

### 5.1 Separate representations and interfaces

- `ServoTelemetry`: id, monotonic receive timestamp, raw register bytes, signed encoder ticks, speed if validated, load magnitude and direction if validated, voltage, temperature, optional current and moving status, validity/error flags. No fake zero or cached-invalid values. Display raw and interpreted values. Distinguish device error from missing sample.
- `TendonCal`: servo id, measured role, winding sign, current session reference and validity, conservative allowed payout/takeup limits, rate/acceleration and effort bounds, spool assumptions, telemetry calibration status, relevant hardware configuration hash and date. Do not transform an old open/tight pair into a newly validated envelope automatically.
- `PairCal`: pair IDs, baseline measured loading/unloading effort versus movement, safe coordinated path knots for closing and opening, per-branch pose observations, uncertainty, calibration validity and compatibility with current hardware.
- `FingerTarget`: human-facing finger name and desired normalized **observed-or-estimated pose** (0 = verified open, 1 = verified safe curl); optional target feature coordinate. Unlike the old `u`, this is not a fraction of raw motor travel. Reject unreachable requests instead of clamping silently. Store calibration state separately from target and measured state.
- `PoseObservation`: time, source (`camera`, `manual`, `estimated`, `unavailable`), feature vector, valid mask, confidence/uncertainty, units, view/calibration ID. An estimated value is always labeled estimated; unavailable means unavailable.
- `CommandPlan`: planned per-servo take-up/position changes, rationale and pair-specific mode; goes through the supervisor before any driver sees it. No bypass from calibration, manual UI, pose playback or tests.

### 5.2 Single owner of the bus and explicit lifecycle

Use one I/O owner with a deterministic control scheduler. Other threads may publish operator or camera observations but must not directly write servo commands. Start from a measured loop rate, not an assumed frequency; legacy rate was 20 Hz. Measure read/write duration, timestamp each sample, set a conservative freshness budget based on observed bus reliability, and stop if the required feedback cannot arrive on time. Use monotonic time for control, UTC for logging. Every motion cycle should check stop/freshness first, collect valid telemetry, evaluate safety, calculate a bounded next command and confirm response. Keep control and safety scheduling independent of UI refresh and logging.

State machine: `DISCONNECTED -> READ_ONLY -> REFERENCE_REQUIRED -> READY_UNARMED -> ARMED_IDLE -> MOVING -> VERIFY/HOLD -> ARMED_IDLE`. Separate `FAULT_LATCHED` and `ESTOP_LATCHED` states can be reached from anywhere; they cannot automatically transition back to moving. `READ_ONLY` performs no motion and does not alter EEPROM or torque enable. `READY_UNARMED` requires valid hardware identity, mode, limits, and explicit operator verification of reference. Arming is a fresh explicit operation. Preserve a safe hold command based on valid measured positions before enabling torque, only if the approved hardware procedure makes that appropriate. Never restore a previous desired position on reboot. Separate controlled stop, torque disable, and hard power isolation in the documentation; software cannot guarantee stopping if the bus or host fails. Bench testing requires an accessible independent power cutoff and appropriate supervision. No wearing the device, no human hand in the workspace, no testing on a person, no loading a real object during initial qualification.

### 5.3 Motor transport: keep validated facts, verify unclear semantics

Historical protocol: `FF FF ID LEN INST PARAMS CHECKSUM`; `LEN = number_of_params + 2`; checksum is complemented byte sum of body. Replies contain an error/status byte. Group position sync-write is 0x83; sync-read 0x82 where supported. Adapter echo, malformed responses, timeout, words and signed fields must be dealt with robustly; use the existing packet fixtures as a starting point. Keep actual and intended targets separately. Avoid continuous redundant reads that starve watchdog timing. Recovering comms does not clear a fault.

| Register | Historical address | Interpretation and caution |
|---|---:|---|
| mode | 33 | verify position mode from actual device; unknown/mismatch prevents arming; do not blindly configure other modes |
| torque enable | 40 | write only after explicit arming/safe shutdown; verify state where feasible |
| acceleration | 41 | rate and units verify for firmware |
| goal position | 42–43 | signed multi-turn position, validate range |
| goal torque | 44–45 | HLS family field; position mode behavior/units must be verified; STS has different meaning |
| goal speed | 46–47 | verify units/range; do not assume zero is slow |
| present position | 56–57 | signed motor encoder, not finger pose |
| present speed | 58–59 | verify sign and scaling |
| present load | 60–61 | old decoder retained 10-bit magnitude; retain direction bit/raw, verify sign and units |
| present voltage / temperature | 62 / 63 | old driver interpreted voltage as tenth volts; confirm |
| moving / present current | 66 / 69–70 | candidate HLS registers from external implementation [R7]; not confirmed on this hand; read-only discovery, do not use unsupported fields in control |

Use verified manufacturer manuals for the exact connected model/firmware and existing hardware readback. External HLS code and the historical repo are evidence, not an official safety guarantee. If current is supported, record it as raw effort until independently verified. Do not switch to continuous torque/current mode as a shortcut: historical mode-2 comments warn that position goals can be ignored. Keep position mode for the first hardware version.

### 5.4 Recommended paired coordination logic

Represent motion in canonical signed take-up coordinates, with larger value always meaning more tendon taken up. For each calibrated pair build two direction-specific safe path maps: `(flex_take_up, extend_take_up) = F_close(q)` and `F_open(q)`. Initially these are sparse empirical knots, not formulas that assume a fixed ratio. Paths must be monotonic where observed, bounded, continuously interpolated, and restricted to calibrated range. If the measured response is not monotonic, split the range or mark it unusable rather than extrapolating. A single reference point is not enough to use a full-range map. Never treat the historical old flexor tight span as a validated payout envelope for the extensor.

The leader is the tendon producing the desired movement, and the follower is the opposing tendon. For closing: the flexor is leader and extensor is follower. For opening: reverse roles. On reversal use a deliberate neutral/takeover state to reduce opposing effort and avoid simultaneous winding spikes. The follower should receive enough release to avoid braking movement; any small take-up intended to recover slack is allowed only when a verified, low-force follower envelope and telemetry validity permit it. If effort remains ambiguous or high, pause and ask for inspection; never infer that the other motor simply needs to pull harder.

The planned follower position is the empirically calibrated feedforward path plus a small, bounded correction derived from the validated effort proxy. If measured opposing effort rises above the empirically established acceptable band, the supervisor stops leader advancement, and a controlled release may be allowed only where its direction and travel are known safe. If the follower effort seems low, do not assume actual slack without corroboration; permit a bounded correction only when separately validated. No hardcoded numeric effort band should be copied from another hand. The follower correction has hysteresis/deadband, filtered valid samples, limited per-cycle change and cumulative travel, anti-windup when saturated, and resets/revalidates on reversal, reference loss, or fault. Escalate rather than repeatedly correct indefinitely. Avoid simultaneous aggressive take-up of both tendons. Treat disagreement, missing sample, string jump, stuck motor, or poor reaction to release as a fault, not a reason to increase torque.

For the next model: derive and test the mathematical sign convention, follower response direction, constraints, and fault state transitions in simulation. Avoid presenting an abstract equation as if it were validated on this hand. A generic safe controller can exist before the actual numerical profile is known; refuse uncalibrated motion instead of guessing. Do not design the calibration routine to intentionally stall a tendon. Calibration movement must always use the same safety gate and a bounded, operator-supervised envelope.

Logical flow (pseudocode, not executable hardware code):

```text
if stop_requested or telemetry_invalid or reference_invalid: latch_stop
if not explicitly_armed or pair_profile_invalid: no_motion
observe actual motors and any optional actual finger pose
if pose target beyond validated range: reject target
select direction and appropriate empirical pair path
if direction changed: enter guarded takeover/release phase
evaluate follower effort, leader tracking, and both travel envelopes
if anything suspicious: suspend motion and invoke supervised stop policy
otherwise propose small coordinated changes along the safe path
apply independently verified travel/rate/effort/timeout constraints
send only supervisor-approved commands and verify next fresh telemetry
track pose estimate and confidence separately from motor arrival
```

### 5.5 Calibrated feedforward is step one; feedback is step two

For each direction, acquire physical pose observations at several safe, intermediate actuation states. Record approach direction and state history; fit separate close and open maps as needed. Linear interpolation or monotone piecewise interpolation should be the starting point. Use ridge regression only when more cross-axis features are required and data justify it. Regularize corrections and avoid smoothing through unobserved or unsafe regions. Keep held-out trials for validation; a map that fits its own calibration trials is not evidence of generalization.

Where actual physical feedback is available, use a slower outer loop driving the desired path parameter rather than independently commanding both motors from an image error. A small bounded correction can reduce pose error, with a deadband based on measurement noise and a stop condition for stale/occluded measurements. For stable, small deviations a proportional correction is sufficient to start; add integral action only with a clear reason, anti-windup and stability tests. An outer pose loop must never override tension/effort/position safety. A feature could be normalized fingertip-to-palm distance, projected bend angle, or a signed projected fingertip trajectory. A camera does not magically deliver 3D joint angles. Report projected measurements in pixels or normalized coordinate units until a planar scale and camera geometry are verified.

When no camera is available, support supervised manual landmark labeling from still images or consistent visual reference positions, and use an empirical map without online physical pose feedback. Label this mode `estimated` and report its validation uncertainty, not `accurate` simply because motors reached a command. If neither physical measurement nor label is available, the system can report actuator tracking, not physical accuracy. Use a confidence policy: an obscured fingertip is unavailable, not a zero coordinate. Do not use human hand-tracking landmarks unvalidated on deforming robotic fingers. The first camera setup should be fixed with consistent lighting and a static background; optionally add a second view later if single-view occlusion or depth ambiguity limits results. No stickers are required for v1; markers are optional, and any occlusion must be handled explicitly.

### 5.6 Multi-finger poses

After all single-finger pairs pass, coordinate multiple calibrated finger targets at bounded rates with an overall resource budget, avoiding synchronized sudden load on the power supply. Start with simple isolated motions and a few partial open/close poses; move toward the user's desired finer gestures only after actual measurements. Thumb adduction (10) and index adduction (3) affect neighboring axes; model them as coupled features, learn local cross-effects and keep safe profiles separate from flexion. The forearm servo is optional and disabled by default. No gantry connection or motion. Do not force fully closed fists, tight pinches or maximum travel on day one.

## 6. Calibration design and data acquisition

Make the calibration tool interactive and explicit. Its purpose is to collect evidence while remaining within a pre-approved conservative bench envelope, not to discover mechanical endpoints by driving until resistance. No continuous motion on a stuck key, no unattended sweep, no automatic escalation. An adult supervisor should verify power isolation, secure fixture, intact strings/anchors, workspace and device documentation before powered testing.

### Calibration phases

1. **Unpowered inspection.** Record physical tendon mapping, condition, winding direction if accessible, spool/routing differences, and whether any string has been replaced. Establish a consistent visual reference posture with torque off under the operator's control. Take photos of the reference and spool if available. Do not assume an endpoint is safe.
2. **Read-only hardware discovery.** Enumerate COM/serial ports, IDs, models, firmware, current encoder counts and supported telemetry. Report expected and observed, including missing/extra IDs, unsupported data and mode disagreement. Do not move, update EEPROM, enable torque, or select an unknown port automatically. Measure telemetry timing and packet loss. Confirm independent cutoff and correct fixture before allowing next phase.
3. **Establish reference.** Require operator confirmation of observable posture and actual tendon reference; log per-servo values and status. Keep uncalibrated channels disabled. Store reference epoch, config hash and hardware fingerprint, distinct from raw historical YAML. If there is uncertainty after a power cycle, require reference verification again rather than rebase silently.
4. **Single actuator response.** With a supervisor-approved, low-force, limited movement envelope, validate direction, how the other tendon behaves, movement versus raw load, and whether the tendon may drag or slip. Use small operator-approved intermediate positions; stop on anomalies rather than seeking the physical maximum. Record separate direction traces and stationary noise. Do not assume the least effort is zero tension. If a tendon cannot move without notable resistance, stop and inspect rather than enabling the pair.
5. **Paired path capture.** For one selected ordinary finger, record complementary motor states that allow easy partial motion. Obtain several valid intermediate pairs for each direction, preferably at standardized observable curl features. Confirm that the follower is not resisting. Save only reviewed, explicitly accepted safe knots. Use a fallback if no stable path can be found. The system must not auto-discover active high-force pairs. A known low-force fallback still needs approval and valid reference.
6. **Baseline and repeatability.** At a few approved partial target states, compare repeated approaches from closing and opening. Record actual pose features, motor targets and measured motor positions, effort traces, settling time and faults. Save held-out data to assess rather than train the map. Stop first-session qualification at safe partial travel; do not stretch to a maximum merely for completeness.
7. **Expand slowly.** Only after acceptance of the first pair, repeat for other fingers. Recheck adjacent finger motion and thumb/index coupling. Any string or routing change invalidates the corresponding profile and all coupled measurements.

### Calibration schema (example fields; deliberately no invented safe values)

- `schema_version`, `calibration_id`, `status: draft|verified|invalidated`, `created_at`, `hardware_fingerprint`, `operator_review`, `reference_epoch`, `source_revision`.
- Per-servo ID, label, sign, observed reference tick, safe min/max take-up in the current coordinate system, approved time/rate/effort envelope, verified telemetry capabilities, effort observations and noise, observations supporting each value.
- Per-pair closing/opening path knots with both take-up coordinates, pose feature values and units, feedback validity and approach history, verified safe range, fit method, hold-out error, reference ID.
- Optional camera view ID, fixed image geometry, projection coordinates, physical scale if verified, tracker version, uncertainty, calibration conditions. Store raw images locally only with user approval; no faces or personal data necessary.
- File-write validation, atomic replace, separate backup, version migration. Never silently overwrite legacy `config/hand.yaml`. Reject NaN/inf, duplicate IDs, missing pair associations, invalid limits, unsupported fields, inverted bounds, out-of-range signs, stale reference, and mismatched fingerprints. Draft/partial profiles cannot arm nonverified channels.

## 7. Safety, logging, and conservative failure behavior

This is an experimental robotics bench, not a validated assistive or medical device. Independent isolation is mandatory. The software must fail closed and expose why it stopped. Software E-stop is best effort if communications fail; its existence does not replace a physical cutoff. Refer to the actual hardware manual and qualified supervisor for electrical and mechanical limits. Do not hardcode the old stall/torque settings as certified values.

Every motion entry path has a single supervisor. Require explicit arm confirmation, time-limited commands and a stop/control-loop watchdog; inactivity, crash, keyboard interrupt, worker exception and terminal loss should enter an appropriate safe stop/disable state, with clear local reporting. Use a latched stop request from separate thread/process if feasible; never rely exclusively on a keypress in the focused UI. Attempt torque disable on faults where appropriate and verify acknowledgements/readback; if communication is lost, visibly report that software cannot confirm stopping and require independent isolation. No immediate automatic restart when bus returns. Do not automatically release into an unknown cable path. The stop policy must account for stored mechanical energy and the fixture; select with supervisor before testing.

Monitor position bounds, velocity and following error, unexpectedly rising or persistent effort, contradictory paired motion, telemetry freshness, device-reported error, temperature, voltage, command timeout, and invalid/out-of-range target; aggregate power-supply stress and simultaneous winding where supported. Never assume a missing voltage/temp/load is normal. If motor movement is observed but a tracked finger does not respond as expected, stop/inspect possible slack, slip, broken tendon, tracking loss or contact. A load spike may be ambiguous; no software diagnosis should imply it has identified a physical cause without verification. A loss of load is not proof that a tendon broke. No auto mode writes that could turn position control into continuous rotation.

For each session, use timestamped machine-readable JSONL or CSV and a concise human-readable summary. Record run type clearly (`simulation`, `replay`, `physical`), version/commit, profile ID, intended pose, actual pose feature/source/confidence, approach direction, leader/follower IDs and modes, proposed vs sent position commands, current measured counts and raw/decoded effort fields, voltage/temp, relevant sensor timestamps, loop duration, limit events, and reference/fault/estop state. Logging failures must not permit uncontrolled motion or block indefinitely. Store mock results separately from physical logs. Include a simple offline log viewer or plot command for motor tracks, effort, estimated/measured pose, and safety events, with units and no invented metrics.

## 8. Offline simulator and test assignment

Build a deterministic plant that makes the old assumptions false on purpose. A simulator is not a digital twin and cannot establish physical safety or tuning. Its value is to exercise behavior under uncertainty and failures before touching hardware. Model a positive take-up coordinate, independent spool conversion, asymmetric path geometry, unilateral tendon slack and compliance, friction and different loading/unloading curves, slow foam recovery/creep, and actuator lag, sensor noise/bias and saturation. Use an approximate scalar `q` per finger and coupling parameters for thumb/index; optionally increase complexity only if it reveals a test failure. A simple stable quasi-static solver or damped bounded dynamic model is adequate. Define configurable synthetic plants with fixed seeds and stress variation; keep all synthetic parameter ranges labeled as such. Vary estimates versus true parameters to avoid an unrealistic controller that knows its simulated plant perfectly.

Use the same controller, validity logic, supervisor, and public CLI for mock and hardware; only transport/plant changes. Mock must be obvious in UI and outputs. Default simulation-safe behavior; real backend requires explicit hardware selection plus separate arm step. Inject failures at arbitrary control ticks and ensure a fault prevents further unsafe motion even if telemetry later appears healthy. Run unit and integration tests, and at least these scenarios:

| Test | Required evidence |
|---|---|
| Packet codec and framing | Both signs, multi-turn, bounds, bad checksum, malformed length, wrong ID, stale packet, adapter echo, timeout; no range overflow |
| 13-channel mapping | Each ID and sign is routed correctly; all five pair associations; IDs 3 and 10 independent; ID 12 cannot be accidentally used as finger |
| Connection lifecycle | Read-only discovery produces zero actuator writes/EEPROM writes; no armed state without validation and explicit request; stale target never restored |
| Invalid calibration | Missing fields, duplicate IDs, sign/bounds mismatch, draft profile or hardware mismatch prevents arm; calibration atomicity/backup |
| Motion sign and bounds | Canonical take-up conversion round trips both signs, reversal doesn't simultaneously increase opposing stress, rate and safe envelopes enforced for either direction |
| Asymmetric pair | Historical equal-ratio method can be evaluated in simulation only; compare new calibrated path under unequal spools and changing routing; explain metric and limitations |
| Slack, high friction, recovery, hysteresis | Repeat approach from both directions and report pose error, effort and deadband behavior; no extrapolation |
| Frozen/stale/partial telemetry | No missing value substituted as 0, no advancement based on invalid sample, latched stop and clear diagnostic |
| Jam / unexpected resistance / slip | Pause/stop without increasing force, no unbounded retraction or bounce, no automatic retry loops |
| Restart and wrap | Simulate loss of whole turns, signed values, unpowered movement and ambiguous reference; require revalidation |
| Stop and scheduler | E-stop across every motion path, Ctrl+C, watchdog/overrun, disconnection, retry/timeout, no automatic resume; best-effort torque disable recorded |
| Camera faults | Dropped/stale frame, occlusion, swapped finger identity, large discontinuity; no blind pose correction, safe state defined |
| Multi-finger / lateral isolation | Nonselected/unverified channels not commanded; no gantry or roll actuation by default; resource and state limits |
| End-to-end | From start with no hardware, mock discovery, dry-run calibration with synthetic data, partial target, fault injection, reset/recalibration; produce readable logs and tests |

Properties/invariants: command targets finite; all commands approved by supervisor; designed envelopes never exceeded; no moving if invalid sample or wrong reference; no unintended writes to disabled servos; no background process enabled without explicit consent. No exception route should accidentally re-arm. Include tests with fake monotonic clocks. Report test commands, counts, failures, environment details, and exact limitations. Do not fabricate benchmarks or claim physical verification from mock tests.

## 9. Operator experience and tomorrow's supervised bench plan

Deliver a one-page quick start with actual commands that match your implementation (names below are suggested, not existing commands). Provide installation instructions for Windows and optionally Linux/macOS. Include read-only `doctor` and port selection, a one-command mock demo, diagnostics/telemetry, an explicit calibration wizard, individual finger partial-pose command, status and stop interfaces, and an offline plot/report. Avoid a complex web UI, gaming controls or hidden mode switches. A simple terminal menu with labels `thumb`, `index`, `middle`, `ring`, `pinky`, `open`, `curl`, `stop` and visible status is adequate. No one should have to type raw motor ticks to operate ordinary poses. Provide safe manual diagnostic capability only behind an explicit guard and verified envelope. Unsupported poses must say why rather than achieving whatever motor movement was possible.

### First supervised session: go/no-go sequence

This is an engineering qualification plan, not permission to run unattended. Have an experienced adult supervise the bench, confirm fixture and rated limits, and keep the independent cutoff accessible. Keep hands and people clear of the moving equipment; no object grasping or use on people. Do not execute multi-finger demonstrations until single-pair gates pass.

| Stage | What to verify | Go/no-go |
|---|---|---|
| A. Offline | Install package; all mock tests pass; stop behavior demonstrated with simulated faults | No real hardware if any safety test fails |
| B. Physical inspection, unpowered | Confirm condition, wiring, repaired tendon locations, unloaded setup, safety enclosure/clear workspace, independent cutoff | No-go on damage, unclear routing, or unsafe setup |
| C. Read-only connection | ID table, firmware/model, mode, timestamps, health, current/reference ambiguity, communication stability | No-go on missing/misidentified channel or unknown mode |
| D. First pair | Choose a mechanically sound ordinary finger with reviewed calibration envelope; verify direction under operator supervision and low-force bounded procedure | Stop at first abnormal tension, tracking or reference behavior |
| E. Paired motion | Capture a limited set of approved partial poses both directions; follower no longer brakes leader; log actual physical pose (optional camera or manual labels) | Proceed only when repeated motion stays inside verified envelope |
| F. Repeatability | Repeat approved partial targets, approach from both directions and compare measured/estimated outcomes distinctly | No claim of physical accuracy without measured pose |
| G. Expand | Other ordinary fingers one at a time; later add thumb/index adduction and wrist only after separately qualified | Stop when an unresolved coupling/fault occurs; no pressure to finish all fingers on day one |

For tomorrow's initial code handover, make the safe mock demo executable without any real hardware profile. Real hardware commands should stop with a useful explanation until the operator has reviewed the physically necessary information. Use clear STOP conditions, not just warnings that allow bypass. The goal of session one is evidence and reproducible basic motion, not a dramatic full-speed demo.

### What to measure

- Encoder tracking error per servo (ticks). Report separately from actual physical pose error.
- Actual physical feature error when independently measured: absolute target minus observed, median and upper percentile; units explicitly stated. If measurement is only projected pixels or normalized curl, say so. Do not convert to millimeters without verified scale.
- Repeatability: standard deviation or robust dispersion of achieved feature at each target over repeated trials, separately for closing and opening. Hysteresis: difference between approach branches at the same requested/nominal target. Record time/order because recovery and creep may matter.
- Settling time using a documented tolerance based on measurement noise, peak and duration of effort proxy, peak following error, safety stop count, tracking loss count, and calibration failures. Preserve unsuccessful trials rather than discarding them.
- Start with several partial targets and repeated trials sufficient to see variance; choose numerical pose tolerance with the operator after establishing measurement noise and task needs. Do **not** publish an arbitrary millimeter/angle requirement or claim that success is measured before observation exists. User-defined accuracy target is still missing. Compare baseline flexor-only vs new pair control in separate supervised runs, or compare recorded data offline. Never rerun the historical unsafe fighting controller on the real hand merely to make a comparison.

## 10. Specific assignment for the next coding model

Follow this order. You have permission to do all safe offline work without pausing for trivial questions. Use the repo and sources. If the next model has agent capabilities and the owner explicitly allows delegation, consider independent review of control math and software-safety invariants; otherwise review them yourself. Avoid running out of time on architecture documents before creating a working package.

1. Read the pinned historical repository, identify proven hardware behavior, and check for newer files/branches. Create an audit: fact, source, confidence, contradiction, action. Verify HLS protocol claims for exact firmware wherever public documentation permits. Record unknowns instead of guessing.
2. Research the original foam-hand papers [R1–R3] and paired-tendon literature [R4–R6]. Explain why your architecture handles payout asymmetry, slack and actual pose uncertainty. Consider alternatives; keep the simplest sufficient design. If a source cannot be accessed, say that and avoid attributing unverified findings.
3. Write a short architecture/design contract and invariant list. Create new isolated source and tests. Keep the old implementation and configuration auditable and intact. Implement read-only hardware discovery and capability validation, safety lifecycle, simulator, paired mapping and follower logic, direction-sensitive calibration, data logs and CLI. Create actual runnable code, not only pseudocode or empty classes.
4. Implement mock fault injections and unit/integration tests early. Run them, fix issues and rerun. Review array-index, sign, unit, timestamp, half-updated commands, stale data, reference continuity, concurrency, and failure-handling logic. Verify no import or CLI invocation unexpectedly opens/arms hardware. Only mock/replay in automated tests.
5. Implement optional physical observation interface and manual calibration labels. If time permits, provide an optional fixed-view camera prototype and confidence handling; avoid blocking first hardware use on full vision. Do not equate a generic hand landmark detector with validated robot tracking. Preserve a realistic route to more accurate measurement.
6. Run simulated comparisons and randomized stress tests, inspect logs and adverse cases. Report metrics honestly, including synthetic plant parameters and limitations. Test cases where the expected correct behavior is refusal or fault, not successful motion. If hardware semantics remain unknown, refuse the relevant real action rather than making an unsafe assumption.
7. Prepare the operator bundle (cross-platform install, actual mock command, read-only hardware diagnosis, explicit supervised bench workflow, calibration and logs, stop recovery guide). Provide a single package/branch and identify the exact commit/file changes. Document fallback and rollback so the previous working system is not destroyed. Do not make claims about physical execution until the owner supplies data.
8. Hand over with a short state-of-the-union: implemented vs unimplemented, tests actually run, known limits, exact initial commands, where results go, safe stop procedure, and only the minimum physical checks the owner must perform. Make any unresolved issue visible. At the first bench session, focus on one pair, and use results to iterate in the next conversation.

### Questions the model should defer to physical evidence

- Are the current IDs, spool winding directions, repaired anchors and extensor routing still exactly as the October YAML indicates? Which ordinary finger is mechanically sound for initial qualification?
- Are the extender motors physically free when torque is off, or is there substantial gearbox drag? Does the string spool stay orderly during payout?
- What firmware and actual supported effort registers does each attached servo return? How do the load/current signals change across direction and speed within the approved envelope? What are the rated supervised limits?
- What physical pose reference is repeatable after restart? What external observation is available tomorrow (fixed phone/webcam, observer labels, measured landmarks)? What tolerance and workspace are meaningful for the owner's eventual tasks?
- Are any new files from November/December located locally or in another Git branch? If so inspect them before discarding previous ideas.

The answers to these do not block building and testing the offline architecture. They do gate real movement. The next model should not ask for all of them up front if it can safely make offline progress; it should present the short list at the point of actual bench testing.

## 11. References and evidence register

The following are research starting points verified via available web results or repository reads on 21 December 2026. The engineering recommendations above are a proposed implementation, not claims that these papers tested this exact prototype. Use direct links for further reading and cite them in your design notes. Avoid copying copyrighted prose.

- **[R1] Schlagenhauf, C., Bauer, D., Chang, K.-H., King, J. P., Moro, D., Coros, S., and Pollard, N. (2018).** *Control of Tendon-Driven Soft Foam Robot Hands.* IEEE Humanoids. CMU publication: https://publications.ri.cmu.edu/control-of-tendon-driven-soft-foam-robot-hands ; PDF: https://graphics.cs.cmu.edu/nsp/papers/SchlagenhaufBauerHumanoids2018.pdf . Supports empirical pose mappings, robot-specific model validation, and optional richer simulation; does not prescribe a ready-to-use controller for the owner's particular servos.
- **[R2] Bauer, D. et al. (2020).** *Design and Control of Foam Hands for Dexterous Manipulation.* International Journal of Humanoid Robotics, 17(1). https://publications.ri.cmu.edu/design-and-control-of-foam-hands-for-dexterous-manipulation ; CMU lab's supporting pages: https://labs.ri.cmu.edu/foamroboticslab/projects/design-and-fabrication/ and https://labs.ri.cmu.edu/foamroboticslab/projects/planning-and-control/ . Provides the design background for foam and tendon actuation.
- **[R3] King, J. P. (2026).** *Accessible Dexterous Manipulation with Soft Hands: Designs, Methods, Models, and the DexKit Platform.* PhD thesis, CMU-RI-TR-26-15. https://publications.ri.cmu.edu/accessible-dexterous-manipulation-with-soft-hands-designs-methods-models-and-the-dexkit-platform ; full dissertation: https://publications.ri.cmu.edu/storage/publications/2026/03/jking2_phd_ri_2026_20260325105458.pdf . See Chapter 2 experiments (repeatability and model validation), the control discussion and DexKit platform chapters. The independent physical observations and limitations described there motivate validating against the hand itself. Do not import reported repeatability figures as promises for this prototype.
- **[R4] *The Puller-Follower Control of Compliant and Noncompliant Antagonistic Tendon Drives in Robotic Systems* (2011).** https://doi.org/10.5772/10690 . Indexed abstract/result supports managing tension when tendons can become slack. Full text was not accessible during this audit; inspect it independently before asserting precise controller details.
- **[R5] Abdallah, M. E., Platt, R., Hargrave, B., and Permenter, F. (2012).** *Position Control of Tendon-Driven Fingers with Position Controlled Actuators.* IEEE ICRA. Accessible preprint: https://people.csail.mit.edu/rplatt/papers/abdallah_icra2012.pdf . Relevant to constrained actuator positions and internal tension in coupled tendon drives; the proposed empirical follower is an adaptation, not a reproduction of their algorithm.
- **[R6] Abdallah, M. E., Platt, R., and Wampler, C. W. (2013).** *Decoupled torque control of tendon-driven fingers with tension management.* International Journal of Robotics Research 32(2). https://doi.org/10.1177/0278364912468302 . Abstract supports bounded tension distribution and coupled dynamics; requires more measured state than this hand currently provides.
- **[R7] External HLS register implementation (corroboration only):** ORCA hand `hls.py`, https://github.com/orcahand/orca_core/blob/main/orca_core/hardware/feetech/hls.py . Candidate current and moving registers, HLS goal torque field. Check the primary Feetech documentation for actual device/firmware; external code may not match this hardware.
- **[Repo] Owner's source of truth for historical wiring and problems:** https://github.com/aysharma2009/dexkit/blob/b296c13834da0d7de28ae628cf93c00bc7f4c71c/config/hand.yaml ; https://github.com/aysharma2009/dexkit/blob/b296c13834da0d7de28ae628cf93c00bc7f4c71c/CONTEXT.md ; https://github.com/aysharma2009/dexkit/blob/b296c13834da0d7de28ae628cf93c00bc7f4c71c/src/dexkit/hw/feetech_hand.py ; https://github.com/aysharma2009/dexkit/blob/b296c13834da0d7de28ae628cf93c00bc7f4c71c/src/dexkit/hw/feetech_protocol.py . Read relevant tests, configuration, and calibration code as well.

## 12. Non-negotiable final handoff from the implementer

Deliver runnable software with a mock backend, a guarded hardware backend, a versioned profile format, a single-finger paired controller, calibration/observation tools, tests, logs, and concrete supervised instructions. Report exact software test results, not only intended tests. Physical validation remains pending. If the safest first version cannot safely enable antagonists due to unknown telemetry or unverified travel, keep the controller implemented and simulated, block physical paired motion with explicit reasons, and identify the needed observations. Do not substitute a claim of accuracy for actual evidence. Keep all other project areas outside the rewrite.

**Bottom line:** The intended change is not a better motor percentage formula. It is a calibrated, coordinated control system that distinguishes actuation, tension/effort and physical pose, manages the antagonist as the other side of one physical mechanism, and uses measured pose feedback where possible. Build it so the user can safely collect the missing facts tomorrow and use those facts to improve it rather than repeatedly breaking strings or guessing at motor positions.