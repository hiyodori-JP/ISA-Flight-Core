"""Generate the Flight Core input defaults while preserving Enfusion resource IDs.

Run `python -B tools/gen_input.py` after editing ACTIONS or CONTEXTS.
The input config and its resource metadata use the vanilla resource GUID.
"""

from dataclasses import dataclass
from pathlib import Path


OUTPUT = Path(__file__).resolve().parents[1] / "Configs/System/chimeraInputCommon.conf"
MENU_OUTPUT = OUTPUT.with_name("keyBindingMenu.conf")


def key(name):
    return f"keyboard:KC_{name}"


def guid(suffix):
    return f'"{{6C2F1A7E9B{suffix}}}"'


def action_name(name):
    return f"ISA_FC_{name}"


@dataclass(frozen=True)
class Value:
    id: str
    filter_id: str
    input: str
    preset: str
    multiplier: int | None = None

    def render(self, indent):
        filter_type = "Down" if self.preset.endswith("click") else "Value"
        return [
            f"{indent}InputSourceValue {guid(self.id)} {{",
            f'{indent} FilterPreset "{self.preset}"',
            f'{indent} Input "{self.input}"',
            f"{indent} Filter InputFilter{filter_type} {guid(self.filter_id)} {{",
            *([f"{indent}  Multiplier {self.multiplier}"] if self.multiplier is not None else []),
            f"{indent} }}",
            f"{indent}}}",
        ]


@dataclass(frozen=True)
class Combo:
    id: str
    preset: str
    inputs: tuple[Value, ...]

    def render(self, indent):
        return [
            f"{indent}InputSourceCombo {guid(self.id)} {{",
            f'{indent} FilterPreset "{self.preset}"',
            f"{indent} Sources {{",
            *(line for value in self.inputs for line in value.render(indent + "  ")),
            f"{indent} }}",
            f"{indent}}}",
        ]


@dataclass(frozen=True)
class Action:
    name: str
    id: str
    inputs: tuple[Value | Combo, ...]
    analog: bool = False

    def render(self):
        return [
            f"  Action {action_name(self.name)} {{",
            *(["   Type AnalogRelative"] if self.analog else []),
            f"   InputSource InputSourceSum {guid(self.id)} {{",
            "    Sources {",
            *(line for source in self.inputs for line in source.render("     ")),
            "    }", "   }", "  }",
        ]


# Deck interfaces activate these contexts only while their controls are available.
MENU_TOGGLE_ENTRY = ("LsoMenu", "530012", "click")
DECK_KEYS = (
    ("ToggleLsoDisplay", 0x530006, "HOME", 0x530013),
    ("CatapultLaunch", 0x53000C, "RETURN", 0x530014),
)
LSO_KEYS = (
    ("LsoClear", 0x530020, "UP", 0x530038),
    ("LsoHold", 0x530026, "DOWN", 0x530039),
    ("LsoCallBall", 0x53002C, "LEFT", 0x53003A),
    ("LsoWaveOff", 0x530032, "RIGHT", 0x53003B),
)
WHEEL_MENU_ENTRIES = (
    ("WheelMenuUp", "560020", "click"),
    ("WheelMenuDown", "560021", "click"),
    ("WheelMenuExecute", "560022", "click"),
    ("WheelMenuClose", "560023", "click"),
    ("WheelMenuScroll", "560024", "axis"),
)



def key_click(first_id, button, modifier="RCONTROL"):
    combo, modifier_id, modifier_filter, source, source_filter = (
        f"{first_id + offset:06X}" for offset in range(5)
    )
    return Combo(combo, "click", (
        Value(modifier_id, modifier_filter, key(modifier), "pressed"),
        Value(source, source_filter, key(button), "click"),
    ))


def pad_combo(first_id, modifier, button, preset="click", multiplier=None):
    combo, mod, mod_filter, source, source_filter = (
        f"{first_id + offset:06X}" for offset in range(5)
    )
    return Combo(combo, f"gamepad:{preset}", (
        Value(mod, mod_filter, f"gamepad0:thumb_{modifier}", "gamepad:pressed"),
        Value(source, source_filter, f"gamepad0:{button}", f"gamepad:{preset}", multiplier),
    ))


def deck_action(name, first_id, button):
    return Action(name, f"{first_id:06X}", (key_click(first_id + 1, button),))


# Each pair uses separate actions so repeated ON or OFF presses select the same state.
# IDs in each row cover both actions, their sources, and their menu entries.
STATE_KEY_PAIRS = (
    ("FlightContext", "G", "GearDown", "GearUp", 0x590100),
    ("FlightContext", "F", "FlapsExtend", "FlapsRetract", 0x590110),
    ("FlightContext", "C", "CanopyOpen", "CanopyClose", 0x590120),
    ("FlightContext", "H", "HookDown", "HookUp", 0x590130),
    ("FlightContext", "T", "ProbeExtend", "ProbeRetract", 0x590140),
    ("FlightContext", "L", "LandingLightsOn", "LandingLightsOff", 0x590150),
    ("FlightContext", "N", "PositionLightsOn", "PositionLightsOff", 0x590160),
    ("FlightContext", "B", "BeaconOn", "BeaconOff", 0x590170),
    ("FlightContext", "I", "EngineIdle", "EngineStop", 0x590180),
    ("TwinDisplayContext", "P", "DisplayPowerOn", "DisplayPowerOff", 0x590190),
    ("TwinDisplayContext", "R", "AirScopeShow", "AirScopeHide", 0x5901A0),
    ("FlightContext", "U", "OverlayShow", "OverlayHide", 0x5901B0),
    ("ClickableCockpitContext", "K", "CockpitPanelShow", "CockpitPanelHide", 0x5901C0),
    ("SoloViewContext", "O", "SoloRearView", "SoloFrontView", 0x5901D0),
    ("FlightContext", "E", "MasterArmOn", "MasterArmOff", 0x5901E0),
    ("FlightContext", "SEMICOLON", "LaserOn", "LaserOff", 0x5901F0),
    ("FlightContext", "APOSTROPHE", "PodOperate", "PodHold", 0x590200),
    ("FlightContext", "Y", "SnowplowOn", "SnowplowOff", 0x590210),
)
ENGINE_START_ENTRY = ("EngineStart", "590001", "click")


def paired_action(name, first_id, button, modifier):
    # The keyboard combo and menu entry use offsets 1..6. Keep a separate slot for stick bindings.
    stick = first_id + 0x10000
    return Action(name, f"{first_id:06X}", (
        key_click(first_id + 1, button, modifier),
        Value(f"{stick:06X}", f"{stick + 1:06X}", "joystick:placeholder", "joystick:click"),
    ))


