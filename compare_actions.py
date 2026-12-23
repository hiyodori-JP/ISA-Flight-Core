"""Check Flight Core defaults against the local Reforger installation and workspace add-ons."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import zlib

from tools.gen_input import ACTIONS, CONTEXTS, STATE_KEY_PAIRS, MENU_OUTPUT, OUTPUT, Combo, render_config, render_menu
from tools.pak_extract import entries


ROOT = Path(__file__).resolve().parent
PROJECTS = (ROOT, *(ROOT.parent / name for name in ("F-14B", "F-15E", "F-16C")))
INPUT_CONFIG = "configs/system/chimerainputcommon.conf"
COCKPIT = {
    "GlobalContext", "IngameContext", "PlayerCameraContext", "CharacterCompartmentContext",
    "ActionMenuContext", "VONContext", "VONMenuOpeningContext", "InstantVotingContext",
    "ISARadioContext", "ISAVONContext", "ACMS_KeysContext",
}
ON_FOOT = (COCKPIT - {"CharacterCompartmentContext"}) | {
    "CharacterGeneralContext", "CharacterMovementContext", "CharacterWeaponContext",
    "CharacterMovementLeanContext", "CharacterMovementStanceContext",
    "GadgetContext", "GadgetContextRaisable", "GadgetContextToggleable",
}
SOFLAM_CONTEXTS = {"LaseContext", "SoflamContext"}
ON_FOOT_MOD = SOFLAM_CONTEXTS | {"LsoMenuContext"}
DECK_CONTEXT = "DeckContext"
PILOT_WEAPON_CONTEXT = "PilotWeaponContext"
PILOT = {"FlightContext", "MainPowerContext", "WingContext", "TwinPanelContext", "TwinDisplayContext", "SoloViewContext", "CursorContext", PILOT_WEAPON_CONTEXT, DECK_CONTEXT}
OBSERVER = {"ObserverContext", "TwinDisplayContext", "SoloViewContext", "CursorContext"}
COCKPIT_STATES = (
    PILOT | {"AirbrakeContext", "ClickableCockpitContext"},
    PILOT | {"LeaveContext", "ClickableCockpitContext"},
    PILOT | {"AirbrakeContext", "KeyboardAircraftContext", "KeyboardPanelContext"},
    PILOT | {"LeaveContext", "KeyboardAircraftContext", "KeyboardPanelContext"},
    OBSERVER | {"LeaveContext", "ClickableCockpitContext"},
    OBSERVER | {"LeaveContext", "KeyboardPanelContext"},
    ON_FOOT_MOD | {DECK_CONTEXT},
)
REMOVED_ACTIONS = {
    "Canopy", "Hook", "Probe", "LandingLightUp", "LandingLightDown", "PositionLightUp",
    "PositionLightDown", "Beacon", "DisplayPower", "AirScope", "SwitchSeat", "MasterArm",
    "Lase", "PodStandby", "Snowplow", "Clock", "PanelTest",
}
REMOVED_REF = re.compile(r"\bISA_FC_(?:Input_)?(?:" + "|".join(sorted(REMOVED_ACTIONS)) + r")\b")
FIXED_DEFAULTS = {
    "Airbrake": ("KC_X",),
    "LsoMenu": ("KC_Z",),
    "ParkingBrake": ("KC_N",),
    "EngineStart": ("KC_F4",),
    "EcmToggle": ("KC_6",),
    "Decoys": ("KC_F1",),
    "WheelMenuUp": ("KC_UP",),
    "WheelMenuDown": ("KC_DOWN",),
    "WheelMenuExecute": ("KC_RETURN",),
    "WheelMenuClose": ("KC_ESCAPE",),
    "MainPowerOn": ("KC_RSHIFT", "KC_M"),
    "MainPowerOff": ("KC_RCONTROL", "KC_M"),
}
PAD_DEFAULTS = {
    "MainPowerOn", "MainPowerOff", "Engine", "Gear", "Flaps", "ParkingBrake", "IdleCutoff",
    "KeyboardPanel", "PanelPrevious", "PanelNext", "PanelDecrease", "PanelIncrease", "Hud",
}
PAD_DIRECTIONS = {"Designate": "pad_up", "Reject": "pad_down", "Soi": "pad_left", "TargetStep": "pad_right"}
LEFT_KEYS = {"ThrottleUp": "KC_LSHIFT", "ThrottleDown": "KC_LCONTROL", "HeadMove": "KC_LMENU"}
HEAD_MOVE = ("HeadMove", ("keyboard:KC_LMENU",))
ALLOWED_STANDARD_COLLISIONS = {
    HEAD_MOVE: {
        "data/PlayerCameraContext/Freelook",
        "data/PlayerCameraContext/FreelookToggle",
        "data/PlayerCameraContext/FreelookReset",
    },
    ("Airbrake", ("keyboard:KC_X",)): {
        "data/CharacterCompartmentContext/GetOut",
        "data/CharacterCompartmentContext/JumpOut",
    },
    ("LsoMenu", ("keyboard:KC_Z",)): {
        "data/CharacterCompartmentContext/VehicleDoorToggle",
        "data/CharacterCompartmentContext/VehicleTurnOutToggle",
        "data/CharacterMovementContext/CharacterProne",
    },
}
THERMAL_GAIN_MODIFIER = "CIE_Thermal_68F8A813D7EF1E30/GlobalContext/NightVision_ThermalGainModifier"
# These expose pointer state to scripts and UI. They do not perform a gameplay command.
RAW_MOUSE = {"MouseX", "MouseY", "MouseWheel", "MouseLeft", "MouseMiddle", "MouseRight", "MouseXRel"}
INPUT_REF = re.compile(r'\bInputSource[^\n]*:\s*"(?:\{[0-9A-Fa-f]+\})?([^"]+)"')
COMBO = re.compile(r"^( +)(?:InputSource )?InputSourceCombo [^\n]+\{\n(.*?)^\1\}", re.M | re.S)
RESERVED_KEYS = {
    "Left Shift/Ctrl outside throttle": re.compile(rb"\bKC_L(?:SHIFT|CONTROL)\b"),
    "Right Alt": re.compile(rb"\bKC_R(?:MENU|ALT)\b"),
    "Left Alt outside HeadMove": re.compile(rb"\bKC_L(?:MENU|ALT)\b"),
    "Unassigned top-row 1/2": re.compile(rb"\bKC_[12]\b"),
    "Numpad": re.compile(rb"\bKC_(?:NUMPAD\w*|NUMLOCK|ADD|SUBTRACT|MULTIPLY|DIVIDE|DECIMAL)\b"),
}


def blocks(text, indent, keyword):
    return re.findall(
        rf'^{indent}{keyword} (\w+)(?:\s+:\s+"[^"]+")?(?: \{{\}}| \{{\n(.*?)^{indent}\}})',
        text, re.M | re.S,
    )


def signature(inputs):
    # A source listening to the whole wheel also listens to either direction.
    return tuple(sorted(
        value.rstrip("+-") if value.startswith("mouse:wheel") else
        "keyboard:KC_LMENU" if value == "keyboard:KC_LALT" else value
        for value in inputs
    ))


def inputs_in(body):
    return re.findall(r'\bInput "([^"]+)"', body)


def read_bindings(body, resources):
    body = body.replace("\r\n", "\n")
    groups = [inputs_in(combo) for _, combo in COMBO.findall(body)]
    groups += [[value] for value in inputs_in(COMBO.sub("", body))]
    found = {signature(group) for group in groups
             if group and all(not value.endswith(":placeholder") for value in group)}
    for path in INPUT_REF.findall(body):
        source = resources.get(path.lower())
        if source:
            found.update(read_bindings(source, resources))
    return found


def external_actions(text, resources):
    """Get actions per active context, keeping actions defined directly in the context."""
    text = text.replace("\r\n", "\n").expandtabs(1)
    top = {name: read_bindings(body, resources) for name, body in blocks(text, "  ", "Action")}
    contexts = {}
    for name, body in blocks(text, "  ", "ActionContext"):
        defined = {action: read_bindings(action_body, resources)
                   for action, action_body in blocks(body, "    ", "Action")}
        referenced = re.findall(r'^    "(\w+)"$', body, re.M)
        for action in referenced:
            defined.setdefault(action, top.get(action, set()))
        contexts[name] = defined
    return top, contexts


def unpack_inputs(addons, standard_only=False):
    folders = [addons / "data"]
    if not standard_only:
        folders = [addons, *(p for p in addons.iterdir() if p.is_dir() and p.name != "addons")]
        workshop = addons / "addons"
        if workshop.is_dir():
            folders.extend(p for p in workshop.iterdir() if p.is_dir())
    packages = {}
    scanned = 0
    for folder in folders:
        sources = {}
        for pak in sorted(folder.glob("*.pak")):
            scanned += 1
            with pak.open("rb") as data:
                for path, offset, stored, _, compressed in entries(str(pak)):
                    name = path.lower()
                    if not (name == INPUT_CONFIG or name == "configs/chat/chattoggleinputsource.conf"
                            or name.startswith("configs/system/actioncontext/") and name.endswith(".conf")):
                        continue
                    data.seek(offset)
                    payload = data.read(stored)
                    if compressed:
                        payload = zlib.decompress(payload)
                    sources[name] = payload.decode("utf-8-sig")
        if INPUT_CONFIG in sources:
            packages[folder.name] = sources
    return packages, scanned


def external_inputs(packages, contexts, cursor_actions, include_airplane_keys=True):
    result = defaultdict(set)
    vanilla_top, vanilla = external_actions(packages["data"][INPUT_CONFIG], packages["data"])
    for package, sources in packages.items():
        if package.endswith("_6C2F1A7E9B4D3C50"):
            continue  # the installed package and this local checkout share one add-on GUID
        _, definitions = external_actions(sources[INPUT_CONFIG], sources)
        for context, actions in definitions.items():
            # The local aircraft fly through ISA_FC_AircraftComponent. Review native airplane
            # keyboard defaults too, while its native weapon/controller inputs remain seat-specific.
            if (context not in contexts and context != "MenuWithEditorContext"
                    and not (include_airplane_keys and context == "AirplaneContext")):
                continue
            for action, assigned in actions.items():
                if context == "GlobalContext" and action in RAW_MOUSE:
                    continue
                if context == "MenuWithEditorContext" and action not in cursor_actions:
                    continue
                fallback = vanilla.get(context, {}).get(action, vanilla_top.get(action, set()))
                for binding in assigned or fallback:
                    if context == "AirplaneContext" and not all(key.startswith("keyboard:") for key in binding):
                        continue
                    result[binding].add(f"{package}/{context}/{action}")
    return result


def check_duplicates(bindings, contexts, label):
    used = defaultdict(list)
    for action in contexts:
        for binding in bindings[action]:
            used[binding].append(action)
    return [f"{label}: {' + '.join(binding)} → {', '.join(actions)}"
            for binding, actions in used.items() if len(actions) > 1]


def pilot_weapon_guard():
    script = (ROOT / "Scripts/Game/ISA_FC_PilotController.c").read_text(encoding="utf-8")
    method = re.search(r"protected bool CanSelectPilotWeapon\(InputManager input\)\s*\{(.*?)^\t\}", script, re.M | re.S)
    guarded_activation = re.search(
        rf'if \(CanSelectPilotWeapon\(input\)\)\s+input\.ActivateContext\("ISA_FC_{PILOT_WEAPON_CONTEXT}"\);',
        script,
    )
    if not method or not guarded_activation:
        return set()
    return set(re.findall(r'!input\.IsActionActive\("(\w+)"\)', method[1]))


def soflam_contexts_guarded():
    script = (ROOT / "Scripts/Game/ISA_FC_Network.c").read_text(encoding="utf-8")
    body = re.search(r"protected void ISA_FC_UpdateLaser\(.*?^\t\}", script, re.M | re.S)
    if not body:
        return False
    eligibility = re.search(
        r"if \(character && \(!access \|\| !access\.GetCompartment\(\)\) && GetIsBinocularsZoomed\(\)"
        r" && !ISA_FC_InputGuard\.IsBlocked\(\)\)\s*\{[^{}]*?designator = [^{}]+\}",
        body[0],
    )
    if not eligibility:
        return False
    guard = re.search(r"if \(!designator\)\s*\{[^{}]*?return;\s*\}", body[0][eligibility.end():])
    if not guard:
        return False
    after_guard = body[0][eligibility.end() + guard.end():]
    return all(
        script.count(f'ActivateContext("ISA_FC_{name}")') == 1
        and f'ActivateContext("ISA_FC_{name}")' in after_guard
        for name in SOFLAM_CONTEXTS
    )


def check_strings(strings, menu):
    errors = []
    if re.findall(r'm_sName "([^"]+)"', menu) != ["ISA_FlightCore"]:
        errors.append("Expected a single ISA Flight Core category.")
    if re.search(r"従来|legacy binding|双発機|クリック不可機|twin-engine|ISA_FC_Menu_Keyboard\b|ISA_FC_MenuSection_UFC_AND_DISPLAYS_F_15E\b",
                 strings + menu, re.I):
        errors.append("Obsolete menu section or binding label.")
    items = list(re.finditer(r'^   Id "([^"\n]+)"\n((?:   Target_.*\n)*)', strings, re.M))
    ids = [item[1] for item in items]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate stringtable IDs.")
    labels = set(re.findall(r'm_sDisplayName "#([^"]+)"', menu))
    for label in set(ids) - labels:
        if label.startswith(("ISA_FC_Input_", "ISA_FC_Menu_", "ISA_FC_MenuSection_")):
            errors.append(f"Unused input label: {label}")
    for label in labels - set(ids):
        errors.append(f"Menu label missing from stringtable: {label}")
    for language in ("en_us", "ja_jp"):
        target = re.compile(rf'^   Target_{language} "(.+)"$', re.M)
        values = {}
        for item in items:
            match = target.search(item[2])
            if not match:
                errors.append(f"{item[1]}: missing {language} text")
            else:
                values[item[1]] = match[1]
        runtime = (ROOT / f"Language/ISA_FC_Strings.{language}.conf").read_text(encoding="utf-8-sig")
        arrays = {}
        for section in ("Ids", "Texts"):
            block = re.search(rf"^ {section} {{\n(.*?)^ }}", runtime, re.M | re.S)
            arrays[section] = re.findall(r'^  "(.*)"$', block[1], re.M) if block else []
        if (len(arrays["Ids"]) != len(arrays["Texts"]) or len(arrays["Ids"]) != len(values)
                or dict(zip(arrays["Ids"], arrays["Texts"])) != values):
            errors.append(f"{language} runtime strings differ from ISA_FC_Strings.st.")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-addons", type=Path, help="Installed game addons directory, including its addons/ Workshop directory")
    parser.add_argument("--vanilla", type=Path, help="Alternative extracted vanilla Configs/System/chimeraInputCommon.conf")
    parser.add_argument("--standard-only", action="store_true", help="Compare external bindings with the standard game only")
    args = parser.parse_args()
    if not args.game_addons and not args.vanilla:
        parser.error("Specify --game-addons or --vanilla to verify standard defaults.")
    errors = []
    config = OUTPUT.read_text(encoding="utf-8")
    if config != render_config():
        errors.append(f"{OUTPUT} differs from tools/gen_input.py")

    bindings = {}
    allowed_left_keys = Counter()
    for action in ACTIONS:
        if action.name in bindings:
            errors.append(f"Duplicate action definition: {action.name}")
        assigned = []
        for source in action.inputs:
            values = source.inputs if isinstance(source, Combo) else (source,)
            if any(value.input.endswith(":placeholder") for value in values):
                continue
            assigned.append(signature(value.input for value in values))
        bindings[action.name] = assigned
        if action.name in LEFT_KEYS:
            key = LEFT_KEYS[action.name]
            expected = f"keyboard:{key}"
            keyboard = [binding for binding in assigned if any(value.startswith("keyboard:") for value in binding)]
            if keyboard != [(expected,)] or not any(
                not isinstance(source, Combo) and source.input == expected and source.preset == "pressed"
                for source in action.inputs
            ):
                errors.append(f"{action.name}: expected only held {key} as its keyboard default")
            else:
                allowed_left_keys[key.encode()] += 1
        if action.name in PAD_DEFAULTS and not any(
            isinstance(source, Combo) and source.inputs[0].input in {"gamepad0:thumb_left", "gamepad0:thumb_right"}
            for source in action.inputs
        ):
            errors.append(f"{action.name}: missing L3/R3 gamepad default.")
        if action.name in PAD_DIRECTIONS:
            expected = ("gamepad0:thumb_left", f"gamepad0:{PAD_DIRECTIONS[action.name]}")
            if not any(isinstance(source, Combo) and tuple(value.input for value in source.inputs) == expected
                       for source in action.inputs):
                errors.append(f"{action.name}: missing ordered L3 + D-pad default.")

    for missing in LEFT_KEYS.keys() - bindings.keys():
        errors.append(f"Missing required action: {missing}")

    conf_files = [conf for project in PROJECTS for conf in project.rglob("*.conf")
                  if ".git" not in conf.parts and "ISA Flight Core" not in conf.relative_to(project).parts]
    for project in PROJECTS:
        for directory in ("Scripts", "Configs", "Language"):
            for path in (project / directory).rglob("*"):
                if path.suffix not in {".c", ".conf", ".st"}:
                    continue
                data = path.read_text(encoding="utf-8-sig")
                for ref in set(REMOVED_REF.findall(data)):
                    errors.append(f"{path}: removed input {ref}")
                if path.name == "ISA_FC_PanelBindings.c":
                    for kind, name in re.findall(r'\b(Button|Knob)\("(\w+)"', data):
                        actions = {name} if kind == "Button" else {name + "Up", name + "Down"}
                        for missing in actions - bindings.keys():
                            errors.append(f"{path}: unknown panel input {missing}")
    reserved = Counter()
    for conf in conf_files:
        data = conf.read_bytes()
        for key, pattern in RESERVED_KEYS.items():
            count = len(pattern.findall(data))
            if conf == OUTPUT:
                count -= sum(n for code, n in allowed_left_keys.items() if pattern.fullmatch(code))
            if count:
                reserved[key] += count
                errors.append(f"Unexpected {key} in {conf}: {count}")

    menu = MENU_OUTPUT.read_text(encoding="utf-8")
    if menu != render_menu():
        errors.append(f"{MENU_OUTPUT} differs from tools/gen_input.py")
    strings = (ROOT / "Language/ISA_FC_Strings.st").read_text(encoding="utf-8-sig")
    string_errors = check_strings(strings, menu)
    errors += string_errors
    defined_guids = Counter(re.findall(r'"\{([0-9A-F]{16})\}" \{', (config + menu + strings).upper()))
    duplicates = [guid for guid, count in defined_guids.items() if count > 1]
    errors.extend(f"Duplicate definition GUID: {guid}" for guid in duplicates)
    menu_actions = Counter(re.findall(r'm_sActionName "(?:ISA_FC_)?(\w+)"', menu))
    menu_actions.pop("separator", None)
    for action in sorted(bindings.keys() | menu_actions.keys()):
        if menu_actions[action] != 1 or action not in bindings:
            errors.append(f"{action}: expected an input definition and one menu entry")
    for action, assigned in bindings.items():
        keyboard = [binding for binding in assigned if all(key.startswith("keyboard:") for key in binding)]
        if len(keyboard) > 1:
            errors.append(f"{action}: multiple keyboard defaults")
    contexts = {name: actions for name, _, _, actions in CONTEXTS}
    context_settings = {name: (priority, flags) for name, priority, flags, _ in CONTEXTS}
    esc_contexts = ("PanelCloseContext", "LsoMenuContext")
    priority, flags = context_settings["WheelMenuContext"]
    actions = contexts["WheelMenuContext"]
    if priority <= 10000 or flags != 0 or not {"LsoMenu", "WheelMenuClose"} <= set(actions):
        errors.append("WheelMenuContext must be modal above GlobalContext and include its toggle and close actions.")
    for name, refs in contexts.items():
        shared = {"LsoMenu", "WheelMenuClose"} if name in esc_contexts else {"LsoMenu"}
        if name != "WheelMenuContext" and set(actions).intersection(refs) - shared:
            errors.append(f"{name}: wheel menu controls must only be active in WheelMenuContext.")
    if len(STATE_KEY_PAIRS) != 18:
        errors.append("Expected 18 directional action pairs.")
    stick_buttons = {action.name for action in ACTIONS for source in action.inputs
                     if not isinstance(source, Combo) and source.input == "joystick:placeholder"
                     and source.preset == "joystick:click"}
    for context, key, on, off, _ in STATE_KEY_PAIRS:
        for action, modifier in ((on, "RSHIFT"), (off, "RCONTROL")):
            if action not in stick_buttons:
                errors.append(f"{action}: missing joystick button slot")
            expected = signature((f"keyboard:KC_{modifier}", f"keyboard:KC_{key}"))
            if bindings.get(action) != [expected] or action not in contexts[context]:
                errors.append(f"{action}: expected {modifier} + {key} in {context}")
    if not {"Soflam", "LaserOn", "LaserOff"} <= set(contexts["LaseContext"]):
        errors.append("The laser pair must also be available to ground SOFLAM.")
    if not {"CockpitPanelShow", "CockpitPanelHide"} <= set(contexts["KeyboardPanelContext"]):
        errors.append("The panel visibility pair must be shared by mouse and keyboard cockpits.")
    for action, keys in FIXED_DEFAULTS.items():
        expected = signature(f"keyboard:{key}" for key in keys)
        assigned = bindings.get(action, [])
        if action in {"LsoMenu", "WheelMenuClose"} and assigned != [expected]:
            errors.append(f"{action}: expected only {' + '.join(keys)}")
        elif expected not in assigned:
            errors.append(f"{action}: expected default {' + '.join(keys)}")
    for action in ("Engine", "EngineStart", "EcmToggle"):
        if action not in contexts["FlightContext"] or action in contexts["KeyboardAircraftContext"]:
            errors.append(f"{action}: expected the dedicated flight action in both cockpit modes")
    if not soflam_contexts_guarded():
        errors.append("SOFLAM contexts must only activate on foot, while looking through SOFLAM with input unblocked.")
    cursor_menu = contexts.pop("CursorMenuContext")
    look_actions = ("LookRight", "LookLeft", "LookUp", "LookDown")
    if contexts["FreelookMouseContext"] != look_actions:
        errors.append("FreelookMouseContext must contain only the four ISA look directions.")
    for name in ("FlightContext", "ObserverContext"):
        if not {*look_actions, "HeadMove", "HeadReset"} <= set(contexts[name]):
            errors.append(f"{name}: missing camera controls.")
    menu_back = contexts.pop("MenuBackContext")
    internal = []
    for name, actions in contexts.items():
        internal += check_duplicates(bindings, actions, name)
    for state in COCKPIT_STATES:
        actions = {action for context in state for action in contexts[context]}
        internal += check_duplicates(bindings, sorted(actions), " + ".join(sorted(state)))
    errors += internal

    if args.game_addons:
        packages, scanned = unpack_inputs(args.game_addons, args.standard_only)
    else:
        source_dir = args.vanilla.parent.parent
        chat = source_dir / "Chat/ChatToggleInputSource.conf"
        resources = {INPUT_CONFIG: args.vanilla.read_text(encoding="utf-8-sig")}
        if chat.is_file():
            resources["configs/chat/chattoggleinputsource.conf"] = chat.read_text(encoding="utf-8-sig")
        packages, scanned = {"data": resources}, 0
    if "data" not in packages:
        parser.error("Could not read the vanilla data input config. Check --game-addons.")
    if "configs/chat/chattoggleinputsource.conf" not in packages["data"]:
        parser.error("ChatToggleInputSource.conf is required. Use --game-addons or extract it beside the vanilla config.")
    vanilla_actions, vanilla = external_actions(packages["data"][INPUT_CONFIG], packages["data"])
    vanilla_config = packages["data"][INPUT_CONFIG].replace("\r\n", "\n").expandtabs(1)
    vanilla_contexts = dict(blocks(vanilla_config, "  ", "ActionContext"))
    pause_priority = re.search(r"^   Priority (\d+)", vanilla_contexts.get("IngameContext", ""), re.M)
    editor_menu_priority = re.search(r"^   Priority (\d+)", vanilla_contexts.get("MenuWithEditorContext", ""), re.M)
    escape = ("keyboard:KC_ESCAPE",)
    if not pause_priority or escape not in vanilla.get("IngameContext", {}).get("MenuOpen", ()):
        errors.append("Expected the stock IngameContext to bind MenuOpen to Escape.")
    else:
        for name in esc_contexts:
            priority, flags = context_settings[name]
            if priority <= int(pause_priority[1]) or flags != 10 or "WheelMenuClose" not in contexts[name]:
                errors.append(f"{name}: expected exclusive overlay Escape above IngameContext.")
    priority, flags = context_settings["MenuBackContext"]
    if not editor_menu_priority or min(priority, context_settings["PanelCloseContext"][0]) <= int(editor_menu_priority[1]):
        errors.append("MenuBackContext and PanelCloseContext must take priority over MenuWithEditorContext.")
    if priority <= 50 or flags != 10 or menu_back != ("MenuBack",) or escape not in vanilla_actions.get("MenuBack", ()):
        errors.append("MenuBackContext must consume the stock MenuBack input above MenuContext.")
    if ("mouse:wheel",) not in vanilla.get("GlobalContext", {}).get("MouseWheel", ()):
        errors.append("HeadMove zoom requires the global mouse wheel.")
    if ("keyboard:KC_LMENU",) not in vanilla.get("PlayerCameraContext", {}).get("Freelook", ()):
        errors.append("The stock freelook binding must use Left Alt.")
    missing = (COCKPIT | ON_FOOT) - vanilla.keys() - {"ISARadioContext", "ISAVONContext", "ACMS_KeysContext"}
    if missing:
        parser.error(f"Missing vanilla contexts: {', '.join(sorted(missing))}.")
    if not args.standard_only:
        for project in sorted(ROOT.parent.iterdir()):
            conf = project / "Configs/System/chimeraInputCommon.conf"
            if project != ROOT and conf.is_file():
                packages[f"workspace/{project.name}"] = {INPUT_CONFIG: conf.read_text(encoding="utf-8-sig")}
    categories = {
        "cockpit": external_inputs(packages, COCKPIT, cursor_menu),
        "on foot": external_inputs(packages, ON_FOOT, (), include_airplane_keys=False),
    }
    v = ("keyboard:KC_V",)
    guarded = pilot_weapon_guard()
    infantry_v = {entry.rsplit("/", 1)[1] for entry in categories["on foot"].get(v, ())
                  if entry.startswith("data/CharacterWeaponContext/")}
    if not infantry_v or not infantry_v <= guarded:
        errors.append("V must yield to the standard infantry weapon actions.")
    standard_conflicts = defaultdict(set)
    allowed_conflicts = defaultdict(set)
    mod_conflicts = defaultdict(set)
    shared_thermal_modifier = False
    for name, actions in contexts.items():
        if name in {"RearmContext", "WheelMenuContext"}:
            continue  # Modal screens suppress the ordinary gameplay contexts.
        available = categories["on foot" if name in ON_FOOT_MOD else "cockpit"]
        for action in actions:
            for binding in bindings[action]:
                simultaneous = set(available.get(binding, ()))
                if name in esc_contexts and action == "WheelMenuClose" and binding == escape:
                    simultaneous.discard("data/IngameContext/MenuOpen")  # The higher exclusive context consumes Esc.
                    if name == "PanelCloseContext":
                        simultaneous.difference_update(
                            f"data/MenuWithEditorContext/{action}" for action in ("MenuOpen", "MenuBack", "MenuBackHold")
                        )
                if name == DECK_CONTEXT:
                    simultaneous.update(categories["on foot"].get(binding, ()))
                if binding == v and name != PILOT_WEAPON_CONTEXT:
                    errors.append(f"{name}/{action}: V must only be active in the guarded pilot weapon context.")
                if name == PILOT_WEAPON_CONTEXT:
                    simultaneous = {entry for entry in simultaneous if entry.rsplit("/", 1)[1] not in guarded}
                if (name == "FlightContext" and action == "ThrottleUp" and binding == ("keyboard:KC_LSHIFT",)
                        and THERMAL_GAIN_MODIFIER in simultaneous):
                    # The shared key is only a modifier for CIE's separate wheel input.
                    simultaneous.remove(THERMAL_GAIN_MODIFIER)
                    shared_thermal_modifier = True
                for entry in simultaneous:
                    key = (action, binding)
                    if entry in ALLOWED_STANDARD_COLLISIONS.get(key, ()):
                        allowed_conflicts[key].add(entry)
                    elif entry.startswith("data/"):
                        standard_conflicts[key].add(entry)
                    else:
                        mod_conflicts[key].add(entry)
    errors += [f"{action}: {' + '.join(binding)} → {', '.join(sorted(other))}"
               for (action, binding), other in standard_conflicts.items()]

    print(f"Scanned {scanned} PAKs and compared {len(packages)} input packages, {len(bindings)} actions, {len(CONTEXTS)} contexts.")
    print(", ".join(f"{key}: {reserved[key]}" for key in RESERVED_KEYS))
    print(f"English/Japanese stringtable and menu errors: {len(string_errors)}")
    print(f"Same/coactive contexts: {len(internal)}, unexpected standard game conflicts: {len(standard_conflicts)}, "
          f"duplicate definition GUIDs: {len(duplicates)}")
    # Hold, single click and double click are one stock freelook control on Left Alt.
    accepted = sum(1 if key == HEAD_MOVE else len(entries) for key, entries in allowed_conflicts.items())
    print(f"Accepted stock overlaps: {accepted}")
    for (action, binding), other in sorted(allowed_conflicts.items()):
        print(f"  {action}: {' + '.join(binding)} → {', '.join(sorted(other))}")
    if not args.standard_only:
        mod_conflicts.pop(("ParkingBrake", ("keyboard:KC_N",)), None)
        print(f"Other add-on conflicts (info): {len(mod_conflicts)}")
        for (action, binding), other in mod_conflicts.items():
            print(f"  {action}: {' + '.join(binding)} → {', '.join(sorted(other))}")
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")
    if shared_thermal_modifier:
        print("Left Shift also acts as CIE Thermal's global gain modifier. Gain adjustment uses the wheel.")
    print("V is scoped to pilot weapon selection; the native infantry and vehicle weapon actions take priority.")


if __name__ == "__main__":
    main()

