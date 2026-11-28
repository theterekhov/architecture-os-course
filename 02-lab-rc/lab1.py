import random

STEP = 1e-6
DURATION = 1e-3
LOW = 0.0
HIGH = 4.5
T1 = 1e-5
T2 = 2e-5
NOISE_SMALL = 0.1
NOISE_LARGE = 0.3
ZONE_NARROW = (1.5, 3.5)
ZONE_WIDE = (2.0, 4.0)
random.seed(7)


def generator(t, frequency):
    period = 1.0 / frequency
    return HIGH if (t % period) < period / 2 else LOW


def rc_filter(values, tau):
    result = []
    voltage = 0.0
    for value in values:
        voltage = voltage + STEP * (value - voltage) / tau
        result.append(voltage)
    return result


def add_noise(values, amplitude):
    return [max(0.0, value + random.uniform(-amplitude, amplitude)) for value in values]


def logic_output(values, umin, umax):
    result = []
    state = LOW
    for value in values:
        if value > umax:
            state = HIGH
        elif value < umin:
            state = LOW
        result.append(state)
    return result


def save_svg(path, panels, width=1100, panel_height=200, title=''):
    left, right, top, bottom, gap = 85, 30, 50, 35, 50
    height = top + len(panels) * panel_height + (len(panels) - 1) * gap + bottom
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="DejaVu Sans, sans-serif" font-size="12">',
        '<rect width="100%" height="100%" fill="white"/>',
    ]
    if title:
        parts.append(f'<text x="{width / 2}" y="26" text-anchor="middle" font-size="15">{title}</text>')

    for index, panel in enumerate(panels):
        top_y = top + index * (panel_height + gap)
        bottom_y = top_y + panel_height
        plot_width = width - left - right

        def px(x):
            return left + x / panel['xmax'] * plot_width

        def py(y):
            return bottom_y - y / panel['ymax'] * panel_height

        parts.append(f'<text x="{left}" y="{top_y - 8}" font-weight="bold">{panel["title"]}</text>')
        parts.append(f'<line x1="{left}" y1="{bottom_y}" x2="{width - right}" y2="{bottom_y}" stroke="#333"/>')
        parts.append(f'<line x1="{left}" y1="{top_y}" x2="{left}" y2="{bottom_y}" stroke="#333"/>')

        for tick in range(6):
            x = tick / 5 * panel['xmax']
            parts.append(f'<line x1="{px(x):.1f}" y1="{bottom_y}" x2="{px(x):.1f}" y2="{bottom_y + 5}" stroke="#333"/>')
            parts.append(f'<text x="{px(x):.1f}" y="{bottom_y + 19}" text-anchor="middle">{x:g}</text>')

        yticks = panel.get('yticks') or [tick / 5 * panel['ymax'] for tick in range(6)]
        for y in yticks:
            parts.append(f'<line x1="{left - 5}" y1="{py(y):.1f}" x2="{left}" y2="{py(y):.1f}" stroke="#333"/>')
            parts.append(f'<text x="{left - 9}" y="{py(y) + 4:.1f}" text-anchor="end">{y:g}</text>')

        parts.append(f'<text x="{width / 2}" y="{bottom_y + 32}" text-anchor="middle">t, мс</text>')
        parts.append(f'<text x="18" y="{(top_y + bottom_y) / 2:.1f}" transform="rotate(-90 18 '
                     f'{(top_y + bottom_y) / 2:.1f})" text-anchor="middle">U, В</text>')

        for y, label, color in panel.get('hlines', []):
            parts.append(f'<line x1="{left}" y1="{py(y):.1f}" x2="{width - right}" y2="{py(y):.1f}" '
                         f'stroke="{color}" stroke-dasharray="6 4"/>')
            parts.append(f'<text x="{left + 6}" y="{py(y) - 4:.1f}" fill="{color}">{label}</text>')

        for points, color, dash, line_width, label in panel['series']:
            coordinates = ' '.join(f'{px(x):.2f},{py(y):.2f}' for x, y in points)
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
            parts.append(f'<polyline points="{coordinates}" fill="none" stroke="{color}" '
                         f'stroke-width="{line_width}"{dash_attr}/>')

        legend_x = width - right - 175
        legend_height = len(panel['series']) * 16 + 6
        parts.append(f'<rect x="{legend_x - 6}" y="{top_y + 2}" width="170" height="{legend_height}" '
                     f'fill="white" opacity="0.93"/>')
        for number, (_, color, dash, line_width, label) in enumerate(panel['series']):
            y = top_y + 12 + number * 16
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
            parts.append(f'<line x1="{legend_x}" y1="{y}" x2="{legend_x + 24}" y2="{y}" '
                         f'stroke="{color}" stroke-width="{line_width}"{dash_attr}/>')
            parts.append(f'<text x="{legend_x + 30}" y="{y + 4}">{label}</text>')

    parts.append('</svg>')
    with open(path, 'w', encoding='utf-8') as file:
        file.write('\n'.join(parts))


