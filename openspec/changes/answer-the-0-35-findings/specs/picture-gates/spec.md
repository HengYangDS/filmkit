## MODIFIED Requirements

### Requirement: The mass audit refuses a frame without its ground

The mass audit SHALL refuse, naming the frame, a frame that paints a scene before it lays its ground, a `fillRect` over the whole canvas at full opacity, so that no frame is weighed on the frame before it. Each stage it refuses to weigh it SHALL report as `{"refused": reason}` with exit 1, and the picture gate's refusal SHALL name that reason beside the report.

#### Scenario: A frame without its ground

- **WHEN** a frame lays its ground with a path fill, or with a `fillRect` that does not cover the canvas, or not at all, before it paints a scene
- **THEN** the mass audit refuses it, naming the frame in its report, weighs nothing on the frame before it, and the picture gate's refusal names the frame
