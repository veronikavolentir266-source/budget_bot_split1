import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import pandas as pd
from core.storage import CATEGORIES_FILE, BALANCES_FILE, ENCODING


def build_report(user_id, month):
    cats = pd.read_csv(CATEGORIES_FILE, encoding=ENCODING)
    cats = cats[cats["user_id"] == user_id]

    bal = pd.read_csv(BALANCES_FILE, encoding=ENCODING)
    bal = bal[(bal["user_id"] == user_id) & (bal["month"] == month)]
    names, limits, spents = [], [], []
    for _, row in cats.iterrows():
        names.append(row["category"])
        limits.append(int(row["limit"]))
        found = bal[bal["category"] == row["category"]]["spent"]
        spents.append(int(found.iloc[0]) if len(found) > 0 else 0)

    # --- Текстовое сообщение ---
    lines = ["Итоги за " + month + ":", ""]
    for name, limit, spent in zip(names, limits, spents):
        left = limit - spent
        if left >= 0:
            lines.append(name + ": " + str(spent) + " из " + str(limit) + " руб. (осталось " + str(left) + ")")
        else:
            lines.append(name + ": " + str(spent) + " из " + str(limit) + " руб. (превышено на " + str(-left) + ")")
    lines.append("")
    lines.append("Всего потрачено: " + str(sum(spents)) + " руб. из " + str(sum(limits)) + " руб.")
    text = "\n".join(lines)

    if sum(spents) == 0:
        return text, None

    total = sum(spents)
    pie_names = [name for name, spent in zip(names, spents) if spent > 0]
    pie_values = [spent for spent in spents if spent > 0]
    palette = ["#8066B3", "#64A6BE", "#E7A47D", "#82B9A1",
               "#D9A5C5", "#D6B45E", "#8293C7", "#B4B9A3"]
    percents = [spent / limit * 100 for spent, limit in zip(spents, limits)]

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(9, 5 + 0.8 * len(names)),
        gridspec_kw={"height_ratios": [max(3, 0.3 * len(pie_names)), max(2, 0.8 * len(names))]},
        facecolor="#F8F9FC"
    )
    try:

        wedges, _ = ax1.pie(
            pie_values, startangle=90,
            colors=[palette[i % len(palette)] for i in range(len(pie_values))],
            wedgeprops={"width": 0.36, "edgecolor": "#F8F9FC"}
        )
        ax1.text(0, 0.08, f"{total:,} ₽".replace(",", " "),
                 ha="center", va="center", fontsize=17, fontweight="bold")
        ax1.text(0, -0.15, "Всего потрачено", ha="center", fontsize=10)
        ax1.set_title("Структура расходов", fontsize=15, pad=12)
        labels = [f"{name} — {spent / total:.1%}"
                  for name, spent in zip(pie_names, pie_values)]
        ax1.legend(wedges, labels, loc="center left",
                   bbox_to_anchor=(1, 0.5), frameon=False)


        ax2.set_facecolor("#F8F9FC")
        xmax = max(125, max(percents) * 1.08)
        for i, (name, limit, spent, percent) in enumerate(
                zip(names, limits, spents, percents)):
            if percent > 100:
                color = "#DB6868"
            elif percent >= 80:
                color = "#E7A47D"
            elif percent >= 50:
                color = "#D6B45E"
            else:
                color = "#65AC8C"

            ax2.barh(i, 100, height=0.25, color="#E5E7ED")
            ax2.barh(i, percent, height=0.25, color=color)
            ax2.text(0, i - 0.27, name, fontsize=11, fontweight="bold")
            ax2.text(xmax, i - 0.27,
                     f"{spent} / {limit} ₽  ({percent:.0f}%)",
                     ha="right", fontsize=10, color=color)

        ax2.axvline(100, color="#9CA3AF", linestyle="--", linewidth=1)
        ax2.set_xlim(0, xmax)
        ax2.set_ylim(len(names) - 0.5, -0.65)
        ax2.set_yticks([])
        ax2.set_xticks([0, 50, 100], ["0%", "50%", "100%"])
        ax2.set_title("Использование бюджета", fontsize=15, pad=15)
        ax2.tick_params(axis="x", length=0)
        for spine in ax2.spines.values():
            spine.set_visible(False)

        fig.tight_layout(pad=2)
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
        buffer.seek(0)
        return text, buffer
    finally:
        plt.close(fig)

