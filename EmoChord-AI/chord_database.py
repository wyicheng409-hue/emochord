"""Guitar chord fingering database and diagram rendering."""
CHORD_SHAPES = {
    # Major
    "C": "x32010", "D": "xx0232", "E": "022100", "F": "133211",
    "G": "320003", "A": "x02220", "B": "x24442",
    # Minor
    "Cm": "x35543", "Dm": "xx0231", "Em": "022000", "Fm": "133111",
    "Gm": "355333", "Am": "x02210", "Bm": "x24432",
    # Dominant 7
    "C7": "x32310", "D7": "xx0212", "E7": "020100", "F7": "131211",
    "G7": "320001", "A7": "x02020", "B7": "x21202",
    # Major 7
    "Cmaj7": "x32000", "Dmaj7": "xx0222", "Emaj7": "021100",
    "Fmaj7": "xx3210", "Gmaj7": "320002", "Amaj7": "x02120",
    "Bmaj7": "x24342",
    # Minor 7
    "Cm7": "x35343", "Dm7": "xx0211", "Em7": "022030",
    "Fm7": "131111", "Gm7": "353333", "Am7": "x02010",
    "Bm7": "x20202",
    # Suspended and add chords
    "Asus2": "x02200", "Asus4": "x02230", "Dsus2": "xx0230",
    "Dsus4": "xx0233", "Esus4": "022200", "Gsus4": "330013",
    "Cadd9": "x32033", "Dadd9": "xx0230", "Eadd9": "024100",
    "Gadd9": "300203", "Aadd9": "x02420",
    # Diminished and augmented
    "Bdim": "x2343x", "Adim": "x0121x", "Ddim": "xx0101",
    "Caug": "x32110", "Eaug": "032110",
}


def validate_chord_database():
    errors = []
    for chord, shape in CHORD_SHAPES.items():
        if len(shape) != 6:
            errors.append(f"{chord}: 指法必須有六個字元")
        elif any(char not in "0123456789x" for char in shape):
            errors.append(f"{chord}: 包含不合法的指法字元")
    if errors:
        raise ValueError("和弦資料庫格式錯誤：" + "; ".join(errors))
    return True


def format_chord_tab(chords):
    """Return simple six-string fingering lines for each chord."""
    lines = ["標準調弦：E A D G B e（由低音弦到高音弦）"]
    for chord in chords:
        shape = CHORD_SHAPES.get(chord)
        if shape is None:
            lines.append(f"{chord}：目前不支援，資料庫沒有指法。")
            continue
        lines.extend([
            f"[{chord}]",
            "e|--" + shape[5] + "--",
            "B|--" + shape[4] + "--",
            "G|--" + shape[3] + "--",
            "D|--" + shape[2] + "--",
            "A|--" + shape[1] + "--",
            "E|--" + shape[0] + "--",
            "",
        ])
    return "\n".join(lines)


def draw_chord_image(chords, filename):
    """Draw chord diagrams and save them to filename."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    unsupported = [ch for ch in chords if ch not in CHORD_SHAPES]
    if unsupported:
        raise ValueError(f"資料庫不支援這些和弦：{unsupported}")

    fig, axes = plt.subplots(1, len(chords), figsize=(3 * len(chords), 4))
    if len(chords) == 1:
        axes = [axes]
    for ax, chord in zip(axes, chords):
        shape = CHORD_SHAPES[chord]
        for x in range(6):
            ax.plot([x, x], [0, 5], color="black", linewidth=1.5)
        for y in range(6):
            ax.plot([0, 5], [y, y], color="black", linewidth=1.5)
        ax.set_title(chord, fontsize=18, pad=16)
        for string_index, fret in enumerate(shape):
            if fret == "x":
                ax.text(string_index, -0.35, "X", ha="center", va="center")
            elif fret == "0":
                ax.text(string_index, -0.35, "O", ha="center", va="center")
            else:
                ax.scatter(string_index, int(fret) - 0.5, s=150,
                           color="black", zorder=5)
        ax.set_xlim(-0.5, 5.5)
        ax.set_ylim(5.5, -0.7)
        ax.set_aspect("equal")
        ax.axis("off")
    plt.tight_layout()
    fig.savefig(filename, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return filename


validate_chord_database()
