import json
import csv
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ev1及びsbgのGNSS信号ステータス名を設定
ev1_signal_status = "fix_mode"
sbg_signal_status = "position_type"

# ev1及びSBGのcsvファイルを読み込む
with open("config/ev1_csv.json", "r", encoding="utf-8") as ev1_csv_jsonfile:
    ev1_csv = list(json.load(ev1_csv_jsonfile).values())
with open("config/sbg_csv.json", "r", encoding="utf-8") as sbg_csv_jsonfile:
    sbg_csv = list(json.load(sbg_csv_jsonfile).values())

# ev1及びsbgのtime_to_fix時間を格納する配列
ev1_first_time_fix = []
sbg_first_time_fix = []

# ev1及びsbgの抽出データ項目リスト
with open("config/ev1_first_time_key.json", "r", encoding="utf-8") as ev1_key_jsonfile:
    ev1_key = list(json.load(ev1_key_jsonfile).values())
with open("config/sbg_first_time_key.json", "r", encoding="utf-8") as sbg_key_jsonfile:
    sbg_key = list(json.load(sbg_key_jsonfile).values())

# 結果（グラフ）の保存先
with open("config/output.json", "r", encoding="utf-8") as output_jsonfile:
    output_jsondata = json.load(output_jsonfile)
output_dir = Path(next(iter(output_jsondata.values())))

# EV1のCSVを読み込む
for csv_num in range(len(ev1_csv)):
    with open(ev1_csv[csv_num], newline="", encoding="utf-8-sig") as file:
        csv_data = csv.DictReader(file)
        data_list = list(csv_data)
        fieldnames = csv_data.fieldnames or []
        initial_flag = False
        stable_flag = False
        initial_time = None
        now_time = None

        # 初期のタイムスタンプを0とする、timestampの1行目
        for key in ev1_key:
            if key not in fieldnames:
                continue
            for row_data in data_list:
                status = float(row_data[ev1_signal_status])

                if initial_flag is False and status == 16:
                    initial_time = row_data[key]
                    initial_flag = True

                if stable_flag is False and status == 16:
                    now_time = row_data[key]
                elif initial_flag:
                    stable_flag = True
                    break

    if initial_time is not None and now_time is not None:
        fix_time = (float(now_time) - float(initial_time)) / (10 ** 3)
    else:
        fix_time = float("nan")

    ev1_first_time_fix.append(fix_time)

# SBGのCSVを読み込む
for csv_num in range(len(sbg_csv)):
    with open(sbg_csv[csv_num], newline="", encoding="utf-8-sig") as file:
        csv_data = csv.DictReader(file)
        data_list = list(csv_data)
        fieldnames = csv_data.fieldnames or []
        initial_flag = False
        stable_flag = False
        initial_time = None
        stable_time = None

        # position_typeが0または1になった時刻から、2になった時刻までを計測
        # position_typeが2になる前にタイムスタンプが減少したら、initial時刻を更新
        for key in sbg_key:
            if key not in fieldnames:
                continue

            previous_time = None
            for row_data in data_list:
                status = float(row_data[sbg_signal_status])
                current_time = float(row_data[key])

                if previous_time is not None and current_time < previous_time:
                    if stable_flag is False:
                        initial_time = current_time
                        initial_flag = True

                if initial_flag is False and status in (0, 1):
                    initial_time = current_time
                    initial_flag = True

                if initial_flag and status == 2:
                    stable_time = current_time
                    stable_flag = True
                    break

                previous_time = current_time

            if stable_flag:
                break

    if initial_time is not None and stable_time is not None:
        fix_time = (float(stable_time) - float(initial_time)) / (10 ** 6)
    else:
        fix_time = float("nan")

    sbg_first_time_fix.append(fix_time)

# EV1表の作成
columns = ["time_to_first_fix"]
if len(ev1_csv) > 0:
    index = []
    for csv_num in range(len(ev1_csv)):
        index.append(f"N{csv_num + 1}")

    fig, ax = plt.subplots()
    ax.axis("off")
    ax.table(
        cellText=[ev1_first_time_fix],
        colLabels=index,
        rowLabels=columns,
        loc="center",
    )
    plt.savefig(output_dir / "ev1_first_time_fix", dpi=300, bbox_inches="tight")
    plt.close(fig)

# SBGの表作成
if len(sbg_csv) > 0:
    index = []
    for csv_num in range(len(sbg_csv)):
        index.append(f"N{csv_num + 1}")

    fig, ax = plt.subplots()
    ax.axis("off")
    ax.table(
        cellText=[sbg_first_time_fix],
        colLabels=index,
        rowLabels=columns,
        loc="center",
    )
    plt.savefig(output_dir / "sbg_first_time_fix", dpi=300, bbox_inches="tight")
    plt.close(fig)