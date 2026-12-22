#!/usr/bin/env python3
"""Export labelled KiCad symbols as white SVGs for src/components/Symbols.astro.

    python3 scripts/export-symbols.py            all parts below
    python3 scripts/export-symbols.py C88_Flux   just these

Needs KiCad 10 (Flatpak) and Inkscape. Each part is placed alone on a
schematic with its reference and value filled in, plotted, recolored white,
and cropped. Prints each size in mm; Symbols.astro needs the width.
"""
import re, subprocess, sys, tempfile, uuid
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'public/symbols'

# file: (library, symbol, reference, value, label placement)
# Placement: None keeps the library's own label positions. A number stacks
# both labels, centered, that many mm above and below the symbol's middle,
# so all small parts read the same way. Add 90 after it to lay a part flat;
# the labels stay horizontal.
PARTS = {
    # Home
    'F1_Fuse': ('Device', 'Fuse', 'F1', '500mA', 3, 90),
    'R1_0ohm': ('Device', 'R', 'R1', '0Ω', 3, 90),
    'BT1_Battery': ('Device', 'Battery', 'BT1', '3.7V', 3.8, 90),
    'AE1_Antenna': ('Device', 'Antenna', 'AE1', '2.4GHz', 6.5),
    'D1_LED': ('Device', 'LED', 'D1', 'Blinky', 4.2),
    'SW1_Button': ('Switch', 'SW_Push', 'SW1', 'BOOT', 3.8),
    'Y1_Crystal': ('Device', 'Crystal', 'Y1', '40MHz', 4),
    'U18_INA219': ('Sensor_Energy', 'INA219AxD', 'U18', 'INA219', None),
    'C88_Flux': ('Device', 'C', 'C88', '1.21GW', 3.8, 90),
    'MK1_Mic': ('Device', 'Microphone_Condenser', 'MK1', 'CMA-4544', 6.5),
    'Q1_NPN': ('Transistor_BJT', '2N3904', 'Q1', '2N3904', 7),
    'TH1_NTC': ('Device', 'Thermistor_NTC', 'TH1', '10k', 4.4, 90),
    'M1_Motor': ('Motor', 'Motor_DC', 'M1', '6V', 9.4),
    'C2_Decoupling': ('Device', 'C', 'C2', '100nF', 3.8, 90),
    'D6_Diode': ('Device', 'D', 'D6', '1N4148', 3),
    'SW4_Reed': ('Switch', 'SW_Reed', 'SW4', 'Reed', 3),
    'U14_EEPROM': ('Memory_EEPROM', '24LC256', 'U14', '24LC256', None),
    'U13_MCP9808': ('Sensor_Temperature', 'MCP9808_MSOP', 'U13', 'MCP9808', None),
    'RV3_Trim': ('Device', 'R_Trim', 'RV3', '5k', 4.4, 90),
    # Guide
    'M2_Servo': ('Motor', 'Motor_Servo', 'M2', 'SG90', 6.5),
    'R2_LDR': ('Device', 'R_Photo', 'R2', 'GL5528', 5, 90),
    'RV1_Pot': ('Device', 'R_Potentiometer', 'RV1', '10k', 6, 90),
    'LS1_Speaker': ('Device', 'Speaker', 'LS1', 'War Eagle', 8),
    'C1_Cap': ('Device', 'C_Polarized', 'C1', '100uF', 3.8, 90),
    'SW2_Encoder': ('Device', 'RotaryEncoder', 'SW2', 'EC11', None),
    'J2_I2C': ('Connector', 'Conn_01x04_Pin', 'J2', 'I2C', None),
    'D2_RGB': ('LED', 'WS2812B', 'D2', 'WS2812B', None),
    'U4_DHT11': ('Sensor', 'DHT11', 'U4', 'DHT11', None),
    'U5_LIS3DH': ('Sensor_Motion', 'LIS3DH', 'U5', 'LIS3DH', None),
    'A1_Nano': ('MCU_Module', 'Arduino_Nano_v3.x', 'A1', 'Arduino Nano', None),
    'U6_ToF': ('Sensor_Distance', 'VL53L0CXV0DH1', 'U6', 'VL53L0X', None),
    'M3_Stepper': ('Motor', 'Stepper_Motor_unipolar_5pin', 'M3', '28BYJ-48', None),
    'U16_DS18B20': ('Sensor_Temperature', 'DS18B20', 'U16', 'DS18B20', None),
    'TC1_Thermocouple': ('Device', 'Thermocouple', 'TC1', 'Type K', 5.2),
    'R3_Pullup': ('Device', 'R_US', 'R3', '4.7k', 3, 90),
    'A2_NanoEvery': ('MCU_Module', 'Arduino_Nano_Every', 'A2', 'Nano Every', None),
    'BZ1_Buzzer': ('Device', 'Buzzer', 'BZ1', '5V', 6.2),
    # Sponsor
    'SC1_Solar': ('Device', 'Solar_Cell', 'SC1', '6V', 5, 90),
    'BT2_Cell': ('Device', 'Battery_Cell', 'BT2', 'Coffee', 3.8, 90),
    'L1_Inductor': ('Device', 'L', 'L1', '10uH', 3, 90),
    'D3_Schottky': ('Device', 'D_Schottky', 'D3', '1N5819', 3),
    'D4_Zener': ('Device', 'D_Zener', 'D4', '5V1', 3),
    'T1_Transformer': ('Device', 'Transformer_1P_1S', 'T1', '120V:12V', None),
    'J3_Jack': ('Connector', 'Barrel_Jack', 'J3', '5V 2A', None),
    'Q2_MOSFET': ('Transistor_FET', '2N7000', 'Q2', '2N7000', 7),
    'U7_LDO': ('Regulator_Linear', 'AMS1117-3.3', 'U7', 'AMS1117-3.3', None),
    'K1_Relay': ('Relay', 'SANYOU_SRD_Form_C', 'K1', '5V', None),
    'U8_Charger': ('Battery_Management', 'BQ24074RGT', 'U8', 'BQ24074', None),
    'U9_Buck': ('Regulator_Switching', 'LM2596S-5', 'U9', 'LM2596S-5', None),
    'C3_Bulk': ('Device', 'C_Polarized_US', 'C3', '1000uF', 3.8, 90),
    'M4_Fan': ('Motor', 'Fan', 'M4', '12V', 9.4),
    'U17_LiPo': ('Battery_Management', 'MCP73831-2-OT', 'U17', 'MCP73831', None),
    'U20_Harvester': ('Battery_Management', 'BQ25570', 'U20', 'BQ25570', None),
    # Code of Conduct
    'F2_Polyfuse': ('Device', 'Polyfuse', 'F2', '500mA', 3.8, 90),
    'RV2_Varistor': ('Device', 'Varistor', 'RV2', '14D471K', 4.2, 90),
    'D5_TVS': ('Device', 'D_TVS', 'D5', 'SMAJ5.0A', 3),
    'SW3_Switch': ('Switch', 'SW_Push_Open', 'SW3', "Don't press", None),
    'LA1_Lamp': ('Device', 'Lamp', 'LA1', '12V', 4.2, 90),
    'U10_555': ('Timer', 'NE555P', 'U10', 'NE555P', None),
    'U12_Shift': ('74xx', '74HC595', 'U12', '74HC595', None),
    'GDT1_Arrester': ('Device', 'GDT_2Pin', 'GDT1', '90V', 5, 90),
    'U22_Decoder': ('74xx', '74HC138', 'U22', '74HC138', None),
    'SG1_SparkGap': ('Device', 'SparkGap', 'SG1', '3kV', 3.4),
    'D7_Diac': ('Device', 'DIAC', 'D7', 'DB3', 4.6),
    'U21_CAN': ('Interface_CAN_LIN', 'MCP2551-I-P', 'U21', 'MCP2551', None),
}