def stages():
    frequency = 10000
    umin, umax = ZONE_WIDE
    times = [index * STEP for index in range(int(DURATION / STEP) + 1)]
    generator_values = [generator(t, frequency) for t in times]
    filtered = rc_filter(generator_values, T1)
    filtered_t2 = rc_filter(generator_values, T2)
    noisy = add_noise(filtered, NOISE_LARGE)
    output = logic_output(noisy, umin, umax)

    panels = [
        {
            'title': '1. Генератор, 10 кГц',
            'xmax': DURATION * 1000, 'ymax': 5, 'yticks': [0, 1, 2, 3, 4, 5],
            'series': [([(t * 1000, value) for t, value in zip(times, generator_values)],
                        '#555555', '', 2.0, 'Y(t)')],
        },
        {
            'title': '2. После RC-цепи, T1 и T2',
            'xmax': DURATION * 1000, 'ymax': 5, 'yticks': [0, 1, 2, 3, 4, 5],
            'series': [
                ([(t * 1000, value) for t, value in zip(times, generator_values)], '#bbbbbb', '', 1.2, 'Y(t)'),
                ([(t * 1000, value) for t, value in zip(times, filtered)], '#1f5fa8', '', 1.8, 'T1 = 10 мкс'),
                ([(t * 1000, value) for t, value in zip(times, filtered_t2)], '#2e8b57', '6 3', 1.6, 'T2 = 20 мкс'),
            ],
        },
        {
            'title': '3. Вход логического каскада с помехой A = 0,3 В',
            'xmax': DURATION * 1000, 'ymax': 5, 'yticks': [0, 1, 2, 3, 4, 5],
            'series': [
                ([(t * 1000, value) for t, value in zip(times, filtered)], '#bbbbbb', '', 1.2, 'без помехи'),
                ([(t * 1000, value) for t, value in zip(times, noisy)], '#b03a2e', '', 1.0, 'с помехой'),
            ],
        },
        {
            'title': '4. Выход логического каскада, зона 2..4 В',
            'xmax': DURATION * 1000, 'ymax': 5, 'yticks': [0, 1, 2, 3, 4, 5],
            'hlines': [(umin, '2 В', '#c0392b'), (umax, '4 В', '#c0392b')],
            'series': [
                ([(t * 1000, value) for t, value in zip(times, noisy)], '#bbbbbb', '', 1.0, 'вход'),
                ([(t * 1000, value) for t, value in zip(times, output)], '#d9822b', '5 3', 1.6, 'выход'),
            ],
        },
    ]
    save_svg('stages.svg', panels, panel_height=190, title='Прохождение сигнала 10 кГц через RC-цепь и логический каскад')


def compare():
    panels = []
    for frequency in (5000, 10000):
        times = [index * STEP for index in range(int(DURATION / STEP) + 1)]
        generator_values = [generator(t, frequency) for t in times]
        filtered = rc_filter(generator_values, T1)
        noisy = add_noise(filtered, NOISE_SMALL)
        output = logic_output(noisy, *ZONE_NARROW)
        panels.append({
            'title': f'{frequency / 1000:g} кГц, T1 = 10 мкс, зона 1,5..3,5 В',
            'xmax': DURATION * 1000, 'ymax': 5, 'yticks': [0, 1, 2, 3, 4, 5],
            'hlines': [(ZONE_NARROW[0], '1,5 В', '#c0392b'), (ZONE_NARROW[1], '3,5 В', '#c0392b')],
            'series': [
                ([(t * 1000, value) for t, value in zip(times, generator_values)], '#bbbbbb', '', 1.2, 'Y(t)'),
                ([(t * 1000, value) for t, value in zip(times, noisy)], '#1f5fa8', '', 1.2, 'вход'),
                ([(t * 1000, value) for t, value in zip(times, output)], '#d9822b', '5 3', 1.6, 'выход'),
            ],
        })
    save_svg('frequencies.svg', panels, panel_height=250, title='Влияние частоты сигнала')


if __name__ == '__main__':
    stages()
    compare()
