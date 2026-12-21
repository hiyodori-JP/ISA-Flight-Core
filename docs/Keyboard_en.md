# Default aircraft controls in Arma Reforger

Number keys refer to the top row. For adjustment shortcuts, Right Shift increases and Right Ctrl decreases. Hold Left Ctrl before pressing a shortcut key. Left Alt is the standard freelook modifier. Available actions depend on the aircraft and occupied seat. Change bindings under **Settings ? Controls ? ISA Flight Core**. [Binding audit](Keyboard_Audit.md)

Standard controls use **G** for the radio menu, **T** for direct voice, **Caps Lock** for radio transmit and **/** for chat. Aircraft controls pause while the radio menu, chat or inventory is open. ISA Radio System uses **F** for frequency entry in the radio menu. ISA Sound System uses **F2/F3** for hearing protection.

Key names follow the US layout. On JIS keyboards, the corresponding physical keys for `=`, `[`, `]` and `'` are `^`, `@`, `[` and `:`.

## Start, fly and land

| Action | Default |
| --- | --- |
| Start / stop engine | **F4** |
| Main power on / battery / power off | Right Shift + F2 / Right Ctrl + F6 / Right Ctrl + F2 |
| Pitch down / up, roll left / right, rudder left / right | W / S, A / D, Q / E |
| Decrease / increase throttle | Hold **1 / 2** |
| Gear / flaps / airbrake | **3 / 4 / 5** |
| Wheel brake / parking brake | Hold **B** / Left Ctrl + B |
| Canopy / arresting hook | Right Shift + F11 / Right Ctrl + F11 |
| F-14B wing sweep AUTO / MAN; manual forward / aft | Right Ctrl + Backspace; hold Right Ctrl + Up / Down |
| Leave aircraft after coming to a stop | Hold Right Ctrl + X for one second |

The F-14B, F-15E and Flight Core test aircraft spawn with the power off. Main power or battery aligns the INS and readies the instruments and installed weapons. Press **F4** after applying power to start the engines at idle. Power off shuts down the engines and systems and clears the INS alignment. Separate left and right starter, throttle, brake, generator and fuel-feed inputs can be assigned in Controls. The F-16C keeps its cockpit startup procedure. Right Ctrl + I operates idle / cutoff. [Startup details (Japanese)](Note.md)

## Deck operations

Where supported, hold **Left Ctrl** and press **F6** for the LSO menu, **F7** to toggle the LSO display or **F8** to request / cancel catapult service. These actions appear under **ISA Flight Core - Deck Operations**. With the LSO menu active, hold Left Ctrl and press Up to clear, Down to hold, Left to request a ball call or Right to wave off. [Carrier Ops handoff](../../_handoff_CarrierOps_F14B/MANIFEST.md)

## Weapons, radar and electronic warfare

| Action | Default |
| --- | --- |
| Air-to-air / air-to-ground / dogfight / missile override | **Left Ctrl + 1 / 2 / 3 / 4** |
| Select weapon / master arm | **V** or Mouse 4 / Right Ctrl + 0 |
| Trigger / weapon release | Left mouse button away from cockpit switches, or **Right Ctrl + Space** in aircraft without cockpit clicks / **F5** |
| Designate / undesignate / next target | **Left Ctrl + F**, I or Mouse 5 / **Left Ctrl + Z** or O / Apostrophe |
| Radar mode | **R** |
| Decrease / increase radar range | **Left Ctrl + Q / E** or 7 / 8 |
| Radar azimuth width / scan bars | Right Ctrl + left bracket / Right Ctrl + right bracket |
| Antenna down / up, sensor cursor | Left bracket / right bracket, arrow keys |
| Toggle ECM, manual chaff and flare | **6 / F1** |
| Cycle SOI / release submode | **Left Ctrl + V / Left Ctrl + 5** |
| Laser fire / snowplow / pod standby | Right Ctrl + End / Right Ctrl + J / Right Ctrl + K |
| Rearm / refuel | Delete |

Weapon selection with V is active at the pilot seat. Infantry and standard vehicle weapon bindings take priority in their own contexts.

In the F-14B and F-15E, apply aircraft power and press **6** to switch on ECM and start its 180-second warm-up. Press **6** again to switch it off and clear the warm-up timer. In the F-16C, **6** toggles transmit consent. ECM states on the RWR repeater are STBY (standby), WARM (warming), ARM (awaiting threat) and TX (transmitting). For F-16C automatic countermeasures, select AUTO on CMDS MODE and enable CH or FL as required. CMS aft and right can be bound independently. For handheld SOFLAM, hold F4 to lase and use Right Ctrl + mouse wheel to zoom.

## View, MFD and cockpit

| Action | Default |
| --- | --- |
| First-person / third-person view (standard) | Backspace |
| Look, adjust head position and zoom, reset | Mouse; hold L and use mouse / wheel; M |
| F-16C cockpit cursor | Middle mouse button or Right Shift + K |
| F-16C switches / knobs | Left mouse button / Right Ctrl + mouse wheel |
| F-14B / F-15E keyboard panel (either seat) | Right Shift + K to open or close, Right Shift + Page Up / Page Down to select, Right Ctrl + Page Down / Page Up to decrease / increase or operate |
| MFD and RWR repeater / background opacity | **Left Ctrl + Tab** / Right Shift + F6 |
| Twin-engine radar display toggle / range | **Left Ctrl + R** / Left Ctrl + Q / E or 7 / 8 |
| Twin-engine display power | Right Shift + F5 |
| F-15E left / right / center / fourth rear display next page | Left / Right / Down / Up |
| F-14B rear seat DATA / DETAIL | Down / Up |
| F-15E front-seat instrument / navigation page | Right Ctrl + Left / Right |
| Twin-engine front / rear cockpit while flying solo | Right Ctrl + O |

While the twin-engine radar display is open, arrow keys move its cursor. Close it with Left Ctrl + R to resume paging.

## Instruments, navigation and lighting

| Adjustment | Right Ctrl to decrease / Right Shift to increase |
| --- | --- |
| Altimeter pressure | F1 |
| Standby attitude pitch correction | F3 |
| Twin-engine display brightness | F4 |
| HUD brightness / HUD night and day setting | F7 / F8 |
| UFC brightness / cockpit lighting / display contrast | 7 / 8 / 9 |
| Twin-engine taxi and landing lights / navigation lights | 1 / 3 |
| Selected heading / selected course | Period / Equals |

In the F-14B, LIGHTS ON (Right Shift + 1) selects both taxi and landing lights. OFF (Right Ctrl + 1) turns both off. The F-15E and F-16C use the TAXI / OFF / LAND positions. The lights require main power and fully extended gear. On the test jet without a LIGHTS switch, the landing light comes on automatically under those conditions.

| Other action | Default |
| --- | --- |
| Cage / uncage standby attitude indicator; anti-collision light | Right Ctrl + F5; Right Shift + 5 |
| Attitude hold / altitude hold / autopilot disconnect | Right Ctrl + A / S / Z |
| Heading hold / bank hold / navigation steering | Right Ctrl + D / Q / E |
| F-15E pitch, roll and rudder trim | Right Shift + Up / Down, Left / Right, left / right bracket |
| F-15E mark current position / acknowledge master caution | Right Ctrl + M / Right Shift + Backspace |

## Gamepad and HOTAS

| Action | Default |
| --- | --- |
| Pitch and roll / view | Left stick / right stick |
| Rudder / increase and decrease throttle | L3 + right stick left / right; L3 + RT / LT |
| Cockpit interaction / airbrake / rearm | A / Y / L3 + Y |
| Designate and undesignate / cursor / SOI and next target | L3 + RB / LB; L3 + D-pad; L3 + right stick up / down |
| Trigger / release / select weapon / chaff and flare | L3 + R3 / L3 + X / L3 + B / L3 + A |
| Leave aircraft after coming to a stop | Hold L3 first, then hold it with Menu for one second |

L3 is the left-stick click. Holding L3 + LT at minimum throttle applies the wheel brakes. Assign HOTAS axes and buttons in Controls.

[???](Keyboard.md)
