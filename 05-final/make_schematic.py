W, H = 1050, 520
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
    'font-family="DejaVu Sans, sans-serif" font-size="20">',
    '<rect width="100%" height="100%" fill="white"/>',
    f'<text x="{W / 2}" y="28" text-anchor="middle" font-size="20">'
    'Приоритетный шифратор 4 в 2 с выходом V</text>',
]

def wire(points, width=1.6):
    coordinates = ' '.join(f'{x},{y}' for x, y in points)
    parts.append(f'<polyline points="{coordinates}" fill="none" stroke="#222" stroke-width="{width}"/>')

def dot(x, y):
    parts.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#222"/>')

def gate(x, y, w, h, label):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" stroke="#222" stroke-width="1.8"/>')
    parts.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 5}" text-anchor="middle" font-size="24">{label}</text>')

def text(x, y, value, anchor='start'):
    parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}">{value}</text>')

inputs = {'I0': 90, 'I1': 150, 'I2': 210, 'I3': 270}
channels = {'I0': 140, 'I1': 160, 'I2': 180, 'I3': 200}

for name, y in inputs.items():
    text(20, y + 5, name)
    wire([(50, y), (channels[name], y)])

gate(250, 195, 50, 30, '1')
parts.append('<circle cx="306" cy="210" r="5" fill="white" stroke="#222" stroke-width="1.6"/>')
wire([(channels['I2'], 210), (250, 210)])
wire([(311, 210), (335, 210), (335, 220), (360, 220)])

gate(360, 160, 70, 80, '&amp;')
wire([(channels['I1'], 180), (360, 180)])
wire([(430, 200), (470, 200)])
wire([(470, 200), (470, 370), (560, 370)])

gate(360, 280, 70, 80, '≥1')
wire([(channels['I2'], 300), (360, 300)])
wire([(channels['I3'], 340), (360, 340)])
wire([(430, 320), (820, 320)])

gate(560, 70, 80, 200, '≥1')
for y in (100, 145, 190, 235):
    wire([(channels[{'100': 'I0', '145': 'I1', '190': 'I2', '235': 'I3'}[str(y)]], y), (560, y)])
wire([(640, 170), (820, 170)])

gate(560, 350, 80, 80, '≥1')
wire([(channels['I3'], 410), (560, 410)])
wire([(640, 390), (820, 390)])

wire([(channels['I1'], 145), (channels['I1'], 180)])
wire([(channels['I1'], 145), (560, 145)])
wire([(channels['I2'], 190), (channels['I2'], 300)])
wire([(channels['I2'], 190), (560, 190)])
wire([(channels['I3'], 235), (channels['I3'], 410)])
wire([(channels['I3'], 235), (560, 235)])

for name, y in [('I1', 150), ('I2', 210), ('I3', 270)]:
    dot(channels[name], y)

for y in (145, 190, 235):
    dot(channels[{'145': 'I1', '190': 'I2', '235': 'I3'}[str(y)]], y)

dot(channels['I2'], 300)
dot(channels['I3'], 340)
dot(channels['I3'], 410)

text(832, 175, 'V')
text(832, 325, 'A1')
text(832, 395, 'A0')

parts.append('</svg>')
open('schematic.svg', 'w', encoding='utf-8').write('\n'.join(parts))
print('schematic.svg')
