# Default aircraft controls in Arma Reforger

All three aircraft share one controls category. Aircraft-specific entries name the supported aircraft. Find the keyboard trigger under **Weapons**, keyboard panel controls under **View and displays**, and UFC and display adjustments under **Instruments and navigation**. Gamepad toggles are under **Gamepad and flight stick (HOTAS)**. You can bind separate joystick buttons to each state. Repeating the same command keeps that state selected.

Numbers refer to the top row. No defaults use the numeric keypad. Hold the modifier before pressing the second key. For paired controls, **Right Shift** selects on, deploy or show, and **Right Ctrl** selects off, retract or hide. ISA reserves Left Shift and Left Ctrl for throttle. Top-row 1 and 2 are unassigned in ISA by default. Available actions depend on the aircraft and occupied seat. Change bindings under **Settings → Controls → ISA Flight Core**. [Binding audit](Keyboard_Audit.md)

Standard controls use **G** for the radio menu, **T** for direct voice, **Caps Lock** for radio transmit and **/** for chat. Aircraft controls pause while the radio menu, chat or inventory is open.

Key names follow the US layout. On JIS keyboards, the corresponding physical keys for `=`, `[`, `]` and `'` are `^`, `@`, `[` and `:`.

## Start, fly and land

| Action | Default |
| --- | --- |
| Start / stop engine | **F4 / Right Ctrl + I**. In the F-16C, return the throttle to idle before stopping. |
| Main power on / off | Right Shift + M / Right Ctrl + M |
| Pitch down / up, roll left / right, rudder left / right | W / S, A / D, Q / E |
| Decrease / increase throttle | Hold **Left Ctrl / Left Shift** |
| Lower / raise gear | **Right Shift + G / Right Ctrl + G** |
| Fully extend / retract flaps | **Right Shift + F / Right Ctrl + F**. Select intermediate flaps in the cockpit or with R3 + Y on the gamepad. |
| Airbrake | **X**, or gamepad **Y** while moving |
| Wheel brake / parking brake | Hold **B** / **N** |
| Open / close canopy | **Right Shift + C / Right Ctrl + C** |
| Lower / raise arresting hook | **Right Shift + H / Right Ctrl + H** on equipped aircraft |
| Extend / retract refuelling probe | **Right Shift + T / Right Ctrl + T** on equipped aircraft |
| F-14B wing sweep AUTO / MAN; manual forward / aft | Right Ctrl + End, then hold Right Ctrl + Up / Down |
| Leave aircraft after stopping on the ground | Hold **Right Ctrl + X** or gamepad **L3 + Menu** for one second |

The F-14B, F-15E and Flight Core test aircraft spawn with the power off. Press **Right Shift + M** to turn on main power, align the INS and ready the instruments and installed weapons. Press **F4** after applying power to start the engines at idle. Power off shuts down the engines and systems and clears the INS alignment. You can bind each brake separately on all three aircraft. Independent starters, throttles and generators are available on the F-14B and F-15E. Fuel feeds and throttle limits are adjustable on the F-15E. In the F-16C, the same keys move the cockpit MAIN PWR switch to MAIN or OFF. **F4** and the JFS switch both require MAIN PWR at BATTERY or MAIN, FUEL MASTER on, ENG FEED set above OFF, and the throttle at CUTOFF. At 20% RPM, select IDLE with **Right Shift + I** or the cockpit throttle detent. To shut down, bring the throttle to idle and press **Right Ctrl + I** to select CUTOFF. [Startup details (Japanese)](Note.md)

## Carrier Ops (LSO)

In the pilot seat, press **Z** to open the pilot menu on the HUD. Select an item with **Up / Down**, the mouse wheel or the gamepad D-pad. Press **Enter** or gamepad **X** to execute it. Press **Z** again or press **Esc** to close the menu. Flight controls pause while the menu is open. If the list is empty, the HUD briefly shows “No items.”

Where carrier operations are supported, the deck LSO uses **Z** to open the LSO menu and **Z** or **Esc** to close it. Hold **Right Ctrl** and press **Up** to clear for landing, **Down** to hold, **Left** to request a ball call or **Right** to wave off. Use **Right Ctrl + Home** to toggle the LSO display and **Right Ctrl + Enter** to request or cancel catapult service. On deck, **Z** is also the standard prone key. Change the pilot menu and deck bindings under **Settings → Controls → ISA Flight Core → Carrier Ops (LSO)**.

**Esc** also closes the keyboard panel, cockpit cursor mode and rearm screen. Each press closes the frontmost open UI. With none of these open, **Esc** opens the standard pause menu. Use the existing display controls for MFD, RWR and status overlays.

## Weapons, radar and electronic warfare

| Action | Default |
| --- | --- |
| Air-to-air / air-to-ground / dogfight / missile override | **Right Shift + A / S / D / W** |
| Select weapon / master arm ARM and SAFE | **V** or Mouse 4 / **Right Shift + E / Right Ctrl + E** |
| Trigger / weapon release | Left mouse button away from cockpit switches, or **Right Ctrl + Space** in the F-14B and F-15E / **Right Shift + V** |
| Designate / undesignate / next target | **I** or Mouse 5 / **O** / Right Shift + Enter |
| Radar mode | **R** |
| Decrease / increase radar range | **Minus / Equals** |
| Radar azimuth width / scan bars | Right Ctrl + left bracket / Right Ctrl + right bracket |
| Antenna down / up, sensor cursor | Left bracket / right bracket, arrow keys |
| Toggle ECM, manual chaff and flare | **6 / F1** |
| Cycle SOI / release submode | **Right Shift + Tab / Q** |
| F-15E / F-16C laser enable / disable, snowplow on / off, pod operate / standby | **Right Shift / Right Ctrl + Semicolon / Y / Apostrophe** |
| Rearm / refuel | Right Shift + Insert |

Weapon selection with V is active at the pilot seat. Infantry and standard vehicle weapon bindings take priority in their own contexts.

In the F-14B and F-15E, apply aircraft power and press **6** to switch on ECM and start its 180-second warm-up. Press **6** again to switch it off and clear the warm-up timer. In the F-16C, **6** toggles transmit consent. ECM states on the RWR repeater are STBY (standby), WARM (warming), ARM (awaiting threat) and TX (transmitting). For F-16C automatic countermeasures, select AUTO on CMDS MODE and enable CH or FL as required. CMS aft and right can be bound independently. A chaff or flare command fires once at the start of the press.

With the SOFLAM equipped and raised to your eye, press **Right Shift + Semicolon** to take one measurement in RANGE or start marking in MARK. Press **Right Ctrl + Semicolon** to stop marking. Use Right Ctrl + mouse wheel to zoom. On a gamepad, L3 + RT measures range or toggles marking. If a menu blocks gameplay input, press Right Shift + Semicolon after closing it to resume marking.

## View, MFD and cockpit

| Action | Default |
| --- | --- |
| First-person / third-person view (standard) | Backspace |
| Look around in first person (both seats) | Mouse |
| Adjust eye height and zoom in first person (both seats) | Hold **Left Alt** and move the mouse up or down to adjust height. Scroll to zoom. The view direction stays fixed and both settings persist on release. |
| Reset first-person view direction, height and zoom | Right Shift + Home |
| Look around in third person | Hold **Left Alt** and move the mouse |
| Show / hide F-16C cockpit cursor | **Right Shift + K** to show, **Right Ctrl + K** or **Esc** to hide. Middle mouse button toggles it. |
| F-16C switches / knobs | Left mouse button / Right Ctrl + mouse wheel |
| F-14B / F-15E keyboard panel (either seat) | Right Shift + K to open, Right Ctrl + K or Esc to close, Right Shift + Page Up / Page Down to select, Right Ctrl + Page Down / Page Up to decrease / increase or operate |
| Show / hide MFD and RWR overlays (enabled by default), cycle background opacity | **Right Shift + U / Right Ctrl + U**, Right Shift + Delete |
| Show / hide F-14B / F-15E radar display | **Right Shift + R / Right Ctrl + R** |
| F-14B / F-15E display power on / off (lower repeater only in the F-14B rear seat) | **Right Shift + P / Right Ctrl + P** |
| F-15E left / right / center / fourth rear display next page | Left / Right / Down / Up |
| F-14B rear seat DATA / DETAIL | Down / Up |
| F-15E front-seat instrument / navigation page | Right Ctrl + Left / Right |
| F-14B / F-15E solo rear / front view | **Right Shift + O / Right Ctrl + O** |

While the F-14B / F-15E radar display is open, arrow keys move its cursor. Close it with Right Ctrl + R to resume paging. In the F-15E front seat, the powered displays take the arrow keys for paging while the radar display is closed. Each keyboard panel knob press moves it by one step.

## Instruments, navigation and lighting

| Adjustment | Right Ctrl to decrease / Right Shift to increase |
| --- | --- |
| Altimeter pressure | Comma |
| F-14B / F-15E standby attitude pitch correction | Minus |
| F-14B / F-15E display brightness | 5 |
| HUD brightness / HUD night and day setting (F-15E / F-16C) | 8 / J |
| UFC brightness (F-15E) / cockpit lighting / display contrast (F-14B / F-15E front seat) | 7 / 9 / 0 |
| Selected heading / selected course | Period / Equals |

| Lights | On (Right Shift) | Off (Right Ctrl) |
| --- | --- | --- |
| Landing lights | **L** | **L** |
| Navigation lights (F-14B / F-15E) | **N** | **N** |
| Anti-collision light | **B** | **B** |

The F-14B landing light switch also powers the taxi lights. In the F-15E and F-16C, Right Shift + L selects LAND and Right Ctrl + L selects OFF. Select TAXI in the cockpit. The landing lights require main power and fully extended gear. On the test jet without a LIGHTS switch, the landing lights come on automatically under those conditions.

| Other action | Default |
| --- | --- |
| Cage / uncage standby attitude indicator | Right Ctrl + Backspace |
| F-14B / F-15E attitude hold / altitude hold | Right Ctrl + W / S |
| Autopilot disconnect | Right Ctrl + A |
| F-15E heading hold / bank hold / navigation steering | Right Ctrl + D / Q / V |
| F-15E pitch, roll and rudder trim | Right Shift + Up / Down, Left / Right, left / right bracket |
| F-15E mark current position / acknowledge master caution | Right Ctrl + Insert / Right Shift + Backspace |

On aircraft fitted with AP, manual input monitoring starts 0.5 seconds after engagement. The AP disconnects when pitch or roll exceeds 25%, or yaw exceeds 50%, on the same axis for 1.0 continuous second. Returning to or below the threshold resets that axis's timer. Trim and throttle inputs are excluded. Re-engage the AP to resume hold.

## Gamepad and flight stick (HOTAS)

| Action | Default |
| --- | --- |
| Pitch and roll / view | Left stick / right stick |
| Rudder / increase and decrease throttle | L3 + right stick left / right; L3 + RT / LT |
| Main power ON / OFF | R3 + RT / R3 + LT |
| Engine start / stop (F-16C starts only) | R3 + X |
| F-16C IDLE / CUTOFF | L3 + View |
| Gear / flaps / parking brake | R3 + RB / R3 + Y / R3 + B |
| Open or close the keyboard panel (F-14B / F-15E) | R3 + A |
| Previous / next item, decrease / increase or operate | R3 + D-pad up / down, R3 + D-pad left / right |
| MFD / RWR overlays | R3 + View |
| F-16C cockpit interaction / airbrake (in motion) | A / Y |
| Open rearm screen / navigate / select | L3 + Y / L3 + D-pad / A |
| Designate / reject / cycle SOI / next target | L3 + D-pad up / down / left / right |
| Sensor cursor | R3 + right stick |
| Trigger / release / select weapon / chaff and flare | L3 + R3 / L3 + X / L3 + B / L3 + A |
| Leave aircraft after coming to a stop | Hold L3 first, then hold it with Menu for one second |

L3 and R3 are the left and right stick clicks. Press L3 or R3 first. View is the button to the left of Menu. Hold L3 + LT at minimum throttle to apply the wheel brakes. L3 + RB / LB also designate and reject. L3 + right stick up selects the next target, and down cycles the SOI.

For a cold start, turn on main power with R3 + RT and start with R3 + X. In the F-16C, wait for 20% RPM before selecting IDLE with L3 + View. After landing and stopping, set the parking brake. Bring the F-16C throttle to idle and select CUTOFF with L3 + View. In the other aircraft, stop the engines with R3 + X. Switch off main power with R3 + LT and hold L3 + Menu to leave.

Lamp test and AOA indexer brightness are adjustable on the F-16C. The F-15E lamp-test switches in both seats and F-14B AOA indexer brightness are fixed.

[日本語](Keyboard.md)
