# Итоговая работа: приоритетный шифратор 4 в 2

Приоритетный шифратор выбирает старший активный вход из четырёх и выдаёт его номер. Вход I3 старший, I0 младший. Выход V показывает, что хотя бы один вход активен.

Уравнения:

- V = I0 или I1 или I2 или I3;
- A1 = I3 или I2;
- A0 = I3 или (не I2 и I1).

Файлы:

- `Терехов_МА.pdf`: итоговый отчёт, 14 пт, отступ 1 см;
- `report.typ`: исходник отчёта;
- `encoder.py`: расчёт выходов, таблица истинности, временные диаграммы;
- `truth_table.md`: таблица истинности;
- `schematic.svg`: принципиальная схема;
- `waveform.svg`: временные диаграммы;
- `make_schematic.py` и `make_report.py`: сборка схемы и отчёта.

Сборка:

```bash
python3 encoder.py
python3 make_schematic.py
python3 make_report.py
typst compile report.typ Терехов_МА.pdf
```

Источники:

1. Harris D., Harris S. Digital Design and Computer Architecture. 2nd ed. Morgan Kaufmann, 2012.
2. Horowitz P., Hill W. The Art of Electronics. 3rd ed. Cambridge University Press, 2015.
3. Texas Instruments. SN74LS148 8-Line to 3-Line Priority Encoders. Datasheet.
