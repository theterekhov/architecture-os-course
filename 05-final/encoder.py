COMBINATIONS = [
    (0, 0, 0, 0),
    (0, 0, 0, 1),
    (0, 0, 1, 0),
    (0, 0, 1, 1),
    (0, 1, 0, 0),
    (0, 1, 0, 1),
    (0, 1, 1, 0),
    (0, 1, 1, 1),
    (1, 0, 0, 0),
    (1, 0, 0, 1),
    (1, 0, 1, 0),
    (1, 0, 1, 1),
    (1, 1, 0, 0),
    (1, 1, 0, 1),
    (1, 1, 1, 0),
    (1, 1, 1, 1),
]

SEQUENCE = [
    (0, 0, 0, 0),
    (0, 0, 0, 1),
    (0, 0, 1, 1),
    (0, 1, 0, 0),
    (0, 1, 1, 0),
    (1, 0, 0, 0),
    (1, 1, 0, 0),
    (1, 1, 1, 1),
    (0, 0, 0, 0),
]

SIGNALS = ['I0', 'I1', 'I2', 'I3', 'A1', 'A0', 'V']


def encode(i3, i2, i1, i0):
    valid = i3 or i2 or i1 or i0
    a1 = i3 or i2
    a0 = i3 or (i1 and not i2)
    return int(a1), int(a0), int(valid)


def truth_table():
    lines = ['| I3 | I2 | I1 | I0 | A1 | A0 | V |', '|---|---|---|---|---|---|---|']
    for i3, i2, i1, i0 in COMBINATIONS:
        a1, a0, valid = encode(i3, i2, i1, i0)
        lines.append(f'| {i3} | {i2} | {i1} | {i0} | {a1} | {a0} | {valid} |')
    return '\n'.join(lines)


def waveform_svg(path):
    left, right, top = 90, 40, 50
    row_height = 32
    width = 900
    height = top + row_height * len(SIGNALS) + 70
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="DejaVu Sans, sans-serif" font-size="12">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{width / 2}" y="26" text-anchor="middle" font-size="15">'
        'Временные диаграммы приоритетного шифратора</text>',
    ]

    plot_width = width - left - right
    step_width = plot_width / len(SEQUENCE)
    row_tops = {}

    for index, name in enumerate(SIGNALS):
        row_tops[name] = top + index * row_height

    def x_pos(step_index):
        return left + step_index * step_width

    def y_level(name, level):
        return row_tops[name] + (0 if level else row_height - 10)

    for index in range(len(SEQUENCE) + 1):
        x = x_pos(index)
        parts.append(f'<line x1="{x:.1f}" y1="{top - 10}" x2="{x:.1f}" '
                     f'y2="{top + len(SIGNALS) * row_height}" stroke="#dddddd"/>')
        if index < len(SEQUENCE):
            parts.append(f'<text x="{x + step_width / 2:.1f}" y="{height - 30}" '
                         f'text-anchor="middle">{index + 1}</text>')

    for name in SIGNALS:
        parts.append(f'<text x="{left - 12}" y="{y_level(name, 1) + 4}" text-anchor="end">{name}</text>')
        values = []
        for i3, i2, i1, i0 in SEQUENCE:
            a1, a0, valid = encode(i3, i2, i1, i0)
            values.append({'I0': i0, 'I1': i1, 'I2': i2, 'I3': i3,
                           'A1': a1, 'A0': a0, 'V': valid}[name])
        points = []
        for index, value in enumerate(values):
            x1 = x_pos(index)
            x2 = x_pos(index + 1)
            points.append((x1, y_level(name, value)))
            points.append((x2, y_level(name, value)))
            if index + 1 < len(values) and values[index + 1] != value:
                points.append((x2, y_level(name, values[index + 1])))
        coordinates = ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)
        parts.append(f'<polyline points="{coordinates}" fill="none" stroke="#1f4e79" stroke-width="1.8"/>')

    parts.append(f'<text x="{width / 2}" y="{height - 8}" text-anchor="middle">номер такта</text>')
    parts.append('</svg>')
    with open(path, 'w', encoding='utf-8') as file:
        file.write('\n'.join(parts))


def main():
    table = truth_table()
    print(table)
    with open('truth_table.md', 'w', encoding='utf-8') as file:
        file.write(table + '\n')
    waveform_svg('waveform.svg')
    print('\nСхема и таблица сохранены в truth_table.md и waveform.svg')


if __name__ == '__main__':
    main()
