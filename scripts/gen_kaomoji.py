#!/usr/bin/env python3
"""Генератор шару EMOJI (колишній KAOMOJI): кожна клавіша друкує емодзі.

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
# 2026-12-10: перестановка. Кути = ❌ (Esc) / ✅ (Enter); домашній ряд під
# пальцями: 🤝 лівий вказівний, 👌 правий вказівний, 👍 правий середній,
# 👀 правий безіменний. Позитивні морди — верхній ряд, решта позитиву —
# домашній; негативні / сльозливі — нижній.
TOP = [
    ("cross", "❌"),        # 0  = Esc
    ("kiss", "😘"),
    ("heart_eyes", "😍"),
    ("joy", "😂"),
    ("smile", "😊"),
    ("grin", "😁"),
    # |
    ("wink", "😉"),
    ("rofl", "🤣"),
    ("smirk", "😏"),
    ("cool", "😎"),
    ("hug", "🤗"),
    ("check", "✅"),        # 12 = Enter
]
HOME = [
    ("tada", "🎉"),
    ("party", "🥳"),
    ("fire", "🔥"),
    ("heart", "❤️"),
    ("handshake", "🤝"),   # 17 лівий вказівний
    ("sparkles", "✨"),
    # |
    ("pray", "🙏"),
    ("ok", "👌"),          # 23 правий вказівний
    ("thumbsup", "👍"),    # 24 правий середній
    ("eyes", "👀"),        # 25 правий безіменний
    ("muscle", "💪"),
    ("clap", "👏"),
]
BOTTOM = [
    ("neutral", "😐"),
    ("eyeroll", "🙄"),
    ("shrug", "🤷"),
    ("thinking", "🤔"),
    ("facepalm", "🤦"),
    ("sweat_smile", "😅"),
    # |
    ("smile_tear", "🥲"),
    ("cry", "😢"),
    ("sob", "😭"),
    ("scream", "😱"),
    ("rage", "😡"),
    ("hundred", "💯"),
]
THUMBS = [
    ("flag_ua", "🇺🇦"),
    ("coffee", "☕"),
    ("sleep", "😴"),
    None,  # 45: тут на базі стоїть &sl GRAPH_ALT
    ("see_no_evil", "🙈"),
    None,
]

# Шар EMOJI_TXT (комбо R+T): ті самі позиції, але друкує текстовий код
# ":fire:" — його самі перетворюють Telegram/Slack/Discord/GitHub на будь-якій ОС.
SHORTCODES = {
    "thumbsup": ":+1:", "hug": ":hugs:", "joy": ":joy:", "sparkles": ":sparkles:",
    "smile": ":blush:", "heart": ":heart:", "smile_tear": ":smiling_face_with_tear:",
    "rage": ":rage:", "pray": ":pray:", "sob": ":sob:", "cry": ":cry:", "fire": ":fire:",
    "check": ":white_check_mark:", "smirk": ":smirk:", "heart_eyes": ":heart_eyes:",
    "shrug": ":shrug:", "wink": ":wink:", "grin": ":grin:", "eyeroll": ":roll_eyes:",
    "facepalm": ":facepalm:", "neutral": ":neutral_face:", "scream": ":scream:",
    "thinking": ":thinking:", "cross": ":x:", "tada": ":tada:", "kiss": ":kissing_heart:",
    "ok": ":ok_hand:", "clap": ":clap:", "handshake": ":handshake:", "muscle": ":muscle:",
    "sweat_smile": ":sweat_smile:", "rofl": ":rofl:", "cool": ":sunglasses:",
    "party": ":partying_face:", "eyes": ":eyes:", "hundred": ":100:",
    "flag_ua": ":flag_ua:", "coffee": ":coffee:", "sleep": ":sleeping:",
    "see_no_evil": ":see_no_evil:",
}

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


def _macros(entries, prefix, header):
    out = [f"/* Згенеровано scripts/gen_kaomoji.py — {header}; не редагувати вручну. */",
           "/ {", "    macros {"]
    for name, text in entries:
        steps = macro_steps(text)
        out += [
            f"        /* {text} */",
            f"        {prefix}_{name}: {prefix}_{name} {{",
            '            compatible = "zmk,behavior-macro";',
            # лише ASCII: Zephyr кладе рядок у C-макрос без лапок (Unicode ламає збірку)
            f'            display-name = "{prefix}: {name}";',
            "            #binding-cells = <0>;",
            "            wait-ms = <8>;",
            "            tap-ms = <8>;",
            "            bindings",
            "                = " + "\n                , ".join(steps),
            "                ;",
            "        };",
        ]
    return "\n".join(out + ["    };", "};", ""])


def _layer(prefix, title):
    def b(e):
        return f"&{prefix}_{e[0]}" if e else "&none"

    left = lambda row: "  ".join(b(e) for e in row[:6])  # noqa: E731
    right = lambda row: "  ".join(b(e) for e in row[6:])  # noqa: E731
    return "\n".join([
        f"/* Згенеровано scripts/gen_kaomoji.py — bindings шару {title}. */",
        f"/* верх */ {left(TOP)}  &trans  {right(TOP)}",
        f"/* дім */ {left(HOME)}  &trans  &trans  &trans  {right(HOME)}",
        f"/* низ */ {left(BOTTOM)}  &trans  &trans  {right(BOTTOM)}",
        "/* тхамби */ " + "  ".join(b(e) for e in THUMBS),
        "",
    ])


def main() -> None:
    entries = [e for e in TOP + HOME + BOTTOM + THUMBS if e]
    names = [n for n, _ in entries]
    assert len(names) == len(set(names)), "дублікати імен"
    assert set(names) == set(SHORTCODES), "SHORTCODES не збігається з шаром"
    assert all(t.isascii() for t in SHORTCODES.values())
    codes = [(n, SHORTCODES[n]) for n in names]

    cfg_dir = ROOT / "config"
    (cfg_dir / "kaomoji.dtsi").write_text(_macros(entries, "km", "емодзі (Ctrl+Shift+U)"), encoding="utf-8")
    (cfg_dir / "kaomoji_layer.dtsi").write_text(_layer("km", "EMOJI"), encoding="utf-8")
    (cfg_dir / "emoji_text.dtsi").write_text(_macros(codes, "sc", "текстові коди :name:"), encoding="utf-8")
    (cfg_dir / "emoji_text_layer.dtsi").write_text(_layer("sc", "EMOJI_TXT"), encoding="utf-8")

    # Підписи для keymap-drawer
    cfg = ROOT / "keymap_drawer.config.yaml"
    text = cfg.read_text(encoding="utf-8")
    begin, end = "    # >>> kaomoji (gen_kaomoji.py)\n", "    # <<< kaomoji\n"
    block = begin
    for name, kao in entries:
        esc = kao.replace("\\", "\\\\").replace('"', '\\"')
        block += f'    "&km_{name}": "{esc}"\n'
    for name, code in codes:
        block += f'    "&sc_{name}": "{code}"\n'
    block += end
    if begin in text:
        pre, rest = text.split(begin, 1)
        text = pre + block + rest.split(end, 1)[1]
    else:
        anchor = "  raw_binding_map:\n"
        assert anchor in text
        text = text.replace(anchor, anchor + block, 1)
    cfg.write_text(text, encoding="utf-8")

    total = sum(len(macro_steps(t)) for _, t in entries + codes)
    print(f"{len(entries) + len(codes)} макросів, {total} кроків; записано kaomoji*.dtsi, emoji_text*.dtsi")


if __name__ == "__main__":
    main()
