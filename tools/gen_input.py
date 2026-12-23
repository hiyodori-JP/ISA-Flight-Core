"""Generate the Flight Core input defaults while preserving Enfusion resource IDs.

Run `python -B tools/gen_input.py` after editing ACTIONS or CONTEXTS.
The input config and its resource metadata use the vanilla resource GUID.
"""

from dataclasses import dataclass
from pathlib import Path
import re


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
DECK_KEYS = (
    ("LsoMenu", 0x530000, "F6", 0x530012),
    ("ToggleLsoDisplay", 0x530006, "F7", 0x530013),
    ("CatapultLaunch", 0x53000C, "F8", 0x530014),
)
LSO_KEYS = (
    ("LsoClear", 0x530020, "UP", 0x530038),
    ("LsoHold", 0x530026, "DOWN", 0x530039),
    ("LsoCallBall", 0x53002C, "LEFT", 0x53003A),
    ("LsoWaveOff", 0x530032, "RIGHT", 0x53003B),
)

KEYBOARD_ENTRIES = (
    ("KeyboardTrigger", "550040", "pressed"),
    ("KeyboardPanel", "550041", "click"),
    ("PanelPrevious", "550042", "click"),
    ("PanelNext", "550043", "click"),
    ("PanelDecrease", "550044", "click"),
    ("PanelIncrease", "550045", "pressed"),
)


