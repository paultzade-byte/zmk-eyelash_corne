#!/usr/bin/env python3
"""Генератор шару KAOMOJI: кожна клавіша друкує цілий текстовий смайлик.

ZMK не вміє Unicode напряму, тож кожен символ макроса:
  * ASCII  -> звичайна клавіша (US-розкладка ОС, з Shift за потреби);
  * інше   -> Ctrl+Shift+U, hex-код, Space (IBus/GTK Unicode input на Linux;
              коди складників — ~/Desktop/codes_and_emoї.txt).
Тому шар працює лише коли мова ОС = латиниця (на CYR комбо вимкнене).

Пише config/kaomoji.dtsi (макроси) і config/kaomoji_layer.dtsi (bindings шару),
а також оновлює підписи в keymap_drawer.config.yaml між маркерами.
Запуск:  python3 scripts/gen_kaomoji.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Розкладка шару (позиції як у keymap: 6 лівих колонок | 6 правих).
# None = &none. Тхамби: 42 43 44 | 45 46 47 (45 лишаю порожнім).
TOP = [
    ("geek_gear", "⚙"),
    ("hug", "(づ｡◕‿‿◕｡)づ"),
    ("joy", "٩(◕‿◕)۶"),
    ("sparkle", "(ﾉ◕ヮ◕)ﾉ*:･ﾟ✧"),
    ("flower", "(◕‿◕✿)"),
    ("love", "♥‿♥"),
    # |
    ("tears", "ಥ_ಥ"),
    ("rage_flip", "(ノಠ益ಠ)ノ彡┻━┻"),
    ("unflip", "┬─┬ノ( º _ ºノ)"),
    ("sob", "(╥﹏╥)"),
    ("pout", "(｡•́︿•̀｡)"),
    ("geek_radiation", "☢"),
]
HOME = [
    ("geek_swords", "⚔"),
    ("lenny", "( ͡° ͜ʖ ͡°)"),
    ("bear", "ʕ•ᴥ•ʔ"),
    ("shrug", "¯\\_(ツ)_/¯"),
    ("smug", "(¬‿¬)"),
    ("blush", "(*^‿^*)"),
    # |
    ("whatever", "┐(´д`)┌"),
    ("flip", "(╯°□°)╯︵ ┻━┻"),
    ("disapprove", "ಠ_ಠ"),
    ("wtf", "(⊙_☉)"),
    ("meh", "(￣ー￣)"),
    ("geek_biohazard", "☣"),
]
BOTTOM = [
    ("geek_comet", "☄"),
    ("pet", "(ᵔᴥᵔ)"),
    ("point_r", "(☞ﾟヮﾟ)☞"),
    ("point_l", "☜(ﾟヮﾟ☜)"),
    ("give", "༼ つ ◕_◕ ༽つ"),
    ("flex", "ᕦ(ò_óˇ)ᕤ"),
    # |
    ("shrug2", "¯\\(°_o)/¯"),
    ("fight", "(ง'̀-'́)ง"),
    ("cool", "(⌐■_■)"),
    ("dance", "~(˘▾˘~)"),
    ("stare", "ʘ‿ʘ"),
    ("geek_alembic", "⚗"),
]
THUMBS = [
    ("geek_benzene", "⌬"),
    ("geek_play", "⏵"),
    ("geek_lan", "🖧"),
    None,  # 45: тут на базі стоїть &sl GRAPH_ALT
    ("geek_retro_pc", "🖳"),
    None,
]

# US ASCII -> (keycode, shift)
_PLAIN = {
    " ": "SPACE", "-": "MINUS", "=": "EQUAL", "[": "LBKT", "]": "RBKT",
    "\\": "BSLH", ";": "SEMI", "'": "SQT", "`": "GRAVE", ",": "COMMA",
    ".": "DOT", "/": "FSLH",
}
_SHIFTED = {
    "!": "N1", "@": "N2", "#": "N3", "$": "N4", "%": "N5", "^": "N6",
    "&": "N7", "*": "N8", "(": "N9", ")": "N0", "_": "MINUS", "+": "EQUAL",
    "{": "LBKT", "}": "RBKT", "|": "BSLH", ":": "SEMI", '"': "SQT",
    "~": "GRAVE", "<": "COMMA", ">": "DOT", "?": "FSLH",
}


def ascii_key(ch: str) -> str | None:
    if "a" <= ch <= "z":
        return ch.upper()
    if "A" <= ch <= "Z":
        return f"LS({ch})"
    if "0" <= ch <= "9":
        return f"N{ch}"
    if ch in _PLAIN:
        return _PLAIN[ch]
    if ch in _SHIFTED:
        return f"LS({_SHIFTED[ch]})"
    return None


def macro_steps(text: str) -> list[str]:
    steps = []
    for ch in text:
        k = ascii_key(ch)
        if k:
            steps.append(f"<&macro_tap &kp {k}>")
            continue
        hexcode = f"{ord(ch):x}"
        steps += [
            "<&macro_press &kp LCTRL &kp LSHFT>",
            "<&macro_tap &kp U>",
            "<&macro_release &kp LSHFT &kp LCTRL>",
            "<&macro_tap " + " ".join(f"&kp {ascii_key(d)}" for d in hexcode) + ">",
            "<&macro_tap &kp SPACE>",
        ]
    return steps


def dts_str(text: str) -> str:
    """Рядок для devicetree: екрануємо \\ і \"."""
    return text.replace("\\", "\\\\").replace('"', '\\"')


