# ISA Flight Core

ISA Flight Core is an Arma Reforger framework for fixed-wing aircraft mods. It provides a scripted six-degree-of-freedom flight model with aircraft-specific configuration, plus clickable cockpits, MFDs, HUDs, weapons and sensors.

## Requirements and aircraft

Add Arma Reforger and ISA Vehicle Core (`6D7A1B4D9EC018E2`) to the Workbench add-on search path. Install the aircraft add-ons you want to use alongside both cores. The F-16C Block 52 is supplied by **ISA F-16C**. [Default aircraft controls](docs/Keyboard_en.md)

All aircraft share **Settings → Controls → ISA Flight Core**. Aircraft-specific entries list the applicable models. Hold Right Shift to switch on or deploy and Right Ctrl with the same key to switch off or retract. Use **F4** to start, **N** for the parking brake, **X** for the airbrake while moving, **Z** for the menu, **6** for ECM and **F1** for chaff and flares.

The MFD and RWR overlays start enabled. ENG, SYS and parking brake status are available with aircraft power off. Press **Right Ctrl + U** to hide the overlays and **Right Shift + U** to show them again.

**Esc** closes the frontmost pilot menu, deck LSO menu, keyboard panel, cockpit cursor mode or rearm screen. With none of these open, **Esc** opens the standard pause menu.

## Contributing

Keep aircraft definitions and assets in standalone aircraft add-ons. Flight Core accepts contributions to shared behavior, finished instruments and displays, verification of aircraft-specific systems, and reusable assets. [Contribution guide](CONTRIBUTING.md) ? [Cockpit instruments](docs/Cockpit_Instruments.md) ? [Exterior lights](docs/Exterior_Lights.md) · [Ejection seats](docs/Ejection.md)

## Licensing

Original standalone components owned by the project are available under the [Arma Public License](https://www.bohemia.net/en/licenses/arma-public-license). Third-party components carry their own terms. GPL-2.0 applies when distributing the complete current build, which includes GPL-2.0 display code. [License and scope](LICENSE) ? [GPL-2.0](docs/licenses/GPL-2.0.txt)

[???](README.md)
