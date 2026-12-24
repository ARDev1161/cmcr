# Robot and dialogue contracts

**Proposed interface.** Simulation and hardware supply the same timestamped observations. The host owns the clock. The controller has no ROS dependency and never waits for language inference.

## A tick at the boundary

| Port | Input | Output |
| --- | --- | --- |
| A | Image samples and capture times | Optional gaze target if a camera joint exists |
| B | Microphone blocks, range and contact measurements | Optional sound request |
| C | IMU, encoder deltas, measured joints, battery | Independent drive channels or joint targets |
| D | Goal, reply, cancellation, availability | Event, question, completion or failure |

Each sample carries a monotonic capture time, sequence number, validity mask, units and codec version. Deliver only samples available by the current tick. A missing observation is distinct from a measured zero. Bound sample age per sensor. Record dropped packets and actual actuator write times.

```text
tick(t):
    inputs = body.read_available(t)
    messages = dialogue.take_valid(t, episode, active_goal)
    state = medium.advance(state, inputs, messages, dt)
    body.write(guard(motor_readout(state)), deadline)
    dialogue.try_offer(event_readout(state), t)
```

The motor adapter maps normalized outputs to documented units. On a wheeled platform use two signed drive commands. On the proposed gecko use eight leg targets and one trunk target in radians. A servo target does not measure the joint angle. Mark unavailable feedback as missing. Hardware enforces independent travel and rate limits, a watchdog and a physical stop. Validate loss of communication on a bench before free motion.

## D is a conversation

![Example where an old reply arrives after a new goal](images/dialogue.svg)

The VLM can post a goal without a preceding request. CMCR can raise a question on its own. Start with a deterministic mock worker, one outstanding request per goal and a bounded queue. Log rejected events. Reserve cancellation outside the ordinary queue.

```json
{
  "episode": 3,
  "goal": 7,
  "id": 41,
  "kind": "question",
  "sent_tick": 1200,
  "expires_tick": 1800,
  "codec": "events-v1",
  "payload": {"event": "passage_blocked"}
}
```

A reply references request 41. Accept it once, only for the active episode and goal, before expiry. If goal 8 supersedes goal 7, cancel pending work and clear the old modulation. Keep the recurrent state. If the worker disappears, expire guidance and use the tested local fallback. A disconnected VLM must never disable a physical stop.

## Learning the channel

1. Train motor skills with no model service. Use explicit goal IDs to test control and cancellation.
2. Let CMCR learn when to ask. Charge a small query cost and compare against periodic queries at the same call budget. Record unresolved events to detect a policy that stays silent.
3. Freeze both endpoints and train two projections between patch activity and model embeddings. Compare with explicit events. A model that only exposes text needs a text adapter.
4. Version the projections with the model checkpoint. A model swap requires a compatibility test. Keep the semantic event log for replay and check that a fresh model can resume a task.

A direct camera feed to the VLM is an optional condition. Disable it in tests of information transferred through D alone. Never give the model hidden simulator state.