# Stable IDs preserve input resource overrides. Give new sources unused IDs.
ACTIONS = (
    Action('PitchUp', '4D8001', (
        Value('4D8002', '4D8003', key('S'), 'pressed'),
        Value('4E0001', '4E0002', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('PitchDown', '4D8006', (
        Value('4D8007', '4D8008', key('W'), 'pressed'),
        Value('4E0003', '4E0004', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('RollLeft', '4D800B', (
        Value('4D800C', '4D800D', key('A'), 'pressed'),
        Value('4E0005', '4E0006', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('RollRight', '4D8010', (
        Value('4D8011', '4D8012', key('D'), 'pressed'),
        Value('4E0007', '4E0008', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('YawLeft', '4D8015', (
        Value('4D8016', '4D8017', key('Q'), 'pressed'),
        Combo('540001', 'gamepad:pressed', (
            Value('540002', '540003', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8018', '4D8019', 'gamepad0:right_thumb_horizontal-', 'gamepad:pressed'),
        )),
        Value('4E0009', '4E000A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('YawRight', '4D801A', (
        Value('4D801B', '4D801C', key('E'), 'pressed'),
        Combo('540004', 'gamepad:pressed', (
            Value('540005', '540006', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D801D', '4D801E', 'gamepad0:right_thumb_horizontal+', 'gamepad:pressed'),
        )),
        Value('4E000B', '4E000C', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('ThrottleUp', '4D801F', (
        Value('4D8020', '4D8021', key('LSHIFT'), 'pressed'),
        Combo('540007', 'gamepad:pressed', (
            Value('540008', '540009', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8022', '4D8023', 'gamepad0:right_trigger', 'gamepad:pressed'),
        )),
        Value('4E000D', '4E000E', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('ThrottleDown', '4D8024', (
        Value('4D8025', '4D8026', key('LCONTROL'), 'pressed'),
        Combo('54000A', 'gamepad:pressed', (
            Value('54000B', '54000C', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8027', '4D8028', 'gamepad0:left_trigger', 'gamepad:pressed'),
        )),
        Value('4E000F', '4E0010', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('PitchAxis', '4D8029', (
        Value('4D802A', '4D802B', 'gamepad0:left_thumb_vertical-', 'gamepad:axis'),
        Value('4D802C', '4D802D', 'gamepad0:left_thumb_vertical+', 'gamepad:axis', -1),
        Value('4E005F', '4E0060', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('RollAxis', '4D802E', (
        Value('4D802F', '4D8030', 'gamepad0:left_thumb_horizontal-', 'gamepad:axis', -1),
        Value('4D8031', '4D8032', 'gamepad0:left_thumb_horizontal+', 'gamepad:axis'),
        Value('4E0061', '4E0062', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('Brake', '4D8033', (
        Value('4D8034', '4D8035', key('B'), 'pressed'),
        Value('4E0011', '4E0012', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('SweepMode', '520601', (
        Combo('520604', 'click', (
            Value('520605', '520606', key('RCONTROL'), 'pressed'),
            Value('520607', '520608', key('END'), 'click'),
        )),
        Value('520602', '520603', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('SweepForward', '52060A', (
        Combo('52060D', 'pressed', (
            Value('52060E', '52060F', key('RCONTROL'), 'pressed'),
            Value('520610', '520611', key('UP'), 'pressed'),
        )),
        Value('52060B', '52060C', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('SweepAft', '520613', (
        Combo('520616', 'pressed', (
            Value('520617', '520618', key('RCONTROL'), 'pressed'),
            Value('520619', '52061A', key('DOWN'), 'pressed'),
        )),
        Value('520614', '520615', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('ApAttitude', '520047', (
        Combo('52004B', 'click', (
            Value('52004C', '52004D', key('RCONTROL'), 'pressed'),
            Value('52004E', '52004F', key('W'), 'click'),
        )),
        Value('520048', '520049', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('ApAltitude', '520055', (
        Combo('520059', 'click', (
            Value('52005A', '52005B', key('RCONTROL'), 'pressed'),
            Value('52005C', '52005D', key('S'), 'click'),
        )),
        Value('520056', '520057', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('ApHeading', '52005E', (
        Combo('520062', 'click', (
            Value('520063', '520064', key('RCONTROL'), 'pressed'),
            Value('520065', '520066', key('D'), 'click'),
        )),
        Value('52005F', '520060', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('ApBank', '520067', (
        Combo('52006B', 'click', (
            Value('52006C', '52006D', key('RCONTROL'), 'pressed'),
            Value('52006E', '52006F', key('Q'), 'click'),
        )),
        Value('520068', '520069', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('ApNavigation', '520070', (
        Combo('520074', 'click', (
            Value('520075', '520076', key('RCONTROL'), 'pressed'),
            Value('520077', '520078', key('V'), 'click'),
        )),
        Value('520071', '520072', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('PitchTrimUp', '5200A1', (
        Combo('5200A5', 'pressed', (
            Value('5200A6', '5200A7', key('RSHIFT'), 'pressed'),
            Value('5200A8', '5200A9', key('DOWN'), 'pressed'),
        )),
        Value('5200A2', '5200A3', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('PitchTrimDown', '5200AA', (
        Combo('5200AE', 'pressed', (
            Value('5200AF', '5200B0', key('RSHIFT'), 'pressed'),
            Value('5200B1', '5200B2', key('UP'), 'pressed'),
        )),
        Value('5200AB', '5200AC', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('RollTrimDown', '5200B3', (
        Combo('5200B7', 'pressed', (
            Value('5200B8', '5200B9', key('RSHIFT'), 'pressed'),
            Value('5200BA', '5200BB', key('LEFT'), 'pressed'),
        )),
        Value('5200B4', '5200B5', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('RollTrimUp', '5200BC', (
        Combo('5200C0', 'pressed', (
            Value('5200C1', '5200C2', key('RSHIFT'), 'pressed'),
            Value('5200C3', '5200C4', key('RIGHT'), 'pressed'),
        )),
        Value('5200BD', '5200BE', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('YawTrimDown', '5200C5', (
        Combo('5200C9', 'pressed', (
            Value('5200CA', '5200CB', key('RSHIFT'), 'pressed'),
            Value('5200CC', '5200CD', key('LBRACKET'), 'pressed'),
        )),
        Value('5200C6', '5200C7', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('YawTrimUp', '5200CE', (
        Combo('5200D2', 'pressed', (
            Value('5200D3', '5200D4', key('RSHIFT'), 'pressed'),
            Value('5200D5', '5200D6', key('RBRACKET'), 'pressed'),
        )),
        Value('5200CF', '5200D0', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('MainPowerOn', '510001', (
        pad_combo(0x570000, 'right', 'right_trigger'),
        Combo('510002', 'click', (
            Value('520904', '520905', key('RSHIFT'), 'pressed'),
            Value('520906', '520907', key('M'), 'click'),
        )),
        Value('510004', '510005', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('MainPowerOff', '510007', (
        pad_combo(0x570005, 'right', 'left_trigger'),
        Combo('510008', 'click', (
            Value('520909', '52090A', key('RCONTROL'), 'pressed'),
            Value('52090B', '52090C', key('M'), 'click'),
        )),
        Value('51000A', '51000B', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('DisplayDim', '510013', (
        Combo('530201', 'click', (
            Value('530301', '530401', key('RCONTROL'), 'pressed'),
            Value('510014', '510015', key('5'), 'click'),
        )),
        Value('510016', '510017', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('DisplayBright', '510019', (
        Combo('530202', 'click', (
            Value('530302', '530402', key('RSHIFT'), 'pressed'),
            Value('51001A', '51001B', key('5'), 'click'),
        )),
        Value('51001C', '51001D', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('ScopeDown', '510025', (
        Value('510026', '510027', key('MINUS'), 'click'),
        Value('510028', '510029', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('ScopeUp', '51002B', (
        Value('51002C', '51002D', key('EQUALS'), 'click'),
        Value('51002E', '51002F', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Engine', '4D8036', (
        pad_combo(0x57000A, 'right', 'x'),
        Value('4E002D', '4E002E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('EngineStart', '590000', (
        Value('520915', '520916', key('F4'), 'click'),
        Value('5A0000', '5A0001', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Gear', '4D8039', (
        pad_combo(0x57000F, 'right', 'shoulder_right'),
        Value('4E002F', '4E0030', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Flaps', '4D803C', (
        pad_combo(0x570014, 'right', 'y'),
        Value('4E0031', '4E0032', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Leave', '4F0A10', (
        Combo('4F0A11', 'pressed', (
            Value('52092C', '52092D', key('RCONTROL'), 'pressed'),
            Value('52092E', '52092F', key('X'), 'pressed'),
        )),
        Combo('54000D', 'gamepad:pressed', (
            Value('54000E', '54000F', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4F0A13', '4F0A14', 'gamepad0:menu', 'gamepad:pressed'),
        )),
    )),
    Action('Airbrake', '4D803F', (
        Value('4D8E20', '4D8E21', 'gamepad0:y', 'gamepad:click'),
        Value('4D8040', '4D8041', key('X'), 'click'),
        Value('4E0033', '4E0034', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('ParkingBrake', '4D8042', (
        pad_combo(0x570019, 'right', 'b'),
        Value('4D8043', '4D8044', key('N'), 'click'),
        Value('4E0035', '4E0036', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Hud', '4D8045', (
        pad_combo(0x57001E, 'right', 'view'),
        Value('4E0037', '4E0038', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('HudOpacity', '530206', (
        Combo('530306', 'click', (
            Value('530406', '530506', key('RSHIFT'), 'pressed'),
            Value('530606', '530706', key('DELETE'), 'click'),
        )),
        Value('530806', '530906', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Cursor', '4D8F01', (
        Value('4D8F02', '4D8F03', 'mouse:button2', 'click'),
        Value('4E0039', '4E003A', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('LookRight', '4DA100', (
        Value('4DA101', '4DA102', 'mouse:x_rel+', 'axis'),
    ), analog=True),
    Action('LookLeft', '4DA104', (
        Value('4DA105', '4DA106', 'mouse:x_rel-', 'axis'),
    ), analog=True),
    Action('LookUp', '4DA108', (
        Value('4DA109', '4DA10A', 'mouse:y_rel-', 'axis'),
    ), analog=True),
    Action('LookDown', '4DA10C', (
        Value('4DA10D', '4DA10E', 'mouse:y_rel+', 'axis'),
    ), analog=True),
    Action('Click', '4D8F06', (
        Value('4D8F07', '4D8F08', 'mouse:button0', 'pressed'),
        Value('4D8E00', '4D8E01', 'gamepad0:a', 'gamepad:pressed'),
    )),
    Action('Hold', '4DA200', (
        Value('4DA201', '4DA202', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('Wheel', '4D8F0C', (
        Combo('540400', 'axis', (
            Value('540401', '540402', key('RCONTROL'), 'pressed'),
            Value('4D8F0D', '4D8F0E', 'mouse:wheel', 'axis', 1),
        )),
    ), analog=True),
    Action('Trigger', '4D8048', (
        Combo('540013', 'gamepad:pressed', (
            Value('540014', '540015', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8E04', '4D8E05', 'gamepad0:thumb_right', 'gamepad:pressed'),
        )),
        Value('4E0013', '4E0014', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('KeyboardTrigger', '550000', (
        Combo('550020', 'pressed', (
            Value('550021', '550022', key('RCONTROL'), 'pressed'),
            Value('550001', '550002', key('SPACE'), 'pressed'),
        )),
    )),
    Action('KeyboardPanel', '550003', (
        pad_combo(0x570028, 'right', 'a'),
    )),
    Action('PanelPrevious', '550009', (
        pad_combo(0x57002D, 'right', 'pad_up'),
        Combo('550023', 'click', (
            Value('550024', '550025', key('RSHIFT'), 'pressed'),
            Value('55000A', '55000B', key('PRIOR'), 'click'),
        )),
    )),
    Action('PanelNext', '55000C', (
        pad_combo(0x570032, 'right', 'pad_down'),
        Combo('550026', 'click', (
            Value('550027', '550028', key('RSHIFT'), 'pressed'),
            Value('55000D', '55000E', key('NEXT'), 'click'),
        )),
    )),
    Action('PanelDecrease', '55000F', (
        pad_combo(0x570037, 'right', 'pad_left'),
        Combo('550029', 'click', (
            Value('55002A', '55002B', key('RCONTROL'), 'pressed'),
            Value('550010', '550011', key('NEXT'), 'click'),
        )),
    )),
    Action('PanelIncrease', '550012', (
        pad_combo(0x57003C, 'right', 'pad_right', 'pressed'),
        Combo('55002C', 'pressed', (
            Value('55002D', '55002E', key('RCONTROL'), 'pressed'),
            Value('550013', '550014', key('PRIOR'), 'pressed'),
        )),
    )),
    Action('Release', '4D804B', (
        Combo('580006', 'pressed', (
            Value('580007', '580008', key('RSHIFT'), 'pressed'),
            Value('4D804C', '4D804D', key('V'), 'pressed'),
        )),
        Combo('540016', 'gamepad:pressed', (
            Value('540017', '540018', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8E06', '4D8E07', 'gamepad0:x', 'gamepad:pressed'),
        )),
        Value('4E0015', '4E0016', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('MasterAA', '4D804E', (
        key_click(0x550100, "A", "RSHIFT"),
        Value('4E003B', '4E003C', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('MasterAG', '4D8051', (
        key_click(0x550105, "S", "RSHIFT"),
        Value('4E003D', '4E003E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Dogfight', '4D8054', (
        key_click(0x55010A, "D", "RSHIFT"),
        Value('4E003F', '4E0040', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('MissileOverride', '4D8057', (
        key_click(0x55010F, "W", "RSHIFT"),
        Value('4E0041', '4E0042', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('IdleCutoff', '4C8100', (
        pad_combo(0x570023, 'left', 'view', 'pressed'),
        Value('4C8103', '4C8104', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('EcmToggle', '530101', (
        Value('530102', '530103', key('6'), 'click'),
        Value('530104', '530105', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('CmsAft', '4C8106', (
        Value('4C8109', '4C810A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('CmsRight', '4C810B', (
        Value('4C810E', '4C810F', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('Decoys', '4D805D', (
        Value('4D805E', '4D805F', key('F1'), 'pressed'),
        Value('4E0017', '4E0018', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('WeaponStep', '4D8060', (
        Value('4D8061', '4D8062', key('V'), 'click'),
        Value('4E0045', '4E0046', 'joystick:placeholder', 'joystick:click'),
        Value('540019', '54001A', 'mouse:button3', 'click'),
    )),
    Action('SubMode', '4D8063', (
        key_click(0x550114, "Q", "RSHIFT"),
        Value('4E0047', '4E0048', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('CursorUp', '4D8066', (
        Value('4D8067', '4D8068', key('UP'), 'pressed'),
        Value('4E0019', '4E001A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('CursorDown', '4D8069', (
        Value('4D806A', '4D806B', key('DOWN'), 'pressed'),
        Value('4E001B', '4E001C', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('CursorLeft', '4D806C', (
        Value('4D806D', '4D806E', key('LEFT'), 'pressed'),
        Value('4E001D', '4E001E', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('CursorRight', '4D806F', (
        Value('4D8070', '4D8071', key('RIGHT'), 'pressed'),
        Value('4E001F', '4E0020', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('Designate', '4D8072', (
        pad_combo(0x570046, 'left', 'pad_up'),
        Value('4D8073', '4D8074', key('I'), 'click'),
        Value('4E0049', '4E004A', 'joystick:placeholder', 'joystick:click'),
        Value('54001E', '54001F', 'mouse:button4', 'click'),
        Combo('540022', 'gamepad:click', (
            Value('540023', '540024', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('540020', '540021', 'gamepad0:shoulder_right', 'gamepad:click'),
        )),
    )),
    Action('Reject', '4D8075', (
        pad_combo(0x57004B, 'left', 'pad_down'),
        Value('4D8076', '4D8077', key('O'), 'click'),
        Value('4E004B', '4E004C', 'joystick:placeholder', 'joystick:click'),
        Combo('540027', 'gamepad:click', (
            Value('540028', '540029', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('540025', '540026', 'gamepad0:shoulder_left', 'gamepad:click'),
        )),
    )),
    Action('TargetStep', '4D8078', (
        pad_combo(0x570055, 'left', 'pad_right', 'pressed'),
        Combo('580009', 'pressed', (
            Value('58000A', '58000B', key('RSHIFT'), 'pressed'),
            Value('4D8079', '4D807A', key('RETURN'), 'pressed'),
        )),
        Value('4E0021', '4E0022', 'joystick:placeholder', 'joystick:pressed'),
        Combo('540411', 'gamepad:pressed', (
            Value('540412', '540413', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('540414', '540415', 'gamepad0:right_thumb_vertical-', 'gamepad:pressed'),
        )),
    )),
    Action('RadarMode', '4D807B', (
        Value('4D807C', '4D807D', key('R'), 'click'),
        Value('4E004D', '4E004E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Azimuth', '4D807E', (
        Combo('540408', 'click', (
            Value('540409', '54040A', key('RCONTROL'), 'pressed'),
            Value('4D807F', '4D8080', key('LBRACKET'), 'click'),
        )),
        Value('4E004F', '4E0050', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Bars', '4D8081', (
        Combo('54040B', 'click', (
            Value('54040C', '54040D', key('RCONTROL'), 'pressed'),
            Value('4D8082', '4D8083', key('RBRACKET'), 'click'),
        )),
        Value('4E0051', '4E0052', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('AntennaUp', '4D8084', (
        Value('4D8085', '4D8086', key('RBRACKET'), 'pressed'),
        Value('4E0023', '4E0024', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('AntennaDown', '4D8087', (
        Value('4D8088', '4D8089', key('LBRACKET'), 'pressed'),
        Value('4E0025', '4E0026', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('Rearm', '4D808A', (
        pad_combo(0x570041, 'left', 'y'),
        Combo('58000C', 'click', (
            Value('58000D', '58000E', key('RSHIFT'), 'pressed'),
            Value('4D808B', '4D808C', key('INSERT'), 'click'),
        )),
        Value('4E0053', '4E0054', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('UiPick', '4D808D', (
        Value('4D808E', '4D808F', 'mouse:button0', 'pressed'),
        Value('4D8E08', '4D8E09', 'gamepad0:a', 'gamepad:pressed'),
    )),
    Action('SoflamZoom', '4D6C20', (
        Combo('54040E', 'axis', (
            Value('54040F', '540410', key('RCONTROL'), 'pressed'),
            Value('4D6C21', '4D6C22', 'mouse:wheel', 'axis'),
        )),
    )),
    Action('Soflam', '4D6C10', (
        Combo('540416', 'gamepad:pressed', (
            Value('540417', '540418', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D6C13', '4D6C14', 'gamepad0:right_trigger', 'gamepad:pressed'),
        )),
        Value('4E002B', '4E002C', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('Soi', '4D8093', (
        pad_combo(0x570050, 'left', 'pad_left'),
        key_click(0x550119, "TAB", "RSHIFT"),
        Value('4E0055', '4E0056', 'joystick:placeholder', 'joystick:click'),
        Combo('54002F', 'gamepad:click', (
            Value('540030', '540031', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('54002D', '54002E', 'gamepad0:right_thumb_vertical+', 'gamepad:click'),
        )),
    )),
    Action('HeadMove', '4D8F13', (
        Value('4D8F14', '4D8F15', key('LMENU'), 'pressed'),
        Value('4E0029', '4E002A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('HeadReset', '4D8F19', (
        Combo('58000F', 'click', (
            Value('580010', '580011', key('RSHIFT'), 'pressed'),
            Value('4D8F1A', '4D8F1B', key('HOME'), 'click'),
        )),
        Value('4E005B', '4E005C', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('PadMod', '4D8E0A', (
        Value('4D8E0B', '4D8E0C', 'gamepad0:thumb_left', 'gamepad:pressed'),
    )),
    Action('PadUp', '4D8E0D', (
        Combo('54003B', 'gamepad:pressed', (
            Value('54003C', '54003D', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8E0E', '4D8E0F', 'gamepad0:pad_up', 'gamepad:pressed'),
        )),
    )),
    Action('PadDown', '4D8E10', (
        Combo('54003E', 'gamepad:pressed', (
            Value('54003F', '540040', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8E11', '4D8E12', 'gamepad0:pad_down', 'gamepad:pressed'),
        )),
    )),
    Action('PadLeft', '4D8E13', (
        Combo('540041', 'gamepad:pressed', (
            Value('540042', '540043', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8E14', '4D8E15', 'gamepad0:pad_left', 'gamepad:pressed'),
        )),
    )),
    Action('PadRight', '4D8E16', (
        Combo('540044', 'gamepad:pressed', (
            Value('540045', '540046', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8E17', '4D8E18', 'gamepad0:pad_right', 'gamepad:pressed'),
        )),
    )),
    Action('PadA', '4D8E19', (
        Combo('540047', 'gamepad:pressed', (
            Value('540048', '540049', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8E1A', '4D8E1B', 'gamepad0:a', 'gamepad:pressed'),
        )),
    )),
    Action('PadB', '4D8E1C', (
        Value('4D8E1D', '4D8E1E', 'joystick:placeholder', 'joystick:pressed'),
        Combo('54004C', 'gamepad:pressed', (
            Value('54004D', '54004E', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('54004A', '54004B', 'gamepad0:b', 'gamepad:pressed'),
        )),
    )),
    Action('YawAxis', '4E0063', (
        Value('4E0064', '4E0065', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('ThrottleAxis', '4E0066', (
        Value('4E0067', '4E0068', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('BrakeAxis', '4E0069', (
        Value('4E006A', '4E006B', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('BrakeLeft', '4FB601', (
        Value('4FB602', '4FB603', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('BrakeLeftAxis', '4FB605', (
        Value('4FB606', '4FB607', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('BrakeRight', '4FB609', (
        Value('4FB60A', '4FB60B', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('BrakeRightAxis', '4FB60D', (
        Value('4FB60E', '4FB60F', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('CursorAxisX', '4E006C', (
        pad_combo(0x57005F, 'right', 'right_thumb_horizontal+', 'axis'),
        pad_combo(0x57005A, 'right', 'right_thumb_horizontal-', 'axis', -1),
        Value('4E006D', '4E006E', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('CursorAxisY', '4E006F', (
        pad_combo(0x570069, 'right', 'right_thumb_vertical+', 'axis', -1),
        pad_combo(0x570064, 'right', 'right_thumb_vertical-', 'axis'),
        Value('4E0070', '4E0071', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('WingFold', '4E0B01', (
        Value('4E0B02', '4E0B03', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('EngineLeft', '4F0004', (
        Value('4F0005', '4F0006', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('GeneratorLeft', '520501', (
        Value('520502', '520503', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('FuelFeedLeft', '520505', (
        Value('520506', '520507', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('GeneratorRight', '520509', (
        Value('52050A', '52050B', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('FuelFeedRight', '52050D', (
        Value('52050E', '52050F', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('EngineRight', '4F0008', (
        Value('4F0009', '4F000A', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('ThrottleLeftUp', '4FA901', (
        Value('4FA902', '4FA903', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('ThrottleLeftDown', '4FA905', (
        Value('4FA906', '4FA907', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('ThrottleLeftAxis', '4FA909', (
        Value('4FA90A', '4FA90B', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('ThrottleRightUp', '4FA90D', (
        Value('4FA90E', '4FA90F', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('ThrottleRightDown', '4FA911', (
        Value('4FA912', '4FA913', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('ThrottleRightAxis', '4FA915', (
        Value('4FA916', '4FA917', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('LimitLeftUp', '4F000C', (
        Value('4F000D', '4F000E', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('LimitLeftDown', '4F0010', (
        Value('4F0011', '4F0012', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('LimitRightUp', '4F0014', (
        Value('4F0015', '4F0016', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('LimitRightDown', '4F0018', (
        Value('4F0019', '4F001A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('ApOff', '4F001C', (
        Combo('520050', 'click', (
            Value('520051', '520052', key('RCONTROL'), 'pressed'),
            Value('520053', '520054', key('A'), 'click'),
        )),
        Value('4F001D', '4F001E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('HudBrightnessUp', '4F0454', (
        Combo('520029', 'pressed', (
            Value('52002A', '52002B', key('RSHIFT'), 'pressed'),
            Value('52002C', '52002D', key('8'), 'pressed'),
        )),
        Value('4F0455', '4F0456', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('HudBrightnessDown', '4F0458', (
        Combo('520024', 'pressed', (
            Value('520025', '520026', key('RCONTROL'), 'pressed'),
            Value('520027', '520028', key('8'), 'pressed'),
        )),
        Value('4F0459', '4F045A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('HudDayUp', '4F045C', (
        Combo('52003D', 'pressed', (
            Value('52003E', '52003F', key('RSHIFT'), 'pressed'),
            Value('520040', '520041', key('J'), 'pressed'),
        )),
        Value('4F045D', '4F045E', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('HudDayDown', '4F0460', (
        Combo('520038', 'pressed', (
            Value('520039', '52003A', key('RCONTROL'), 'pressed'),
            Value('52003B', '52003C', key('J'), 'pressed'),
        )),
        Value('4F0461', '4F0462', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('IndicatorLight', '4F0448', (
        Value('4F0449', '4F044A', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('IndexerLightUp', '4F044C', (
        Value('4F044D', '4F044E', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('IndexerLightDown', '4F0450', (
        Value('4F0451', '4F0452', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('CockpitLightUp', '4F0440', (
        Combo('520033', 'pressed', (
            Value('520034', '520035', key('RSHIFT'), 'pressed'),
            Value('520036', '520037', key('9'), 'pressed'),
        )),
        Value('4F0441', '4F0442', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('CockpitLightDown', '4F0444', (
        Combo('52002E', 'pressed', (
            Value('52002F', '520030', key('RCONTROL'), 'pressed'),
            Value('520031', '520032', key('9'), 'pressed'),
        )),
        Value('4F0445', '4F0446', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('BaroUp', '4F0024', (
        Combo('520006', 'pressed', (
            Value('520007', '520008', key('RSHIFT'), 'pressed'),
            Value('520009', '52000A', key('COMMA'), 'pressed'),
        )),
        Value('4F0025', '4F0026', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('BaroDown', '4F0028', (
        Combo('520001', 'pressed', (
            Value('520002', '520003', key('RCONTROL'), 'pressed'),
            Value('520004', '520005', key('COMMA'), 'pressed'),
        )),
        Value('4F0029', '4F002A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('HeadingUp', '4F002C', (
        Combo('520010', 'pressed', (
            Value('520011', '520012', key('RSHIFT'), 'pressed'),
            Value('520013', '520014', key('PERIOD'), 'pressed'),
        )),
        Value('4F002D', '4F002E', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('HeadingDown', '4F0030', (
        Combo('52000B', 'pressed', (
            Value('52000C', '52000D', key('RCONTROL'), 'pressed'),
            Value('52000E', '52000F', key('PERIOD'), 'pressed'),
        )),
        Value('4F0031', '4F0032', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('CourseUp', '4F0034', (
        Combo('52001A', 'pressed', (
            Value('52001B', '52001C', key('RSHIFT'), 'pressed'),
            Value('52001D', '52001E', key('EQUALS'), 'pressed'),
        )),
        Value('4F0035', '4F0036', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('CourseDown', '4F0038', (
        Combo('520015', 'pressed', (
            Value('520016', '520017', key('RCONTROL'), 'pressed'),
            Value('520018', '520019', key('EQUALS'), 'pressed'),
        )),
        Value('4F0039', '4F003A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('StandbyCage', '4F0040', (
        Combo('52001F', 'click', (
            Value('520020', '520021', key('RCONTROL'), 'pressed'),
            Value('520022', '520023', key('BACK'), 'click'),
        )),
        Value('4F0041', '4F0042', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('StandbyTrimUp', '4F0044', (
        Combo('52007E', 'pressed', (
            Value('52007F', '520080', key('RSHIFT'), 'pressed'),
            Value('520081', '520082', key('MINUS'), 'pressed'),
        )),
        Value('4F0045', '4F0046', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('StandbyTrimDown', '4F0048', (
        Combo('520079', 'pressed', (
            Value('52007A', '52007B', key('RCONTROL'), 'pressed'),
            Value('52007C', '52007D', key('MINUS'), 'pressed'),
        )),
        Value('4F0049', '4F004A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('CautionAck', '4F0300', (
        Combo('520083', 'click', (
            Value('520084', '520085', key('RSHIFT'), 'pressed'),
            Value('520086', '520087', key('BACK'), 'click'),
        )),
        Value('4F0301', '4F0302', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('LampTest', '4F0304', (
        Value('4F0305', '4F0306', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('MarkPoint', '4F004C', (
        Combo('520088', 'click', (
            Value('520089', '52008A', key('RCONTROL'), 'pressed'),
            Value('52008B', '52008C', key('INSERT'), 'click'),
        )),
        Value('4F004D', '4F004E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('KeypadBrightnessUp', '4F0050', (
        Combo('520109', 'pressed', (
            Value('52010A', '52010B', key('RSHIFT'), 'pressed'),
            Value('52010C', '52010D', key('7'), 'pressed'),
        )),
        Value('4F0051', '4F0052', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('KeypadBrightnessDown', '4F0054', (
        Combo('520104', 'pressed', (
            Value('520105', '520106', key('RCONTROL'), 'pressed'),
            Value('520107', '520108', key('7'), 'pressed'),
        )),
        Value('4F0055', '4F0056', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('PanelNav', '4F0058', (
        Combo('52008D', 'click', (
            Value('52008E', '52008F', key('RCONTROL'), 'pressed'),
            Value('520090', '520091', key('RIGHT'), 'click'),
        )),
        Value('4F0059', '4F005A', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('PanelInst', '4F005C', (
        Combo('520092', 'click', (
            Value('520093', '520094', key('RCONTROL'), 'pressed'),
            Value('520095', '520096', key('LEFT'), 'click'),
        )),
        Value('4F005D', '4F005E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('PanelBrightnessUp', '4F0064', (
        Value('4F0065', '4F0066', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('PanelBrightnessDown', '4F0068', (
        Value('4F0069', '4F006A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('PanelContrastUp', '4F006C', (
        Combo('52009C', 'pressed', (
            Value('52009D', '52009E', key('RSHIFT'), 'pressed'),
            Value('52009F', '5200A0', key('0'), 'pressed'),
        )),
        Value('4F006D', '4F006E', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('PanelContrastDown', '4F0070', (
        Combo('520097', 'pressed', (
            Value('520098', '520099', key('RCONTROL'), 'pressed'),
            Value('52009A', '52009B', key('0'), 'pressed'),
        )),
        Value('4F0071', '4F0072', 'joystick:placeholder', 'joystick:pressed'),
    )),
    *(action for _, button, on, off, first_id in STATE_KEY_PAIRS for action in (
        paired_action(on, first_id, button, "RSHIFT"),
        paired_action(off, first_id + 8, button, "RCONTROL"),
    )),
    Action('LsoMenu', '530000', (
        Value('530015', '530016', key('Z'), 'click'),
    )),
    *(deck_action(name, first_id, button) for name, first_id, button, _ in DECK_KEYS + LSO_KEYS),
    Action('WheelMenuUp', '560000', (
        Value('560001', '560002', key('UP'), 'click'),
        Value('560003', '560004', 'gamepad0:pad_up', 'gamepad:click'),
    )),
    Action('WheelMenuDown', '560005', (
        Value('560006', '560007', key('DOWN'), 'click'),
        Value('560008', '560009', 'gamepad0:pad_down', 'gamepad:click'),
    )),
    Action('WheelMenuExecute', '56000A', (
        Value('56000B', '56000C', key('RETURN'), 'click'),
        Value('56000D', '56000E', 'gamepad0:x', 'gamepad:click'),
    )),
    Action('WheelMenuClose', '56000F', (
        Value('560010', '560011', key('ESCAPE'), 'click'),
    )),
    Action('WheelMenuScroll', '560012', (
        Value('560013', '560014', 'mouse:wheel', 'axis'),
    ), analog=True),
)

# Context name, priority, flags, and action names in registration order.
CONTEXTS = (
    ('FlightContext', 100, 2, (
        'LookRight', 'LookLeft', 'LookUp', 'LookDown', 'PitchUp',
        'PitchDown', 'RollLeft', 'RollRight', 'YawLeft', 'YawRight',
        'ThrottleUp', 'ThrottleDown', 'PitchAxis', 'RollAxis', 'Brake',
        'Engine', 'EngineStart', 'Gear', 'Flaps', 'ParkingBrake', 'Hud', 'HudOpacity', 'LsoMenu',
        'Click', 'Trigger', 'Release', 'MasterAA', 'MasterAG',
        'Dogfight', 'MissileOverride', 'Decoys', 'IdleCutoff',
        'EcmToggle', 'CmsAft', 'CmsRight', 'SubMode',
        'CursorUp', 'CursorDown', 'CursorLeft', 'CursorRight', 'Designate',
        'Reject', 'TargetStep', 'RadarMode', 'ScopeDown', 'ScopeUp', 'Azimuth', 'Bars',
        'AntennaUp', 'AntennaDown', 'Rearm', 'Soi',
        'WingFold', 'EngineLeft',
        'EngineRight', 'ThrottleLeftUp', 'ThrottleLeftDown', 'ThrottleLeftAxis', 'ThrottleRightUp',
        'ThrottleRightDown', 'ThrottleRightAxis', 'LimitLeftUp', 'LimitLeftDown', 'LimitRightUp',
        'LimitRightDown', 'ApOff', 'HudBrightnessUp', 'HudBrightnessDown',
        'HudDayUp', 'HudDayDown', 'IndicatorLight', 'IndexerLightUp', 'IndexerLightDown',
        'CockpitLightUp', 'CockpitLightDown', 'BaroUp', 'BaroDown', 'HeadingUp',
        'HeadingDown', 'CourseUp', 'CourseDown', 'StandbyCage',
        'StandbyTrimUp', 'StandbyTrimDown', 'CautionAck', 'LampTest', 'MarkPoint',
        'KeypadBrightnessUp', 'KeypadBrightnessDown', 'PanelNav', 'PanelInst',
        'PanelBrightnessUp', 'PanelBrightnessDown', 'PanelContrastUp', 'PanelContrastDown', 'HeadMove',
        'HeadReset', 'PadMod', 'PadA', 'PadB', 'YawAxis', 'ThrottleAxis',
        'BrakeAxis', 'BrakeLeft', 'BrakeLeftAxis', 'BrakeRight', 'BrakeRightAxis',
        'CursorAxisX', 'CursorAxisY',
    )),
    ('PilotWeaponContext', 100, 2, ('WeaponStep',)),
    ('ClickableCockpitContext', 100, 2, ('Cursor',)),
    ('MainPowerContext', 100, 2, ('MainPowerOn', 'MainPowerOff')),
    ('KeyboardAircraftContext', 100, 2, ('KeyboardTrigger',)),
    ('KeyboardPanelContext', 105, 2, ('CockpitPanelShow', 'CockpitPanelHide', 'KeyboardPanel', 'PanelPrevious', 'PanelNext', 'PanelDecrease', 'PanelIncrease')),
    ('WingContext', 105, 2, (
        'SweepMode', 'SweepForward', 'SweepAft',
    )),
    ('TwinPanelContext', 100, 2, (
        'ApAttitude', 'ApAltitude', 'ApHeading', 'ApBank', 'ApNavigation',
        'PitchTrimUp', 'PitchTrimDown', 'RollTrimDown', 'RollTrimUp', 'YawTrimDown',
        'YawTrimUp',
        'GeneratorLeft', 'FuelFeedLeft', 'GeneratorRight', 'FuelFeedRight',
    )),
    ('TwinDisplayContext', 100, 2, (
        'DisplayDim', 'DisplayBright',
    )),
    ('SoloViewContext', 100, 2, ()),
    ('ObserverContext', 100, 2, (
        'LookRight', 'LookLeft', 'LookUp', 'LookDown', 'HeadMove',
        'HeadReset', 'BaroUp', 'BaroDown', 'HeadingUp', 'HeadingDown',
        'CourseUp', 'CourseDown', 'CockpitLightUp', 'CockpitLightDown',
        'StandbyCage', 'CautionAck', 'LampTest', 'MarkPoint', 'KeypadBrightnessUp',
        'KeypadBrightnessDown', 'CursorUp', 'CursorDown', 'CursorLeft', 'CursorRight',
        'Designate', 'Reject', 'TargetStep', 'RadarMode', 'ScopeDown', 'ScopeUp', 'Azimuth',
        'Bars', 'AntennaUp', 'AntennaDown', 'Click',
    )),
    ('LeaveContext', 115, 2, (
        'Leave',
    )),
    ('AirbrakeContext', 99, 2, (
        'Airbrake',
    )),
    ('CursorContext', 110, 2, (
        'Hold', 'Wheel',
    )),
    ('FreelookMouseContext', 120, 2, ('LookRight', 'LookLeft', 'LookUp', 'LookDown')),
    ('CursorMenuContext', 50, 4, (
        'MenuBack', 'MenuBackHold', 'MenuOpen', 'MenuOpenWB', 'MenuBackWB', 'EditorToggle', 'ChatToggle',
    )),
    # Overlay (2) keeps lower contexts active. Exclusive (8) consumes only the bound sources.
    ('PanelCloseContext', 106, 10, ('WheelMenuClose',)),
    ('MenuBackContext', 120, 10, ('MenuBack',)),
    ('RearmContext', 100, None, (
        'UiPick', 'PadUp', 'PadDown', 'PadLeft', 'PadRight',
    )),
    ('LaseContext', 20, 2, (
        'Soflam', 'LaserOn', 'LaserOff',
    )),
    ('SoflamContext', 21, 2, (
        'SoflamZoom',
    )),
    ('DeckContext', 110, 2, ('LsoMenu', *(item[0] for item in DECK_KEYS))),
    ('LsoMenuContext', 110, 10, ('WheelMenuClose', *(item[0] for item in LSO_KEYS))),
    # Modal, above GlobalContext (10000) and the standard Esc handlers in IngameContext and MenuContext.
    ('WheelMenuContext', 10001, 0, ('LsoMenu', *(item[0] for item in WHEEL_MENU_ENTRIES))),
)


CONTEXTS = tuple(
    (name, priority, flags, refs + tuple(
        action for context, _, on, off, _ in STATE_KEY_PAIRS if context == name for action in (on, off)
    ))
    for name, priority, flags, refs in CONTEXTS
)


def render_config():
    lines = ["ActionManager {", " Actions {"]
    for action in ACTIONS:
        lines.extend(action.render())
    lines.extend((" }", " Contexts {"))
    for name, priority, flags, refs in CONTEXTS:
        lines.extend((f"  ActionContext {action_name(name)} {{", f"   Priority {priority}"))
        if flags is not None:
            lines.append(f"   Flags {flags}")
        lines.append("   ActionRefs {")
        vanilla_refs = name in {"CursorMenuContext", "MenuBackContext"}
        lines.extend(f'    "{action if vanilla_refs else action_name(action)}"' for action in refs)
        lines.extend(("   }", "  }"))
    return "\n".join((*lines, " }", "}", ""))


def render_menu_entries(entries):
    lines = []
    for name, entry_id, preset in entries:
        lines.extend((
            f"    SCR_KeyBindingEntry {guid(entry_id)} {{",
            f'     m_sActionName "{action_name(name)}"',
            f'     m_sDisplayName "#ISA_FC_Input_{name}"',
            f'     m_sPreset "{preset}"',
        ))
        if preset == "pressed" or (preset == "axis" and name != "WheelMenuScroll"):
            lines.append("     m_ePrefixType CONTINUOUS")
        lines.append("    }")
    return "\n".join((*lines, ""))


# Keep menu placement independent of context registration order.
def render_menu():
    pairs = {
        on: ((on, f"{base + 6:06X}", "click"), (off, f"{base + 14:06X}", "click"))
        for _, _, on, off, base in STATE_KEY_PAIRS
    }
    sections = (
        ("FLIGHT_CONTROLS", "4D9001", (
            ("PitchDown", "4D9002", "pressed"),
            ("PitchUp", "4D9003", "pressed"),
            ("RollLeft", "4D9004", "pressed"),
            ("RollRight", "4D9005", "pressed"),
            ("YawLeft", "4D9006", "pressed"),
            ("YawRight", "4D9007", "pressed"),
            ("ThrottleUp", "4D9008", "pressed"),
            ("ThrottleDown", "4D9009", "pressed"),
            ("Brake", "4D900A", "pressed"),
            ("ParkingBrake", "4D900B", "click"),
            ("Leave", "4F0A15", "pressed"),
            ("Airbrake", "4D900C", "click"),
            ENGINE_START_ENTRY,
            *pairs["EngineIdle"],
            *pairs["GearDown"],
            *pairs["FlapsExtend"],
            *pairs["CanopyOpen"],
        )),
        ("TWIN_ENGINE_POWER_AND_DISPLAYS", "540580", (
            ("MainPowerOn", "510006", "click"),
            ("MainPowerOff", "51000C", "click"),
            *pairs["DisplayPowerOn"],
            ("DisplayBright", "51001E", "click"),
            ("DisplayDim", "510018", "click"),
        )),
        ("AIRCRAFT_SYSTEMS", "4F0193", (
            ("SweepMode", "520609", "click"),
            ("SweepForward", "520612", "pressed"),
            ("SweepAft", "52061B", "pressed"),
            ("ApOff", "4F001F", "click"),
            ("ApAttitude", "52004A", "click"),
            ("ApAltitude", "520058", "click"),
            ("ApHeading", "520061", "click"),
            ("ApBank", "52006A", "click"),
            ("ApNavigation", "520073", "click"),
            ("PitchTrimUp", "5200A4", "pressed"),
            ("PitchTrimDown", "5200AD", "pressed"),
            ("RollTrimDown", "5200B6", "pressed"),
            ("RollTrimUp", "5200BF", "pressed"),
            ("YawTrimDown", "5200C8", "pressed"),
            ("YawTrimUp", "5200D1", "pressed"),
            *pairs["LandingLightsOn"],
            *pairs["BeaconOn"],
            *pairs["PositionLightsOn"],
            *pairs["HookDown"],
            *pairs["ProbeExtend"],
            ("WingFold", "4D90F1", "click"),
            ("EngineLeft", "4F0007", "click"),
            ("EngineRight", "4F000B", "click"),
            ("GeneratorLeft", "520504", "click"),
            ("GeneratorRight", "52050C", "click"),
            ("FuelFeedLeft", "520508", "click"),
            ("FuelFeedRight", "520510", "click"),
            ("ThrottleLeftUp", "4FA904", "pressed"),
            ("ThrottleLeftDown", "4FA908", "pressed"),
            ("ThrottleRightUp", "4FA910", "pressed"),
            ("ThrottleRightDown", "4FA914", "pressed"),
            ("LimitLeftUp", "4F000F", "pressed"),
            ("LimitLeftDown", "4F0013", "pressed"),
            ("LimitRightUp", "4F0017", "pressed"),
            ("LimitRightDown", "4F001B", "pressed"),
        )),
        ("INSTRUMENTS_AND_NAVIGATION_OCCUPIED_SEAT", "4F0197", (
            ("HudBrightnessUp", "4F0457", "pressed"),
            ("HudBrightnessDown", "4F045B", "pressed"),
            ("HudDayUp", "4F045F", "pressed"),
            ("HudDayDown", "4F0463", "pressed"),
            ("CockpitLightUp", "4F0443", "pressed"),
            ("CockpitLightDown", "4F0447", "pressed"),
            ("BaroUp", "4F0027", "pressed"),
            ("BaroDown", "4F002B", "pressed"),
            ("HeadingUp", "4F002F", "pressed"),
            ("HeadingDown", "4F0033", "pressed"),
            ("CourseUp", "4F0037", "pressed"),
            ("CourseDown", "4F003B", "pressed"),
            ("StandbyCage", "4F0043", "click"),
            ("StandbyTrimUp", "4F0047", "pressed"),
            ("StandbyTrimDown", "4F004B", "pressed"),
            ("IndicatorLight", "4F044B", "click"),
            ("IndexerLightUp", "4F044F", "pressed"),
            ("IndexerLightDown", "4F0453", "pressed"),
            ("LampTest", "4F0307", "click"),
            ("PanelContrastUp", "4F006F", "pressed"),
            ("PanelContrastDown", "4F0073", "pressed"),
            ("CautionAck", "4F0303", "click"),
            ("MarkPoint", "4F004F", "click"),
            ("KeypadBrightnessUp", "4F0053", "pressed"),
            ("KeypadBrightnessDown", "4F0057", "pressed"),
            ("PanelNav", "4F005B", "click"),
            ("PanelInst", "4F005F", "click"),
            ("PanelBrightnessUp", "4F0067", "pressed"),
            ("PanelBrightnessDown", "4F006B", "pressed"),
        )),
        ("WEAPONS", "4D9010", (
            ("KeyboardTrigger", "550040", "pressed"),
            ("Release", "4D9012", "pressed"),
            ("MasterAA", "4D9013", "click"),
            ("MasterAG", "4D9014", "click"),
            ("Dogfight", "4D9015", "click"),
            ("MissileOverride", "4D9016", "click"),
            *pairs["MasterArmOn"],
            ("WeaponStep", "4D9018", "click"),
            ("SubMode", "4D9019", "click"),
            ("Decoys", "4D901A", "pressed"),
        )),
        ("SENSORS", "4D901C", (
            *pairs["AirScopeShow"],
            ("EcmToggle", "530106", "click"),
            ("Soi", "4D901D", "click"),
            ("CursorUp", "4D901E", "pressed"),
            ("CursorDown", "4D901F", "pressed"),
            ("CursorLeft", "4D9020", "pressed"),
            ("CursorRight", "4D9021", "pressed"),
            ("Designate", "4D9022", "click"),
            ("Reject", "4D9023", "click"),
            ("TargetStep", "4D9024", "pressed"),
            ("RadarMode", "4D9025", "click"),
            ("ScopeDown", "51002A", "click"),
            ("ScopeUp", "510030", "click"),
            ("Azimuth", "4D9026", "click"),
            ("Bars", "4D9027", "click"),
            ("AntennaUp", "4D9028", "pressed"),
            ("AntennaDown", "4D9029", "pressed"),
            *pairs["LaserOn"],
            *pairs["SnowplowOn"],
            *pairs["PodOperate"],
            ("Soflam", "4D903F", "pressed"),
            ("SoflamZoom", "4D9040", "axis"),
        )),
        ("VIEW_AND_DISPLAYS", "4D902D", (
            ("Cursor", "4D902E", "click"),
            *pairs["CockpitPanelShow"],
            ("PanelPrevious", "550042", "click"),
            ("PanelNext", "550043", "click"),
            ("PanelDecrease", "550044", "click"),
            ("PanelIncrease", "550045", "pressed"),
            *pairs["OverlayShow"],
            ("HudOpacity", "540583", "click"),
            ("HeadMove", "4D9041", "pressed"),
            *pairs["SoloRearView"],
            ("HeadReset", "4D9042", "click"),
            ("LookUp", "4D9043", "axis"),
            ("LookDown", "4D9044", "axis"),
            ("LookLeft", "4D9045", "axis"),
            ("LookRight", "4D9046", "axis"),
            ("Click", "4D9047", "pressed"),
            ("Wheel", "4D9049", "axis"),
        )),
        ("REARM", "570080", (
            ("Rearm", "4D901B", "click"),
            ("UiPick", "4D904A", "pressed"),
            ("PadUp", "4D9032", "pressed"),
            ("PadDown", "4D9033", "pressed"),
            ("PadLeft", "4D9034", "pressed"),
            ("PadRight", "4D9035", "pressed"),
        )),
        ("CARRIER_OPS", "53003C", (
            MENU_TOGGLE_ENTRY, *WHEEL_MENU_ENTRIES,
            *((name, f"{entry_id:06X}", "click") for name, _, _, entry_id in DECK_KEYS + LSO_KEYS),
        )),
        ("GAMEPAD_AND_FLIGHT_STICK", "4D9030", (
            ("Engine", "4D900D", "click"),
            ("IdleCutoff", "4C8105", "pressed"),
            ("Gear", "4D900E", "click"),
            ("Flaps", "4D900F", "click"),
            ("Hud", "4D902F", "click"),
            ("KeyboardPanel", "550041", "click"),
            ("PitchAxis", "4D9038", "axis"),
            ("RollAxis", "4D9039", "axis"),
            ("PadMod", "4D9031", "pressed"),
            ("PadA", "4D904B", "pressed"),
            ("PadB", "4D904C", "pressed"),
            ("Trigger", "4D9011", "pressed"),
            ("YawAxis", "4D903A", "axis"),
            ("ThrottleAxis", "4D903B", "axis"),
            ("ThrottleLeftAxis", "4FA90C", "axis"),
            ("ThrottleRightAxis", "4FA918", "axis"),
            ("BrakeAxis", "4D903C", "axis"),
            ("BrakeLeftAxis", "4FB608", "axis"),
            ("BrakeLeft", "4FB604", "pressed"),
            ("BrakeRightAxis", "4FB610", "axis"),
            ("BrakeRight", "4FB60C", "pressed"),
            ("CursorAxisX", "4D903D", "axis"),
            ("CursorAxisY", "4D903E", "axis"),
            ("CmsAft", "4C8110", "pressed"),
            ("CmsRight", "4C8111", "pressed"),
            ("Hold", "4D9048", "pressed"),
        )),
    )
    lines = [
        "SCR_KeyBindingMenuConfig {",
        " m_KeyBindingCategories {",
        f"  SCR_KeyBindingCategory {guid('4D9000')} {{",
        '   m_sName "ISA_FlightCore"',
        '   m_sDisplayName "#ISA_FC_Menu_Flight"',
        "   m_KeyBindingEntries {",
    ]
    for section, entry_id, entries in sections:
        lines.extend((
            f"    SCR_KeyBindingEntry {guid(entry_id)} {{",
            '     m_sActionName "separator"',
            f'     m_sDisplayName "#ISA_FC_MenuSection_{section}"',
            "    }",
            render_menu_entries(entries).rstrip(),
        ))
    return "\n".join((*lines, "   }", "  }", " }", "}", ""))


if __name__ == "__main__":
    OUTPUT.write_text(render_config(), encoding="utf-8", newline="\n")
    MENU_OUTPUT.write_text(render_menu(), encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT}")
    print(f"Wrote {MENU_OUTPUT}")
