## MODIFIED Requirements

### Requirement: The mass audit refuses a frame without its ground

The mass audit SHALL refuse, naming the frame, a frame that paints a scene before it lays its ground, a `fillRect` over the whole canvas at full opacity, so that no frame is weighed on the frame before it. It SHALL report a stage it refuses as `{"refused": reason}` with exit 1, so that `check-picture` refuses, not fails, naming that reason beside the report.

#### Scenario: A frame without its ground

- **WHEN** a frame lays its ground with a path fill, or with a `fillRect` that does not cover the canvas, or not at all, before it paints a scene
- **THEN** the mass audit refuses it, naming the frame in its report, weighs nothing on the frame before it, and `check-picture` refuses, naming the frame, and its run record's outcome is `refuse`
