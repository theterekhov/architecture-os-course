import math

STEP = 1e-6
DURATION = 1e-3
AMPLITUDE = 5.0
UMIN = 2.0
UMAX = 4.0
LEVEL_HIGH = 5.0
FREQUENCIES = [10000, 5000, 2000]


def triangle(t, frequency, amplitude):
    period = 1.0 / frequency
    phase = (t % period) / period
    return amplitude * (1 - abs(2 * phase - 1))


def logic_output(values, umin, umax, high):
    result = []
    state = 0.0
    for value in values:
        if value > umax:
            state = high
        elif value < umin:
            state = 0.0
        result.append(state)
    return result


def save_svg(path, panels, width=1100, panel_height=250, title=''):
    left, right, top, bottom, gap = 85, 30, 50, 35, 55
    height = top + len(panels) * panel_height + (len(panels) - 1) * gap + bottom
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="DejaVu Sans, sans-serif" font-size="13">',
        '<rect width="100%" height="100%" fill="white"/>',
    ]
    if title:
        parts.append(f'<text x="{width / 2}" y="26" text-anchor="middle" font-size="16">{title}</text>')

    for index, panel in enumerate(panels):
        top_y = top + index * (panel_height + gap)
        bottom_y = top_y + panel_height
        plot_width = width - left - right

        def px(x):
            return left + x / panel['xmax'] * plot_width

        def py(y):
            return bottom_y - y / panel['ymax'] * panel_height

        parts.append(f'<text x="{left}" y="{top_y - 10}" font-weight="bold">{panel["title"]}</text>')
        parts.append(f'<line x1="{left}" y1="{bottom_y}" x2="{width - right}" y2="{bottom_y}" stroke="#333"/>')
        parts.append(f'<line x1="{left}" y1="{top_y}" x2="{left}" y2="{bottom_y}" stroke="#333"/>')

        for tick in range(6):
            x = tick / 5 * panel['xmax']
            parts.append(f'<line x1="{px(x):.1f}" y1="{bottom_y}" x2="{px(x):.1f}" y2="{bottom_y + 5}" stroke="#333"/>')
            parts.append(f'<text x="{px(x):.1f}" y="{bottom_y + 20}" text-anchor="middle">{x:g}</text>')

        yticks = panel.get('yticks') or [tick / 5 * panel['ymax'] for tick in range(6)]
        for y in yticks:
            parts.append(f'<line x1="{left - 5}" y1="{py(y):.1f}" x2="{left}" y2="{py(y):.1f}" stroke="#333"/>')
            parts.append(f'<text x="{left - 9}" y="{py(y) + 4:.1f}" text-anchor="end">{y:g}</text>')

        parts.append(f'<text x="{width / 2}" y="{bottom_y + 33}" text-anchor="middle">'
                     f'{panel.get("xlabel", "t, мс")}</text>')
        parts.append(f'<text x="18" y="{(top_y + bottom_y) / 2:.1f}" transform="rotate(-90 18 '
                     f'{(top_y + bottom_y) / 2:.1f})" text-anchor="middle">{panel.get("ylabel", "U, В")}</text>')

        for y, label, color in panel.get('hlines', []):
            parts.append(f'<line x1="{left}" y1="{py(y):.1f}" x2="{width - right}" y2="{py(y):.1f}" '
                         f'stroke="{color}" stroke-dasharray="6 4"/>')
            parts.append(f'<text x="{width - right - 4}" y="{py(y) - 5:.1f}" text-anchor="end" '
                         f'fill="{color}">{label}</text>')

        for points, color, dash, line_width, label in panel['series']:
            coordinates = ' '.join(f'{px(x):.2f},{py(y):.2f}' for x, y in points)
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
            parts.append(f'<polyline points="{coordinates}" fill="none" stroke="{color}" '
                         f'stroke-width="{line_width}"{dash_attr}/>')

        legend_x = width - right - 160
        legend_height = len(panel['series']) * 18 + 8
        parts.append(f'<rect x="{legend_x - 6}" y="{top_y + 2}" width="150" height="{legend_height}" '
                     f'fill="white" opacity="0.92"/>')
        for number, (_, color, dash, line_width, label) in enumerate(panel['series']):
            y = top_y + 14 + number * 18
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
            parts.append(f'<line x1="{legend_x}" y1="{y}" x2="{legend_x + 28}" y2="{y}" '
                         f'stroke="{color}" stroke-width="{line_width}"{dash_attr}/>')
            parts.append(f'<text x="{legend_x + 34}" y="{y + 4}">{label}</text>')

    parts.append('</svg>')
    with open(path, 'w', encoding='utf-8') as file:
        file.write('\n'.join(parts))


def main():
    panels = []
    for frequency in FREQUENCIES:
        times = [index * STEP for index in range(int(DURATION / STEP) + 1)]
        signal = [triangle(t, frequency, AMPLITUDE) for t in times]
        output = logic_output(signal, UMIN, UMAX, LEVEL_HIGH)

        panels.append({
            'title': f'f = {frequency / 1000:g} кГц',
            'xmax': DURATION * 1000,
            'ymax': 5.5,
            'yticks': [0, 1, 2, 3, 4, 5],
            'xlabel': 't, мс',
            'ylabel': 'U, В',
            'hlines': [(UMIN, '2 В, низ', '#c0392b'), (UMAX, '4 В, верх', '#c0392b')],
            'series': [
                ([(t * 1000, value) for t, value in zip(times, signal)], '#1f5fa8', '', 1.8, 'вход'),
                ([(t * 1000, value) for t, value in zip(times, output)], '#d9822b', '5 3', 1.4, 'выход'),
            ],
        })

    save_svg('signal.svg', panels, title='Треугольный сигнал и выход логического каскада')


if __name__ == '__main__':
    main()
