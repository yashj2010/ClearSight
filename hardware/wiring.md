# Final prototype wiring notes

This signal diagram is reconstructed from the final Raspberry Pi script and the ISEF logbook. The source set documents the signal assignments and parts. The power and connector wiring still need verification against the physical build.

```mermaid
flowchart LR
    Pi["Raspberry Pi 5"]
    Camera["Webcam"]
    Driver["ULN2003 driver"]
    Motor["28BYJ-48 stepper"]
    LED["50 NeoPixels"]
    Buttons["Five buttons"]
    Camera -->|"Camera device 0"| Pi
    Pi -->|"GPIO 17, 18, 27, 22"| Driver
    Driver --> Motor
    Pi -->|"SPI"| LED
    Buttons -->|"GPIO 26, 13, 6, 5, 19"| Pi
```

GPIO numbers below use Broadcom numbering.

| Function | Code assignment |
| --- | --- |
| ULN2003 inputs 1–4 | GPIO 17, 18, 27, 22, in order |
| Down and up buttons | GPIO 26 and 13 |
| Left and right buttons | GPIO 6 and 5 |
| Side or reset button | GPIO 19 |
| NeoPixel data | Default `board.SPI()` interface via `NeoPixel_SPI` |
| Webcam | OpenCV capture device 0 |

The buttons are configured as pull-up inputs and the stepper uses an eight-state sequence. The 28BYJ-48 and ULN2003 pairing comes from the final-build section of the ISEF logbook. The earlier dual-stepper Arduino setup is included in the prototype history.

## Parts and assembly

See the [parts list](parts-list.md), [final STEP assembly](../cad/final-assembly.step), and [drive detail](../media/final-drive-detail.png).