run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True).stdout
LIBS = Path(run('flatpak', 'info', '--show-location',
                'org.kicad.KiCad.Library.Symbols').strip()) / 'files/symbols'


def parse(text):
    """S-expression to nested lists. Quoted strings keep their quotes."""
    stack = [[]]
    for t in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', text):
        if t == '(':
            stack.append([])
        elif t == ')':
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(t)
    return stack[0][0]


def dump(x):
    return x if isinstance(x, str) else '(' + ' '.join(map(dump, x)) + ')'


q = lambda s: '"' + s.replace('"', '\\"') + '"'
kids = lambda node, key: [c for c in node if isinstance(c, list) and c and c[0] == key]
libs = {}
# Inkscape instances started together collide on D-Bus and crash.
inkscape = Lock()


def symbol(lib, name):
    """The symbol with its parent's drawing merged in, renamed lib:name."""
    if lib not in libs:
        libs[lib] = {s[1]: s for s in kids(parse((LIBS / f'{lib}.kicad_sym').read_text()), 'symbol')}
    own = libs[lib][q(name)]
    node = own
    while kids(node, 'extends'):
        node = libs[lib][kids(node, 'extends')[0][1]]
    base = node[1].strip('"')
    out = ['symbol', q(f'{lib}:{name}')]
    props = {p[1]: p for p in kids(node, 'property') + kids(own, 'property')}
    for c in node[2:]:
        if c[0] == 'property':
            continue
        if c[0] == 'symbol':
            c = ['symbol', q(name + c[1].strip('"')[len(base):])] + c[2:]
        out.append(c)
    return out + list(props.values()), props


