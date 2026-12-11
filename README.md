# ClearSight

ClearSight is a prototype that turns guided eye exercises into a game. A motor moves an LED for the user to follow, and a webcam tracks their iris position. The Raspberry Pi records where the target moved, how the eyes followed it, and when the user pressed a button.

I built ClearSight to make repetitive eye exercises more engaging and to explore whether they could help ease eye strain. I’m sharing the design and code openly so anyone interested can build one for themselves or help someone else build one. The CAD, wiring notes, and parts list give students, educators, and makers a starting point they can adapt and improve.

![Final ClearSight CAD render](media/final-prototype-cad.png)

| Folder | Contents |
| --- | --- |
| [cad](cad) | Final ISEF assembly as a STEP export |
| [software](software) | Original Raspberry Pi Python script from the final ISEF materials |
| [hardware](hardware) | [Parts list](hardware/parts-list.md) and [wiring notes](hardware/wiring.md) for the final configuration |
| [prototypes](prototypes) | Arduino sketches from earlier iterations |
| [media](media) | Prototype photos, electronics photo, and final CAD views |

## Final software

The [Raspberry Pi script](software/final_code.py) imports OpenCV, MediaPipe Face Mesh, gpiozero, Blinka, and NeoPixel SPI. It expects a compatible Raspberry Pi environment with SPI, a camera, and a display for the OpenCV preview. See the [hardware notes](hardware/wiring.md) for code-mapped signals. Running the script creates a local `eye_game_log.csv`.

## Prototype history

- [First prototype overview](media/first-prototype-overview.png) and [early controller board](media/early-controller-board.png)
- [Second prototype](media/second-prototype.png)
- [Final drive detail](media/final-drive-detail.png)
