## ADDED Requirements

### Requirement: The readback places a switch's frames by their arrival

The player check SHALL tell the frames before a switch's click from those after it by the order in which it received each frame and made the click, and SHALL time each frame after the click by the moment it received it, on the check's own clock.

#### Scenario: A browser that stamps its frames ahead of the check's clock

- **WHEN** the browser stamps each frame of its screencast some milliseconds after the moment the check receives it, as Chrome Headless Shell 158.0.8127.88 does, and a still page sends one frame before the click
- **THEN** that frame is the film's frame before the switch, the switch is judged on its frames, and a frame that shows the cover is named with the milliseconds from the click until the check received it

#### Scenario: A browser that stamps its frames from another origin

- **WHEN** the browser's stamps count from another moment than the check's clock, so that every frame's stamp lies long before the click
- **THEN** the frames received after the click are judged as frames after it, and the switch is read as on a browser whose stamps agree with the check's clock

#### Scenario: A switch with no frame on one side of its click

- **WHEN** no frame of the screencast reaches the check before it makes a switch's click, or none after it
- **THEN** the readback reads the switch as not watched, fails the page naming the switch, and delivery refuses
