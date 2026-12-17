## MODIFIED Requirements

### Requirement: A rebuilt film that does not decode is a failed layer

The comparison SHALL report a rebuilt film it cannot decode or read as a failed layer, with the
tool's last line, and SHALL still write its report; it SHALL NOT end as an uncaught error. It
SHALL report the layer whose read failed: the picture, the audio or the container.

#### Scenario: A rebuilt film that does not decode

- **WHEN** a rebuilt film is truncated so that the decoder exits with an error while the layers are compared
- **THEN** the comparison reports the failed layer, names the decoder's error, writes the release's report and exits non-zero

#### Scenario: A rebuilt film whose decode runs past its deadline

- **WHEN** a decoder of the rebuilt film runs past its deadline while the layers are compared
- **THEN** the comparison reports the failed layer, names the deadline, writes the release's report and exits non-zero

#### Scenario: A rebuilt film that cannot be probed

- **WHEN** FFprobe fails on the rebuilt film while its container is read after its frames were decoded
- **THEN** the comparison reports the container as the failed layer, names FFprobe's last line, writes the release's report and exits non-zero

## ADDED Requirements

### Requirement: A failed media read is the engine's refusal

A media read whose tool exits with an error, runs past its deadline, or prints output the read
cannot parse SHALL be refused as a media refusal naming the tool's last line or the deadline.
`filmkit verify` SHALL end such a refusal in one line that begins with the edition's code and
prints no traceback.

#### Scenario: A verification whose media read fails

- **WHEN** FFprobe or FFmpeg exits with an error, runs past its deadline, or prints output that is not JSON while `filmkit verify` qualifies an edition
- **THEN** the command refuses in one line that begins with the edition's code and names the tool's last line, and prints no traceback

### Requirement: A picture whose frames were not measured fails its layer

A picture comparison SHALL NOT report a measured picture from a PSNR pass that printed no
frame's value: such a pass SHALL be refused as a failed media read, and the release comparison
SHALL list the picture layer as failing. A comparison of two renders that reads the same pass
SHALL record the PSNR as not measured with the reason, and draw neither a pass nor a refusal
from it.

#### Scenario: A PSNR pass that prints no value

- **WHEN** the PSNR pass over a rebuilt film exits 0 and prints no `psnr_avg` value
- **THEN** the pass is refused, the film's picture layer is listed as failing, and the report records no measured PSNR

#### Scenario: Two renders whose PSNR pass prints no value

- **WHEN** the PSNR pass over two renders prints no `psnr_avg` value
- **THEN** the comparison records the PSNR as not measured and names the reason, and its verdict is refused only by its own findings
