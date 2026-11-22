from datetime import date

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

from common import OUT_DIR, load, setup_font

GROUPS = {
    "鬼泣5": "动作", "剑星": "动作", "浪人崛起": "动作",
    "艾尔登法环": "魂类", "黑神话：悟空": "魂类", "匹诺曹的谎言": "魂类", "黑暗之魂3": "魂类",
    "明末：渊虚之羽": "魂类", "卧龙：苍天陨落": "魂类", "仁王2": "魂类",
    "生化危机9：安魂曲": "对照", "刺客信条：大革命": "对照", "极限竞速：地平线6": "对照",
}


def main():
    df = load()
    missing = set(GROUPS) - set(df["game"].unique())
    assert not missing, f"GROUPS 里这些游戏名在数据里找不到：{missing}"
    df["did_grp"] = df["game"].map(GROUPS)
    df = df.dropna(subset=["did_grp"])
    df["date"] = df["bj"].dt.date
    daily = df.groupby(["did_grp", "game", "date"])["players"].mean().reset_index()
    daily["log_p"] = np.log(daily["players"])

    pre = daily[(daily["date"] >= date(2026, 10, 19)) & (daily["date"] <= date(2026, 10, 28))]
    base = pre.groupby("game")["log_p"].mean()
    daily["rel"] = daily["log_p"] - daily["game"].map(base)

    daily = daily[(daily["date"] >= date(2026, 10, 19)) & (daily["date"] < daily["date"].max())]
    curve = daily.groupby(["date", "did_grp"])["rel"].mean().unstack()
    print(curve.round(3))

    gap = curve[["动作", "魂类"]].sub(curve["对照"], axis=0)

    setup_font()
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(11, 8))
    for col in ["动作", "魂类", "对照"]:
        ax1.plot(curve.index, curve[col], marker="o", label=col)
    ax1.set_title("各组相对发售前的变化（对数）")
    ax1.legend()

    for col in ["动作", "魂类"]:
        ax2.plot(gap.index, gap[col], marker="o", label=f"{col} - 对照")
    ax2.set_title("与对照组的差（每天的差中差）")
    ax2.legend()

    for ax in (ax1, ax2):
        ax.axhline(0, color="gray", linewidth=0.8)
        ax.axvline(date(2026, 10, 29), color="red", linestyle="--")
    ax2.xaxis.set_major_locator(mdates.DayLocator(interval=2, tz="UTC"))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d", tz="UTC"))
    
    OUT_DIR.mkdir(exist_ok=True)
    fig.savefig(OUT_DIR / "11_did.png", dpi=100)
    print("保存", OUT_DIR / "11_did.png")

    post = daily[(daily["date"] >= date(2026, 10, 30)) & (daily["date"] <= date(2026, 11, 12))]
    options = {
        "三款都用": ["刺客信条：大革命", "极限竞速：地平线6", "生化危机9：安魂曲"],
        "去掉刺客信条": ["极限竞速：地平线6", "生化危机9：安魂曲"],
        "去掉生化危机9": ["刺客信条：大革命", "极限竞速：地平线6"],
        "只用地平线6": ["极限竞速：地平线6"],
    }
    for name, controls in options.items():
        c = post[post["game"].isin(controls)]["rel"].mean()
        a = post[post["did_grp"] == "动作"]["rel"].mean() - c
        s = post[post["did_grp"] == "魂类"]["rel"].mean() - c
        print(f"{name}：动作 {a:+.3f}，魂类 {s:+.3f}")


if __name__ == "__main__":
    main()
