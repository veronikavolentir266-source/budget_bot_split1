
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

    fig, ax = plt.subplots(figsize=(8, 5))

    positions = list(range(len(names)))
    width = 0.4

    ax.bar(
        [p - width / 2 for p in positions],
        limits,
        width,
        label="Бюджет",
        color="#900020"
    )

    ax.bar(
        [p + width / 2 for p in positions],
        spents,
        width,
        label="Потрачено",
        color="#4a90d9"
    )

    ax.set_xticks(positions)
    ax.set_xticklabels(names, rotation=30, ha="right")
    ax.set_ylabel("Рубли")
    ax.legend()

    fig.tight_layout()

    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=120)
    buffer.seek(0)

    plt.close(fig)

    return text, buffer


