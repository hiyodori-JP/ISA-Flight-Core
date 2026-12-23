"""Check Flight Core defaults against the local Reforger installation and workspace add-ons."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import zlib

from tools.gen_input import ACTIONS, CONTEXTS, MENU_OUTPUT, OUTPUT, Combo, render_config, render_menu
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
ON_FOOT_MOD = {"LaseContext", "SoflamContext", "LsoMenuContext"}
DECK_CONTEXT = "DeckContext"
PILOT_WEAPON_CONTEXT = "PilotWeaponContext"
PILOT = {"FlightContext", "WingContext", "TwinPanelContext", "SoloViewContext", "CursorContext", PILOT_WEAPON_CONTEXT, DECK_CONTEXT}
OBSERVER = {"ObserverContext", "TwinPanelContext", "SoloViewContext", "CursorContext"}
COCKPIT_STATES = (
    PILOT | {"AirbrakeContext", "ClickableCockpitContext"},
    PILOT | {"LeaveContext", "ClickableCockpitContext"},
    PILOT | {"AirbrakeContext", "KeyboardAircraftContext", "KeyboardPanelContext"},
    PILOT | {"LeaveContext", "KeyboardAircraftContext", "KeyboardPanelContext"},
    OBSERVER | {"LeaveContext", "ClickableCockpitContext"},
    OBSERVER | {"LeaveContext", "KeyboardPanelContext"},
    {DECK_CONTEXT, "LsoMenuContext"},
)
STARTUP_DEFAULTS = {
    "MainPowerOn": ("KC_RSHIFT", "KC_F2"),
    "MainPowerBattery": ("KC_RCONTROL", "KC_F6"),
    "MainPowerOff": ("KC_RCONTROL", "KC_F2"),
    "Engine": ("KC_F4",),
    "EcmToggle": ("KC_6",),
}
# These expose pointer state to scripts and UI. They do not perform a gameplay command.
RAW_MOUSE = {"MouseX", "MouseY", "MouseWheel", "MouseLeft", "MouseMiddle", "MouseRight", "MouseXRel"}
INPUT_REF = re.compile(r'\bInputSource[^\n]*:\s*"(?:\{[0-9A-Fa-f]+\})?([^"]+)"')
COMBO = re.compile(r"^( +)(?:InputSource )?InputSourceCombo [^\n]+\{\n(.*?)^\1\}", re.M | re.S)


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


def unpack_inputs(addons):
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-addons", type=Path, help="Installed game addons directory, including its addons/ Workshop directory")
    parser.add_argument("--vanilla", type=Path, help="Alternative extracted vanilla Configs/System/chimeraInputCommon.conf")
    args = parser.parse_args()
    if not args.game_addons and not args.vanilla:
        parser.error("Specify --game-addons or --vanilla to verify standard defaults.")
    errors = []
    config = OUTPUT.read_text(encoding="utf-8")
    if config != render_config():
        errors.append(f"{OUTPUT} differs from tools/gen_input.py")

    conf_files = [conf for project in PROJECTS for conf in project.rglob("*.conf")
                  if ".git" not in conf.parts and "ISA Flight Core" not in conf.relative_to(project).parts]
    right_alt = [conf for conf in conf_files if re.search(rb"KC_R(?:MENU|ALT)\b", conf.read_bytes())]
    errors.extend(f"Right Alt remains in {conf}" for conf in right_alt)

    bindings = {}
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

    menu = MENU_OUTPUT.read_text(encoding="utf-8")
    if menu != render_menu(menu):
        errors.append(f"{MENU_OUTPUT} differs from tools/gen_input.py")
    menu_actions = Counter(re.findall(r'm_sActionName "(?:ISA_FC_)?(\w+)"', menu))
    menu_actions.pop("separator", None)
    for action in sorted(bindings.keys() | menu_actions.keys()):
        if menu_actions[action] != 1 or action not in bindings:
            errors.append(f"Action must appear once in config and menu: {action}")
    contexts = {name: actions for name, _, _, actions in CONTEXTS}
    for action, keys in STARTUP_DEFAULTS.items():
        expected = signature(f"keyboard:{key}" for key in keys)
        if expected not in bindings.get(action, ()):
            errors.append(f"{action}: expected independent startup binding {' + '.join(keys)}")
    for action in ("Engine", "EcmToggle"):
        if action not in contexts["FlightContext"] or action in contexts["KeyboardAircraftContext"]:
            errors.append(f"{action}: expected the dedicated flight action in both cockpit modes")
    cursor_menu = contexts.pop("CursorMenuContext")
    internal = []
    for name, actions in contexts.items():
        internal += check_duplicates(bindings, actions, name)
    for state in COCKPIT_STATES:
        actions = {action for context in state for action in contexts[context]}
        internal += check_duplicates(bindings, sorted(actions), " + ".join(sorted(state)))
    errors += internal

    if args.game_addons:
        packages, scanned = unpack_inputs(args.game_addons)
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
    _, vanilla = external_actions(packages["data"][INPUT_CONFIG], packages["data"])
    missing = (COCKPIT | ON_FOOT) - vanilla.keys() - {"ISARadioContext", "ISAVONContext", "ACMS_KeysContext"}
    if missing:
        parser.error(f"Missing vanilla contexts: {', '.join(sorted(missing))}.")
    for project in sorted(ROOT.parent.glob("ISA *")):
        if project.name in {"ISA Carrier Ops", "ISA Suzuka"}:
            continue
        conf = project / "Configs/System/chimeraInputCommon.conf"
        if conf.is_file():
            packages[f"workspace/{project.name}"] = {INPUT_CONFIG: conf.read_text(encoding="utf-8-sig")}
    categories = {
        "cockpit": external_inputs(packages, COCKPIT, cursor_menu),
        "on foot": external_inputs(packages, ON_FOOT, (), include_airplane_keys=False),
    }
    v = ("keyboard:KC_V",)
    left_alt = ("keyboard:KC_LMENU",)
    guarded = pilot_weapon_guard()
    infantry_v = {entry.rsplit("/", 1)[1] for entry in categories["on foot"].get(v, ())
                  if entry.startswith("data/CharacterWeaponContext/")}
    if not infantry_v or not infantry_v <= guarded:
        errors.append("V must yield to the standard infantry weapon actions.")
    conflicts = defaultdict(set)
    for name, actions in contexts.items():
        if name == "RearmContext":
            continue  # a modal screen. The flight and rear-seat contexts are paused.
        available = categories["on foot" if name in ON_FOOT_MOD else "cockpit"]
        for action in actions:
            for binding in bindings[action]:
                simultaneous = set(available.get(binding, ()))
                if name == DECK_CONTEXT:
                    simultaneous.update(categories["on foot"].get(binding, ()))
                if binding == v and name != PILOT_WEAPON_CONTEXT:
                    errors.append(f"{name}/{action}: V must only be active in the guarded pilot weapon context.")
                if name == PILOT_WEAPON_CONTEXT:
                    simultaneous = {entry for entry in simultaneous if entry.rsplit("/", 1)[1] not in guarded}
                # A chord only consumes inputs following its first key. Alt can still activate free look.
                if left_alt[0] in binding:
                    simultaneous.update(available.get(left_alt, ()))
                conflicts[(action, binding)].update(simultaneous)
    collisions = {key: other for key, other in conflicts.items() if other}
    errors += [f"{action}: {' + '.join(binding)} → {', '.join(sorted(other))}"
               for (action, binding), other in collisions.items()]

    print(f"Scanned {scanned} PAKs and compared {len(packages)} input packages, {len(bindings)} actions, {len(CONTEXTS)} contexts.")
    print(f"KC_RMENU: {len(right_alt)}, same/coactive contexts: {len(internal)}, standard/installed/workspace conflicts: {len(collisions)}")
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")
    print("V is scoped to pilot weapon selection; the native infantry and vehicle weapon actions take priority.")


if __name__ == "__main__":
    main()