def main() -> None:
    entries = [e for e in TOP + HOME + BOTTOM + THUMBS if e]
    names = [n for n, _ in entries]
    assert len(names) == len(set(names)), "дублікати імен"

    out = [
        "/* Згенеровано scripts/gen_kaomoji.py — не редагувати вручну. */",
        "/ {",
        "    macros {",
    ]
    for name, text in entries:
        steps = macro_steps(text)
        out += [
            f"        /* {text} */",
            f"        km_{name}: km_{name} {{",
            '            compatible = "zmk,behavior-macro";',
            f'            display-name = "km: {dts_str(text)}";',
            "            #binding-cells = <0>;",
            "            wait-ms = <8>;",
            "            tap-ms = <8>;",
            "            bindings",
            "                = " + "\n                , ".join(steps),
            "                ;",
            "        };",
        ]
    out += ["    };", "};", ""]
    (ROOT / "config/kaomoji.dtsi").write_text("\n".join(out), encoding="utf-8")

    def b(e):
        return f"&km_{e[0]}" if e else "&none"

    left = lambda row: "  ".join(b(e) for e in row[:6])
    right = lambda row: "  ".join(b(e) for e in row[6:])
    layer = [
        "/* Згенеровано scripts/gen_kaomoji.py — bindings шару KAOMOJI. */",
        f"/* верх */ {left(TOP)}  &trans  {right(TOP)}",
        f"/* дім */ {left(HOME)}  &trans  &trans  &trans  {right(HOME)}",
        f"/* низ */ {left(BOTTOM)}  &trans  &trans  {right(BOTTOM)}",
        "/* тхамби */ " + "  ".join(b(e) for e in THUMBS),
        "",
    ]
    (ROOT / "config/kaomoji_layer.dtsi").write_text("\n".join(layer), encoding="utf-8")

    # Підписи для keymap-drawer
    cfg = ROOT / "keymap_drawer.config.yaml"
    text = cfg.read_text(encoding="utf-8")
    begin, end = "    # >>> kaomoji (gen_kaomoji.py)\n", "    # <<< kaomoji\n"
    block = begin
    for name, kao in entries:
        esc = kao.replace("\\", "\\\\").replace('"', '\\"')
        block += f'    "&km_{name}": "{esc}"\n'
    block += end
    if begin in text:
        pre, rest = text.split(begin, 1)
        text = pre + block + rest.split(end, 1)[1]
    else:
        anchor = "  raw_binding_map:\n"
        assert anchor in text
        text = text.replace(anchor, anchor + block, 1)
    cfg.write_text(text, encoding="utf-8")

    total = sum(len(macro_steps(t)) for _, t in entries)
    print(f"{len(entries)} макросів, {total} кроків; записано kaomoji.dtsi, kaomoji_layer.dtsi")


if __name__ == "__main__":
    main()
