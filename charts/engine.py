"""Graphiques Matplotlib et statistiques calculées à partir des seules données fournies."""
import csv
import io
import statistics

TYPES = ("barres", "barres horizontales", "courbes", "aires", "circulaire", "histogramme", "nuage", "boxplot", "heatmap")


def parse(text: str):
    """Première ligne : en-têtes. Ensuite : étiquette puis une ou plusieurs valeurs."""
    sep = ";" if ";" in text else "\t" if "\t" in text else ","
    rows = [r for r in csv.reader(io.StringIO(text.strip()), delimiter=sep) if any(r)]
    if len(rows) < 2 or len(rows[0]) < 2 or len(rows) > 501 or len(rows[0]) > 11:
        raise ValueError("il faut une ligne d'en-têtes puis 1 à 500 lignes, 2 à 11 colonnes")
    names, labels, series = rows[0][1:], [], [[] for _ in rows[0][1:]]
    for n, row in enumerate(rows[1:], 2):
        if len(row) != len(rows[0]):
            raise ValueError(f"ligne {n} : valeur manquante ou en trop")
        labels.append(row[0])
        for i, value in enumerate(row[1:]):
            value = value.strip().replace(" ", "")
            try:
                number = float(value.replace(",", ".") if sep != "," else value)
            except ValueError:
                raise ValueError(f"ligne {n} : « {value} » n'est pas un nombre") from None
            if number - number != 0:
                raise ValueError(f"ligne {n} : valeur non finie")
            series[i].append(number)
    return names, labels, series


def stats(names, series) -> list[dict]:
    out = []
    for name, v in zip(names, series):
        s = {"série": name, "n": len(v), "moyenne": statistics.fmean(v), "médiane": statistics.median(v),
             "mode": statistics.multimode(v)[:3], "min": min(v), "max": max(v)}
        if len(v) > 1:
            s["variance (échantillon)"] = statistics.variance(v)
            s["écart-type"] = statistics.stdev(v)
        out.append({k: round(x, 4) if isinstance(x, float) else x for k, x in s.items()})
    return out


def draw(kind: str, text: str, title: str = "", xlabel: str = "", ylabel: str = "", fmt: str = "png") -> bytes:
    if kind not in TYPES or fmt not in ("png", "svg", "pdf"):
        raise ValueError("type ou format inconnu")
    names, labels, series = parse(text)
    from matplotlib.figure import Figure
    fig = Figure(figsize=(9, 5.5), layout="constrained")
    ax = fig.subplots()
    x = range(len(labels))
    if kind in ("barres", "barres horizontales"):
        width = 0.8 / len(series)
        for i, v in enumerate(series):
            pos = [p - 0.4 + width * (i + 0.5) for p in x]
            (ax.bar if kind == "barres" else ax.barh)(pos, v, width, label=names[i])
        (ax.set_xticks if kind == "barres" else ax.set_yticks)(x, labels)
    elif kind in ("courbes", "aires"):
        for name, v in zip(names, series):
            ax.plot(x, v, marker="o", label=name)
            if kind == "aires":
                ax.fill_between(x, v, alpha=0.3)
        ax.set_xticks(x, labels)
    elif kind == "circulaire":
        if min(series[0]) < 0 or not sum(series[0]):
            raise ValueError("un diagramme circulaire exige des valeurs positives")
        ax.pie(series[0], labels=labels, autopct="%.1f %%")
    elif kind == "histogramme":
        ax.hist(series, label=names, bins="auto")
    elif kind == "nuage":
        if len(series) < 2:
            raise ValueError("un nuage de points exige deux colonnes de valeurs (x puis y)")
        ax.scatter(series[0], series[1])
        xlabel, ylabel = xlabel or names[0], ylabel or names[1]
    elif kind == "boxplot":
        ax.boxplot(series)
        ax.set_xticks(range(1, len(names) + 1), names)
    else:
        fig.colorbar(ax.imshow(list(zip(*series)), aspect="auto"), ax=ax)
        ax.set_xticks(x, labels)
        ax.set_yticks(range(len(names)), names)
    if len(series) > 1 and kind in ("barres", "barres horizontales", "courbes", "aires", "histogramme"):
        ax.legend()
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    out = io.BytesIO()
    fig.savefig(out, format=fmt, dpi=200)
    return out.getvalue()