def deck_action(name, first_id, button):
    action, combo, modifier, modifier_filter, source, source_filter = (
        f"{first_id + offset:06X}" for offset in range(6)
    )
    return Action(name, action, (Combo(combo, "click", (
        Value(modifier, modifier_filter, key("LCONTROL"), "pressed"),
        Value(source, source_filter, key(button), "click"),
    )),))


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
        Value('4D8020', '4D8021', key('2'), 'pressed'),
        Combo('540007', 'gamepad:pressed', (
            Value('540008', '540009', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8022', '4D8023', 'gamepad0:right_trigger', 'gamepad:pressed'),
        )),
        Value('4E000D', '4E000E', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('ThrottleDown', '4D8024', (
        Value('4D8025', '4D8026', key('1'), 'pressed'),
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
            Value('520607', '520608', key('BACK'), 'click'),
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
            Value('52004E', '52004F', key('A'), 'click'),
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
            Value('520077', '520078', key('E'), 'click'),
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
    Action('LandingLightDown', '5200D7', (
        Combo('5200DB', 'pressed', (
            Value('5200DC', '5200DD', key('RCONTROL'), 'pressed'),
            Value('5200DE', '5200DF', key('1'), 'pressed'),
        )),
        Value('5200D8', '5200D9', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('LandingLightUp', '5200E0', (
        Combo('5200E4', 'pressed', (
            Value('5200E5', '5200E6', key('RSHIFT'), 'pressed'),
            Value('5200E7', '5200E8', key('1'), 'pressed'),
        )),
        Value('5200E1', '5200E2', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('Beacon', '5200E9', (
        Combo('5200ED', 'click', (
            Value('5200EE', '5200EF', key('RSHIFT'), 'pressed'),
            Value('5200F0', '5200F1', key('5'), 'click'),
        )),
        Value('5200EA', '5200EB', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('PositionLightDown', '5200F2', (
        Combo('5200F6', 'pressed', (
            Value('5200F7', '5200F8', key('RCONTROL'), 'pressed'),
            Value('5200F9', '5200FA', key('3'), 'pressed'),
        )),
        Value('5200F3', '5200F4', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('PositionLightUp', '5200FB', (
        Combo('5200FF', 'pressed', (
            Value('520100', '520101', key('RSHIFT'), 'pressed'),
            Value('520102', '520103', key('3'), 'pressed'),
        )),
        Value('5200FC', '5200FD', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('MainPowerOn', '510001', (
        Combo('510002', 'click', (
            Value('520904', '520905', key('RSHIFT'), 'pressed'),
            Value('520906', '520907', key('F2'), 'click'),
        )),
        Value('510004', '510005', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('MainPowerBattery', '54041C', (
        Combo('54041D', 'click', (
            Value('54041E', '54041F', key('RCONTROL'), 'pressed'),
            Value('540420', '540421', key('F6'), 'click'),
        )),
        Value('540422', '540423', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('MainPowerOff', '510007', (
        Combo('510008', 'click', (
            Value('520909', '52090A', key('RCONTROL'), 'pressed'),
            Value('52090B', '52090C', key('F2'), 'click'),
        )),
        Value('51000A', '51000B', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('DisplayPower', '51000D', (
        Combo('51000E', 'click', (
            Value('52090E', '52090F', key('RSHIFT'), 'pressed'),
            Value('520910', '520911', key('F5'), 'click'),
        )),
        Value('510010', '510011', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('DisplayDim', '510013', (
        Combo('530201', 'click', (
            Value('530301', '530401', key('RCONTROL'), 'pressed'),
            Value('510014', '510015', key('F4'), 'click'),
        )),
        Value('510016', '510017', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('DisplayBright', '510019', (
        Combo('530202', 'click', (
            Value('530302', '530402', key('RSHIFT'), 'pressed'),
            Value('51001A', '51001B', key('F4'), 'click'),
        )),
        Value('51001C', '51001D', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('AirScope', '51001F', (
        Combo('540501', 'click', (
            Value('540502', '540503', key('LCONTROL'), 'pressed'),
            Value('510020', '510021', key('R'), 'click'),
        )),
        Value('510022', '510023', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('ScopeDown', '510025', (
        Value('510026', '510027', key('7'), 'click'),
        Value('510028', '510029', 'joystick:placeholder', 'joystick:click'),
        Combo('540506', 'click', (
            Value('540507', '540508', key('LCONTROL'), 'pressed'),
            Value('540504', '540505', key('Q'), 'click'),
        )),
    )),
    Action('ScopeUp', '51002B', (
        Value('51002C', '51002D', key('8'), 'click'),
        Value('51002E', '51002F', 'joystick:placeholder', 'joystick:click'),
        Combo('54050B', 'click', (
            Value('54050C', '54050D', key('LCONTROL'), 'pressed'),
            Value('540509', '54050A', key('E'), 'click'),
        )),
    )),
    Action('Engine', '4D8036', (
        Value('520915', '520916', key('F4'), 'click'),
        Value('4E002D', '4E002E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Gear', '4D8039', (
        Value('4D803A', '4D803B', key('3'), 'click'),
        Value('4E002F', '4E0030', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Flaps', '4D803C', (
        Value('4D803D', '4D803E', key('4'), 'click'),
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
        Value('4D8040', '4D8041', key('5'), 'click'),
        Value('4E0033', '4E0034', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('ParkingBrake', '4D8042', (
        Combo('540010', 'click', (
            Value('540011', '540012', key('LCONTROL'), 'pressed'),
            Value('4D8043', '4D8044', key('B'), 'click'),
        )),
        Value('4E0035', '4E0036', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Hud', '4D8045', (
        Combo('54050E', 'click', (
            Value('54050F', '540510', key('LCONTROL'), 'pressed'),
            Value('4D8046', '4D8047', key('TAB'), 'click'),
        )),
        Value('4E0037', '4E0038', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('HudOpacity', '530206', (
        Combo('530306', 'click', (
            Value('530406', '530506', key('RSHIFT'), 'pressed'),
            Value('530606', '530706', key('F6'), 'click'),
        )),
        Value('530806', '530906', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Cursor', '4D8F01', (
        Value('4D8F02', '4D8F03', 'mouse:button2', 'click'),
        Combo('4D8F04', 'click', (
            Value('520931', '520932', key('RSHIFT'), 'pressed'),
            Value('520933', '520934', key('K'), 'click'),
        )),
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
        Combo('540403', 'axis', (
            Value('540404', '540405', key('L'), 'pressed'),
            Value('540406', '540407', 'mouse:wheel', 'axis', 1),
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
        Combo('550004', 'click', (
            Value('550005', '550006', key('RSHIFT'), 'pressed'),
            Value('550007', '550008', key('K'), 'click'),
        )),
    )),
    Action('PanelPrevious', '550009', (
        Combo('550023', 'click', (
            Value('550024', '550025', key('RSHIFT'), 'pressed'),
            Value('55000A', '55000B', key('PRIOR'), 'click'),
        )),
    )),
    Action('PanelNext', '55000C', (
        Combo('550026', 'click', (
            Value('550027', '550028', key('RSHIFT'), 'pressed'),
            Value('55000D', '55000E', key('NEXT'), 'click'),
        )),
    )),
    Action('PanelDecrease', '55000F', (
        Combo('550029', 'click', (
            Value('55002A', '55002B', key('RCONTROL'), 'pressed'),
            Value('550010', '550011', key('NEXT'), 'click'),
        )),
    )),
    Action('PanelIncrease', '550012', (
        Combo('55002C', 'pressed', (
            Value('55002D', '55002E', key('RCONTROL'), 'pressed'),
            Value('550013', '550014', key('PRIOR'), 'pressed'),
        )),
    )),
    Action('Release', '4D804B', (
        Value('4D804C', '4D804D', key('F5'), 'pressed'),
        Combo('540016', 'gamepad:pressed', (
            Value('540017', '540018', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D8E06', '4D8E07', 'gamepad0:x', 'gamepad:pressed'),
        )),
        Value('4E0015', '4E0016', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('MasterAA', '4D804E', (
        Combo('540511', 'click', (
            Value('540512', '540513', key('LCONTROL'), 'pressed'),
            Value('4D804F', '4D8050', key('1'), 'click'),
        )),
        Value('4E003B', '4E003C', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('MasterAG', '4D8051', (
        Combo('540514', 'click', (
            Value('540515', '540516', key('LCONTROL'), 'pressed'),
            Value('4D8052', '4D8053', key('2'), 'click'),
        )),
        Value('4E003D', '4E003E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Dogfight', '4D8054', (
        Combo('540517', 'click', (
            Value('540518', '540519', key('LCONTROL'), 'pressed'),
            Value('4D8055', '4D8056', key('3'), 'click'),
        )),
        Value('4E003F', '4E0040', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('MissileOverride', '4D8057', (
        Combo('54051A', 'click', (
            Value('54051B', '54051C', key('LCONTROL'), 'pressed'),
            Value('4D8058', '4D8059', key('4'), 'click'),
        )),
        Value('4E0041', '4E0042', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('MasterArm', '4D805A', (
        Combo('4D805B', 'click', (
            Value('520922', '520923', key('RCONTROL'), 'pressed'),
            Value('520924', '520925', key('0'), 'click'),
        )),
        Value('4E0043', '4E0044', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('IdleCutoff', '4C8100', (
        Combo('4C8101', 'pressed', (
            Value('52091D', '52091E', key('RCONTROL'), 'pressed'),
            Value('52091F', '520920', key('I'), 'pressed'),
        )),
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
        Combo('54001B', 'click', (
            Value('54001C', '54001D', key('LCONTROL'), 'pressed'),
            Value('4D8064', '4D8065', key('5'), 'click'),
        )),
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
        Value('4D8073', '4D8074', key('I'), 'click'),
        Value('4E0049', '4E004A', 'joystick:placeholder', 'joystick:click'),
        Value('54001E', '54001F', 'mouse:button4', 'click'),
        Combo('540022', 'gamepad:click', (
            Value('540023', '540024', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('540020', '540021', 'gamepad0:shoulder_right', 'gamepad:click'),
        )),
        Combo('54051F', 'click', (
            Value('540520', '540521', key('LCONTROL'), 'pressed'),
            Value('54051D', '54051E', key('F'), 'click'),
        )),
    )),
    Action('Reject', '4D8075', (
        Value('4D8076', '4D8077', key('O'), 'click'),
        Value('4E004B', '4E004C', 'joystick:placeholder', 'joystick:click'),
        Combo('540027', 'gamepad:click', (
            Value('540028', '540029', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('540025', '540026', 'gamepad0:shoulder_left', 'gamepad:click'),
        )),
        Combo('540524', 'click', (
            Value('540525', '540526', key('LCONTROL'), 'pressed'),
            Value('540522', '540523', key('Z'), 'click'),
        )),
    )),
    Action('TargetStep', '4D8078', (
        Value('4D8079', '4D807A', key('APOSTROPHE'), 'pressed'),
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
        Value('4D808B', '4D808C', key('DELETE'), 'click'),
        Value('4E0053', '4E0054', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('UiPick', '4D808D', (
        Value('4D808E', '4D808F', 'mouse:button0', 'pressed'),
        Value('4D8E08', '4D8E09', 'gamepad0:a', 'gamepad:pressed'),
    )),
    Action('Lase', '4D8090', (
        Combo('54002A', 'pressed', (
            Value('54002B', '54002C', key('RCONTROL'), 'pressed'),
            Value('4D8091', '4D8092', key('END'), 'pressed'),
        )),
        Value('4E0027', '4E0028', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('SoflamZoom', '4D6C20', (
        Combo('54040E', 'axis', (
            Value('54040F', '540410', key('RCONTROL'), 'pressed'),
            Value('4D6C21', '4D6C22', 'mouse:wheel', 'axis'),
        )),
    )),
    Action('Soflam', '4D6C10', (
        Value('4D6C11', '4D6C12', key('F4'), 'pressed'),
        Combo('540416', 'gamepad:pressed', (
            Value('540417', '540418', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('4D6C13', '4D6C14', 'gamepad0:right_trigger', 'gamepad:pressed'),
        )),
        Value('4E002B', '4E002C', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('Soi', '4D8093', (
        Combo('540527', 'click', (
            Value('540528', '540529', key('LCONTROL'), 'pressed'),
            Value('520929', '52092A', key('V'), 'click'),
        )),
        Value('4E0055', '4E0056', 'joystick:placeholder', 'joystick:click'),
        Combo('54002F', 'gamepad:click', (
            Value('540030', '540031', 'gamepad0:thumb_left', 'gamepad:pressed'),
            Value('54002D', '54002E', 'gamepad0:right_thumb_vertical+', 'gamepad:click'),
        )),
    )),
    Action('Snowplow', '4D8096', (
        Combo('540419', 'click', (
            Value('54041A', '54041B', key('RCONTROL'), 'pressed'),
            Value('4D8097', '4D8098', key('J'), 'click'),
        )),
        Value('4E0057', '4E0058', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('HeadMove', '4D8F13', (
        Value('4D8F14', '4D8F15', key('L'), 'pressed'),
        Value('4E0029', '4E002A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('SwitchSeat', '4F0200', (
        Combo('540032', 'click', (
            Value('540033', '540034', key('RCONTROL'), 'pressed'),
            Value('4F0201', '4F0202', key('O'), 'click'),
        )),
        Value('4F0203', '4F0204', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('HeadReset', '4D8F19', (
        Value('4D8F1A', '4D8F1B', key('M'), 'click'),
        Value('4E005B', '4E005C', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Canopy', '4D8F10', (
        Combo('540035', 'click', (
            Value('540036', '540037', key('RSHIFT'), 'pressed'),
            Value('4D8F11', '4D8F12', key('F11'), 'click'),
        )),
        Value('4E005D', '4E005E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Probe', '4E0A01', (
        Value('4E0A02', '4E0A03', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('WingFold', '4E0B01', (
        Value('4E0B02', '4E0B03', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('PodStandby', '4D8099', (
        Combo('540038', 'click', (
            Value('540039', '54003A', key('RCONTROL'), 'pressed'),
            Value('4D809A', '4D809B', key('K'), 'click'),
        )),
        Value('4E0059', '4E005A', 'joystick:placeholder', 'joystick:click'),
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
    Action('PadL3', '4D8E1F', (
        Value('4D8E20', '4D8E21', 'gamepad0:y', 'gamepad:pressed'),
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
        Value('4E006D', '4E006E', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
    Action('CursorAxisY', '4E006F', (
        Value('4E0070', '4E0071', 'joystick:placeholder', 'joystick:axis'),
    ), analog=True),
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
            Value('520053', '520054', key('Z'), 'click'),
        )),
        Value('4F001D', '4F001E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('Hook', '4F0020', (
        Combo('530205', 'click', (
            Value('530305', '530405', key('RCONTROL'), 'pressed'),
            Value('520042', '520902', key('F11'), 'click'),
        )),
        Value('4F0021', '4F0022', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('HudBrightnessUp', '4F0454', (
        Combo('520029', 'pressed', (
            Value('52002A', '52002B', key('RSHIFT'), 'pressed'),
            Value('52002C', '52002D', key('F7'), 'pressed'),
        )),
        Value('4F0455', '4F0456', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('HudBrightnessDown', '4F0458', (
        Combo('520024', 'pressed', (
            Value('520025', '520026', key('RCONTROL'), 'pressed'),
            Value('520027', '520028', key('F7'), 'pressed'),
        )),
        Value('4F0459', '4F045A', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('HudDayUp', '4F045C', (
        Combo('52003D', 'pressed', (
            Value('52003E', '52003F', key('RSHIFT'), 'pressed'),
            Value('520040', '520041', key('F8'), 'pressed'),
        )),
        Value('4F045D', '4F045E', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('HudDayDown', '4F0460', (
        Combo('520038', 'pressed', (
            Value('520039', '52003A', key('RCONTROL'), 'pressed'),
            Value('52003B', '52003C', key('F8'), 'pressed'),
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
            Value('520036', '520037', key('8'), 'pressed'),
        )),
        Value('4F0441', '4F0442', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('CockpitLightDown', '4F0444', (
        Combo('52002E', 'pressed', (
            Value('52002F', '520030', key('RCONTROL'), 'pressed'),
            Value('520031', '520032', key('8'), 'pressed'),
        )),
        Value('4F0445', '4F0446', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('BaroUp', '4F0024', (
        Combo('520006', 'pressed', (
            Value('520007', '520008', key('RSHIFT'), 'pressed'),
            Value('520009', '52000A', key('F1'), 'pressed'),
        )),
        Value('4F0025', '4F0026', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('BaroDown', '4F0028', (
        Combo('520001', 'pressed', (
            Value('520002', '520003', key('RCONTROL'), 'pressed'),
            Value('520004', '520005', key('F1'), 'pressed'),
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
    Action('Clock', '4F003C', (
        Value('4F003D', '4F003E', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('StandbyCage', '4F0040', (
        Combo('52001F', 'click', (
            Value('520020', '520021', key('RCONTROL'), 'pressed'),
            Value('520022', '520023', key('F5'), 'click'),
        )),
        Value('4F0041', '4F0042', 'joystick:placeholder', 'joystick:click'),
    )),
    Action('StandbyTrimUp', '4F0044', (
        Combo('52007E', 'pressed', (
            Value('52007F', '520080', key('RSHIFT'), 'pressed'),
            Value('520081', '520082', key('F3'), 'pressed'),
        )),
        Value('4F0045', '4F0046', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('StandbyTrimDown', '4F0048', (
        Combo('520079', 'pressed', (
            Value('52007A', '52007B', key('RCONTROL'), 'pressed'),
            Value('52007C', '52007D', key('F3'), 'pressed'),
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
            Value('52008B', '52008C', key('M'), 'click'),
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
    Action('PanelTest', '4F0060', (
        Value('4F0061', '4F0062', 'joystick:placeholder', 'joystick:click'),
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
            Value('52009F', '5200A0', key('9'), 'pressed'),
        )),
        Value('4F006D', '4F006E', 'joystick:placeholder', 'joystick:pressed'),
    )),
    Action('PanelContrastDown', '4F0070', (
        Combo('520097', 'pressed', (
            Value('520098', '520099', key('RCONTROL'), 'pressed'),
            Value('52009A', '52009B', key('9'), 'pressed'),
        )),
        Value('4F0071', '4F0072', 'joystick:placeholder', 'joystick:pressed'),
    )),
    *(deck_action(name, first_id, button) for name, first_id, button, _ in DECK_KEYS + LSO_KEYS),
)

# Context name, priority, flags, and action names in registration order.
CONTEXTS = (
    ('FlightContext', 100, 2, (
        'LookRight', 'LookLeft', 'LookUp', 'LookDown', 'PitchUp',
        'PitchDown', 'RollLeft', 'RollRight', 'YawLeft', 'YawRight',
        'ThrottleUp', 'ThrottleDown', 'PitchAxis', 'RollAxis', 'Brake',
        'Engine', 'Gear', 'Flaps', 'ParkingBrake', 'Hud', 'HudOpacity',
        'Click', 'Trigger', 'Release', 'MasterAA', 'MasterAG',
        'Dogfight', 'MissileOverride', 'MasterArm', 'Decoys', 'IdleCutoff',
        'EcmToggle', 'CmsAft', 'CmsRight', 'SubMode',
        'CursorUp', 'CursorDown', 'CursorLeft', 'CursorRight', 'Designate',
        'Reject', 'TargetStep', 'RadarMode', 'ScopeDown', 'ScopeUp', 'Azimuth', 'Bars',
        'AntennaUp', 'AntennaDown', 'Rearm', 'Lase', 'Soi',
        'Snowplow', 'PodStandby', 'Canopy', 'Probe', 'WingFold', 'EngineLeft',
        'EngineRight', 'ThrottleLeftUp', 'ThrottleLeftDown', 'ThrottleLeftAxis', 'ThrottleRightUp',
        'ThrottleRightDown', 'ThrottleRightAxis', 'LimitLeftUp', 'LimitLeftDown', 'LimitRightUp',
        'LimitRightDown', 'ApOff', 'Hook', 'HudBrightnessUp', 'HudBrightnessDown',
        'HudDayUp', 'HudDayDown', 'IndicatorLight', 'IndexerLightUp', 'IndexerLightDown',
        'CockpitLightUp', 'CockpitLightDown', 'BaroUp', 'BaroDown', 'HeadingUp',
        'HeadingDown', 'CourseUp', 'CourseDown', 'Clock', 'StandbyCage',
        'StandbyTrimUp', 'StandbyTrimDown', 'CautionAck', 'LampTest', 'MarkPoint',
        'KeypadBrightnessUp', 'KeypadBrightnessDown', 'PanelNav', 'PanelInst', 'PanelTest',
        'PanelBrightnessUp', 'PanelBrightnessDown', 'PanelContrastUp', 'PanelContrastDown', 'HeadMove',
        'HeadReset', 'PadMod', 'PadUp', 'PadDown', 'PadLeft',
        'PadRight', 'PadA', 'PadB', 'YawAxis', 'ThrottleAxis',
        'BrakeAxis', 'BrakeLeft', 'BrakeLeftAxis', 'BrakeRight', 'BrakeRightAxis',
        'CursorAxisX', 'CursorAxisY', 'PadL3',
    )),
    ('PilotWeaponContext', 100, 2, ('WeaponStep',)),
    ('ClickableCockpitContext', 100, 2, ('Cursor',)),
    ('KeyboardAircraftContext', 100, 2, ('MainPowerOn', 'MainPowerBattery', 'MainPowerOff', 'KeyboardTrigger')),
    ('KeyboardPanelContext', 100, 2, ('KeyboardPanel', 'PanelPrevious', 'PanelNext', 'PanelDecrease', 'PanelIncrease')),
    ('WingContext', 105, 2, (
        'SweepMode', 'SweepForward', 'SweepAft',
    )),
    ('TwinPanelContext', 100, 2, (
        'ApAttitude', 'ApAltitude', 'ApHeading', 'ApBank', 'ApNavigation',
        'PitchTrimUp', 'PitchTrimDown', 'RollTrimDown', 'RollTrimUp', 'YawTrimDown',
        'YawTrimUp', 'LandingLightDown', 'LandingLightUp', 'Beacon', 'PositionLightDown',
        'PositionLightUp', 'GeneratorLeft', 'FuelFeedLeft', 'GeneratorRight', 'FuelFeedRight',
        'MainPowerOn', 'MainPowerBattery', 'MainPowerOff', 'DisplayPower', 'DisplayDim', 'DisplayBright',
        'AirScope',
    )),
    ('SoloViewContext', 100, 2, (
        'SwitchSeat',
    )),
    ('ObserverContext', 100, 2, (
        'LookRight', 'LookLeft', 'LookUp', 'LookDown', 'HeadMove',
        'HeadReset', 'BaroUp', 'BaroDown', 'HeadingUp', 'HeadingDown',
        'CourseUp', 'CourseDown', 'CockpitLightUp', 'CockpitLightDown', 'Clock',
        'StandbyCage', 'CautionAck', 'LampTest', 'MarkPoint', 'KeypadBrightnessUp',
        'KeypadBrightnessDown', 'CursorUp', 'CursorDown', 'CursorLeft', 'CursorRight',
        'Designate', 'Reject', 'TargetStep', 'RadarMode', 'ScopeDown', 'ScopeUp', 'Azimuth',
        'Bars', 'AntennaUp', 'AntennaDown', 'Click',
    )),
    ('LeaveContext', 115, 2, (
        'Leave',
    )),
    ('AirbrakeContext', 100, 2, (
        'Airbrake',
    )),
    ('CursorContext', 110, 2, (
        'Hold', 'Wheel',
    )),
    ('CursorMenuContext', 50, 4, (
        'MenuBack', 'MenuBackHold', 'MenuOpen', 'MenuOpenWB', 'MenuBackWB', 'EditorToggle', 'ChatToggle',
    )),
    ('RearmContext', 100, None, (
        'UiPick', 'PadUp', 'PadDown', 'PadLeft', 'PadRight',
    )),
    ('LaseContext', 20, 2, (
        'Lase', 'Soflam',
    )),
    ('SoflamContext', 21, 2, (
        'SoflamZoom',
    )),
    ('DeckContext', 110, 2, tuple(item[0] for item in DECK_KEYS)),
    ('LsoMenuContext', 110, 2, tuple(item[0] for item in LSO_KEYS)),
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
        lines.extend(f'    "{action if name == "CursorMenuContext" else action_name(action)}"' for action in refs)
        lines.extend(("   }", "  }"))
    return "\n".join((*lines, " }", "}", ""))


def render_menu(menu):
    categories = (
        ("530018", "Deck", tuple((name, f"{entry_id:06X}", "click") for name, _, _, entry_id in DECK_KEYS + LSO_KEYS)),
        ("550046", "Keyboard", KEYBOARD_ENTRIES),
    )
    close = " }\n}\n"
    for category, _, _ in categories:
        menu = re.sub(rf"^  SCR_KeyBindingCategory {re.escape(guid(category))} \{{\n.*?^  \}}\n",
                      "", menu, flags=re.M | re.S)
    if not menu.endswith(close):
        raise ValueError("Unexpected end of keyBindingMenu.conf")
    lines = []
    for category, group, entries in categories:
        lines.extend((
            f"  SCR_KeyBindingCategory {guid(category)} {{",
            f'   m_sName "ISA_FlightCore{group}"',
            f'   m_sDisplayName "#ISA_FC_Menu_{group}"',
            "   m_KeyBindingEntries {",
        ))
        for name, entry_id, preset in entries:
            lines.extend((
                f"    SCR_KeyBindingEntry {guid(entry_id)} {{",
                f'     m_sActionName "{action_name(name)}"',
                f'     m_sDisplayName "#ISA_FC_Input_{name}"',
                f'     m_sPreset "{preset}"',
            ))
            if preset == "pressed":
                lines.append("     m_ePrefixType CONTINUOUS")
            lines.append("    }")
        lines.extend(("   }", "  }"))
    return menu.removesuffix(close) + "\n".join((*lines, close))


if __name__ == "__main__":
    menu = render_menu(MENU_OUTPUT.read_text(encoding="utf-8"))
    OUTPUT.write_text(render_config(), encoding="utf-8", newline="\n")
    MENU_OUTPUT.write_text(menu, encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT}")
    print(f"Wrote {MENU_OUTPUT}")