def prop(props, key, value, dy, turn, mid):
    src = props[q(key)]
    x, y, a = (float(v) for v in kids(src, 'at')[0][1:4])
    effects = '(effects (font (size 1.27 1.27))'
    if dy is not None:
        x, y, a = mid, dy, turn  # KiCad turns fields with the part; this undoes it
    else:
        j = kids(kids(src, 'effects')[0], 'justify')
        effects += dump(j[0]) if j else ''
    return f'(property {q(key)} {q(value)} (at {100 + x} {100 - y} {a:g}) {effects}))'


def export(file, tmp, lib, name, ref, value, gap, turn=0):
    sym, props = symbol(lib, name)
    # Some parts (cells) have their origin off-center between their leads.
    pins = [float(kids(p, 'at')[0][2]) for u in kids(sym, 'symbol') for p in kids(u, 'pin')]
    mid = -(max(pins) + min(pins)) / 2 if turn else 0
    root = uuid.uuid4()
    sch = tmp / f'{file}.kicad_sch'
    sch.write_text(f'''(kicad_sch (version 20250114) (generator "eeschema") (uuid "{root}") (paper "A4")
      (lib_symbols {dump(sym)})
      (symbol (lib_id {q(f"{lib}:{name}")}) (at 100 100 {turn}) (unit 1) (in_bom yes) (on_board yes) (dnp no)
        (uuid "{uuid.uuid4()}")
        {prop(props, "Reference", ref, gap, turn, mid)}
        {prop(props, "Value", value, gap and -gap, turn, mid)}
        (instances (project "{file}" (path "/{root}" (reference {q(ref)}) (unit 1)))))
      (sheet_instances (path "/" (page "1"))))''')
    run('flatpak', 'run', f'--filesystem={tmp}', '--command=kicad-cli', 'org.kicad.KiCad',
        'sch', 'export', 'svg', '-e', '-n', '-b', '-o', str(tmp), str(sch))
    svg = (tmp / f'{file}.svg').read_text()
    # Invisible selectable text and metadata would widen the crop.
    svg = re.sub(r'<text\b.*?</text>|<(title|desc)\b.*?</\1>', '', svg, flags=re.S)
    svg = re.sub(r'#[0-9A-Fa-f]{6}', '#ffffff', svg)
    # One path per run of strokes: the plotter writes one per pen move.
    svg = re.sub(r'(?:<path d="[^"]*"\s*/>\s*){2,}', lambda m: '<path d="%s"/>\n' % ' '.join(
        ' '.join(d.split()) for d in re.findall(r'd="([^"]*)"', m[0])), svg)
    raw = tmp / f'{file}-raw.svg'
    raw.write_text(svg)
    dest = OUT / f'{file}.svg'
    with inkscape:
        run('inkscape', str(raw), '--export-area-drawing', '--export-plain-svg',
            '--vacuum-defs', f'--export-filename={dest}')
    s = re.sub(r'\s+(?:id="[^"]*"|xmlns:svg="[^"]*")', '', dest.read_text())
    s = re.sub(r'<defs\s*/>|<g[^>]*/>', '', s)
    dest.write_text(re.sub(r'\n\s*\n+', '\n', s))
    w, h = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups()
    print(f"{file}  w: {float(w):.2f}, h: {float(h):.2f}  {dest.stat().st_size // 1024 + 1} KB", flush=True)


def attempt(file, tmp):
    try:
        export(file, tmp, *PARTS[file])
    except (KeyError, subprocess.CalledProcessError) as e:
        print(file, 'FAILED', repr(e), getattr(e, 'stderr', ''))


# In ~/.cache because the KiCad Flatpak cannot see the system /tmp.
with tempfile.TemporaryDirectory(dir=Path.home() / '.cache') as t, ThreadPoolExecutor(4) as pool:
    list(pool.map(lambda f: attempt(f, Path(t)), sys.argv[1:] or PARTS))
