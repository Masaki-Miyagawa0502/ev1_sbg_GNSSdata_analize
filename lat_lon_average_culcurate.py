import json
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from pathlib import Path

### ev1及びsbgのGNSS信号ステータス名を設定 ###
ev1_signal_status = "fix_mode"
sbg_signal_status = "position_type"

### 計算したいデータ項目を抽出する ###
with open("config/lat_lon_evaluate_key.json", "r", encoding="utf-8") as data_jsonfile:
    data_jsondata = json.load(data_jsonfile)
data = list(data_jsondata.values())
lat_key = next((key for key in data if key.lower().startswith("lat")), None)
lon_key = next((key for key in data if key.lower().startswith("lon")), None)
if lat_key is None or lon_key is None:
    raise ValueError("lat_lon_evaluate_key.json must include latitude and longitude fields.")

### EV1及びSBGのcsvファイルを読み込む ###
with open("config/ev1_csv.json", "r", encoding="utf-8") as ev1_csv_jsonfile:
    ev1_csv = list(json.load(ev1_csv_jsonfile).values())
with open("config/sbg_csv.json", "r", encoding="utf-8") as sbg_csv_jsonfile:
    sbg_csv = list(json.load(sbg_csv_jsonfile).values())
with open("config/sbg_rtk_csv.json", "r", encoding="utf-8") as sbg_rtk_csv_jsonfile:
    sbg_rtk_csv = list(json.load(sbg_rtk_csv_jsonfile).values())

### 結果(グラフ)の保存先 ###
with open("config/output.json", "r", encoding="utf-8") as output_jsonfile:
    output_jsondata = json.load(output_jsonfile)
output_dir = Path(next(iter(output_jsondata.values())))

### EV1及びSBGの平均値、ばらつきを格納する配列を作成 ###
ev1_average = {}
ev1_1signa_variance = {}
ev1_3sigma_variance = {}
ev1_ave_sat_num = []
ev1_max_sat_num = []
ev1_min_sat_num = []
ev1_valid_csv_nums = []
for csv_num in range(len(ev1_csv)):
    ev1_average[csv_num] = {}
    ev1_1signa_variance[csv_num] = {}
    ev1_3sigma_variance[csv_num] = {}
    for key in data:
        if key != "svnum":
            ev1_average[csv_num][key] = []
            ev1_1signa_variance[csv_num][key] = []
            ev1_3sigma_variance[csv_num][key] = []

sbg_average = {}
sbg_1sigma_variance = {}
sbg_3sigma_variance = {}
sbg_ave_sat_num = []
sbg_max_sat_num = []
sbg_min_sat_num = []
sbg_valid_csv_nums = []
for csv_num in range(len(sbg_csv)):
    sbg_average[csv_num] = {}
    sbg_1sigma_variance[csv_num] = {}
    sbg_3sigma_variance[csv_num] = {}
    for key in data:
        if key != "svnum":
            sbg_average[csv_num][key] = []
            sbg_1sigma_variance[csv_num][key] = []
            sbg_3sigma_variance[csv_num][key] = []

sbg_rtk_average = {}
sbg_rtk_1sigma_variance = {}
sbg_rtk_3sigma_variance = {}
ev1_plot_lat = [[] for _ in ev1_csv]
ev1_plot_lon = [[] for _ in ev1_csv]
sbg_plot_lat = [[] for _ in sbg_csv]
sbg_plot_lon = [[] for _ in sbg_csv]
sbg_rtk_plot_lat = [[] for _ in sbg_rtk_csv]
sbg_rtk_plot_lon = [[] for _ in sbg_rtk_csv]
for csv_num in range(len(sbg_rtk_csv)):
    sbg_rtk_average[csv_num] = {}
    sbg_rtk_1sigma_variance[csv_num] = {}
    sbg_rtk_3sigma_variance[csv_num] = {}
    for key in data:
        if key != "svnum":
            sbg_rtk_average[csv_num][key] = []
            sbg_rtk_1sigma_variance[csv_num][key] = []
            sbg_rtk_3sigma_variance[csv_num][key] = []

### EV1のCSVを読み込む ###
for csv_num in range(len(ev1_csv)):
    with open(ev1_csv[csv_num], newline="", encoding="utf-8-sig") as file:
        csv_data = csv.DictReader(file)
        data_list = list(csv_data)
        fieldnames = csv_data.fieldnames or []

        for row_data in data_list:
            try:
                if float(row_data[ev1_signal_status]) in (49, 50):
                    ev1_plot_lat[csv_num].append(float(row_data[lat_key]))
                    ev1_plot_lon[csv_num].append(float(row_data[lon_key]))
            except (KeyError, TypeError, ValueError):
                continue

        # 衛星数は評価項目JSONの内容に依存させず、CSVのsvnum列から集計する
        if "svnum" not in fieldnames:
            raise ValueError(f"{ev1_csv[csv_num]} に svnum 列がありません。CSVの列名を確認してください。")
        ev1_element = []
        for row_data in data_list:
            try:
                status = float(row_data[ev1_signal_status])
                value = float(row_data["svnum"])
            except (KeyError, TypeError, ValueError):
                continue
            if status in (49, 50):
                ev1_element.append(value)
        if not ev1_element:
            print(f"{ev1_csv[csv_num]} に fix_mode 49/50 のデータがないため、このCSVをスキップします。")
            continue
        ev1_valid_csv_nums.append(csv_num)
        ev1_ave_sat_num.append(float(np.average(ev1_element)))
        ev1_max_sat_num.append(float(np.max(ev1_element)))
        ev1_min_sat_num.append(float(np.min(ev1_element)))

        for key in data:
            if key == "svnum":
                continue
            if key not in fieldnames:
                continue
            ev1_element = []
            for row_data in data_list:
                try:
                    status = float(row_data[ev1_signal_status])
                    value = float(row_data[key])
                except (KeyError, TypeError, ValueError):
                    continue
                if status in (49, 50):
                    ev1_element.append(value)

            if not ev1_element:
                continue
            mean = float(np.average(ev1_element))
            std1 = float(np.std(ev1_element))
            ev1_average[csv_num][key].append(mean)
            ev1_1signa_variance[csv_num][key].append(std1)
            ev1_3sigma_variance[csv_num][key].append(3 * std1)

### SBG単独測位のCSVを読み込む ###
for csv_num in range(len(sbg_csv)):
    with open(sbg_csv[csv_num], newline="", encoding="utf-8-sig") as file:
        csv_data = csv.DictReader(file)
        data_list = list(csv_data)
        fieldnames = csv_data.fieldnames or []

        for row_data in data_list:
            try:
                if float(row_data[sbg_signal_status]) not in (0, 1):
                    sbg_plot_lat[csv_num].append(float(row_data[lat_key]))
                    sbg_plot_lon[csv_num].append(float(row_data[lon_key]))
            except (KeyError, TypeError, ValueError):
                continue

        # 衛星数は評価項目JSONの内容に依存させず、CSVのsvnum列から集計する
        if "svnum" not in fieldnames:
            raise ValueError(f"{sbg_csv[csv_num]} に svnum 列がありません。CSVの列名を確認してください。")
        sbg_element = []
        for row_data in data_list:
            try:
                status = float(row_data[sbg_signal_status])
                value = float(row_data["svnum"])
            except (KeyError, TypeError, ValueError):
                continue
            if status not in (0, 1):
                sbg_element.append(value)
        if not sbg_element:
            print(f"{sbg_csv[csv_num]} に position_type 2 のデータがないため、このCSVをスキップします。")
            continue
        sbg_valid_csv_nums.append(csv_num)
        sbg_ave_sat_num.append(float(np.average(sbg_element)))
        sbg_max_sat_num.append(float(np.max(sbg_element)))
        sbg_min_sat_num.append(float(np.min(sbg_element)))

        for key in data:
            if key == "svnum":
                continue
            if key not in fieldnames:
                continue
            sbg_element = []
            for row_data in data_list:
                try:
                    status = float(row_data[sbg_signal_status])
                    value = float(row_data[key])
                except (KeyError, TypeError, ValueError):
                    continue
                if status not in (0, 1):
                    sbg_element.append(value)

            if not sbg_element:
                continue
            mean = float(np.average(sbg_element))
            std1 = float(np.std(sbg_element))
            sbg_average[csv_num][key].append(mean)
            sbg_1sigma_variance[csv_num][key].append(std1)
            sbg_3sigma_variance[csv_num][key].append(3 * std1)

### SBG RTKのCSVを読み込む ###
for csv_num in range(len(sbg_rtk_csv)):
    with open(sbg_rtk_csv[csv_num], newline="", encoding="utf-8-sig") as file:
        csv_data = csv.DictReader(file)
        data_list = list(csv_data)
        fieldnames = csv_data.fieldnames or []

        # 7が存在すれば7のみ、7がなく6があれば6のみをRTKデータとして使う
        rtk_status_values = set()
        for row_data in data_list:
            try:
                rtk_status_values.add(float(row_data[sbg_signal_status]))
            except (KeyError, TypeError, ValueError):
                continue
        if 7 in rtk_status_values:
            selected_rtk_status = 7
        elif 6 in rtk_status_values:
            selected_rtk_status = 6
        else:
            selected_rtk_status = None

        for row_data in data_list:
            try:
                if selected_rtk_status is not None and float(row_data[sbg_signal_status]) == selected_rtk_status:
                    sbg_rtk_plot_lat[csv_num].append(float(row_data[lat_key]))
                    sbg_rtk_plot_lon[csv_num].append(float(row_data[lon_key]))
            except (KeyError, TypeError, ValueError):
                continue

        for key in data:
            if key == "svnum" or key not in fieldnames:
                continue
            sbg_element = []
            for row_data in data_list:
                try:
                    status = float(row_data[sbg_signal_status])
                    value = float(row_data[key])
                except (KeyError, TypeError, ValueError):
                    continue
                if selected_rtk_status is not None and status == selected_rtk_status:
                    sbg_element.append(value)

            if not sbg_element:
                continue
            mean = float(np.average(sbg_element))
            std1 = float(np.std(sbg_element))
            sbg_rtk_average[csv_num][key].append(mean)
            sbg_rtk_1sigma_variance[csv_num][key].append(std1)
            sbg_rtk_3sigma_variance[csv_num][key].append(3 * std1)

### 表の列 ###
columns = ["ref_lat_average", "ref_lat_1σ", "ref_lat_3σ", "ref_lon_average", "ref_lon_1σ", "ref_lon_3σ", "lat_average", "lat_1σ", "lat_3σ", "lon_average", "lon_1σ", "lon_3σ", "get_satellite_num_ave", "get_satellite_num_max", "get_satellite_num_min"]

### EV1の表作成 ###
if len(ev1_csv) > 0:
    ev1_data = []
    index = []
    for valid_num, csv_num in enumerate(ev1_valid_csv_nums):
        index.append(f"N{csv_num + 1}")
        row = []
        for key in data:
            if key != "svnum":
                row.extend(f"{value:.7f}" for value in sbg_rtk_average[csv_num][key])
                row.extend(f"{value:.7f}" for value in sbg_rtk_1sigma_variance[csv_num][key])
                row.extend(f"{value:.7f}" for value in sbg_rtk_3sigma_variance[csv_num][key])
        for key in data:
            if key != "svnum":
                row.extend(f"{value:.7f}" for value in ev1_average[csv_num][key])
                row.extend(f"{value:.7f}" for value in ev1_1signa_variance[csv_num][key])
                row.extend(f"{value:.7f}" for value in ev1_3sigma_variance[csv_num][key])

        row.extend([f"{ev1_ave_sat_num[valid_num]:.2f}", f"{ev1_max_sat_num[valid_num]:.0f}", f"{ev1_min_sat_num[valid_num]:.0f}"])
        ev1_data.append(row)

    fig, ax = plt.subplots(figsize=(24, 5 + len(ev1_data) * 0.8))
    ax.axis("off")
    table = ax.table(cellText=ev1_data, colLabels=columns, rowLabels=index, loc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(12)
    table.scale(1.2, 2.0)
    table.auto_set_column_width(col=list(range(len(columns))))
    plt.savefig(output_dir / "ev1_latitude_longitude_average_and_variance.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

else:
    print("please input ev-1_csv_file")

### SBGの表作成 ###
if len(sbg_csv) > 0:
    sbg_data = []
    index = []
    for valid_num, csv_num in enumerate(sbg_valid_csv_nums):
        index.append(f"N{csv_num + 1}")
        row = []
        for key in data:
            if key != "svnum":
                row.extend(f"{value:.7f}" for value in sbg_rtk_average[csv_num][key])
                row.extend(f"{value:.7f}" for value in sbg_rtk_1sigma_variance[csv_num][key])
                row.extend(f"{value:.7f}" for value in sbg_rtk_3sigma_variance[csv_num][key])
        for key in data:
            if key != "svnum":
                row.extend(f"{value:.7f}" for value in sbg_average[csv_num][key])
                row.extend(f"{value:.7f}" for value in sbg_1sigma_variance[csv_num][key])
                row.extend(f"{value:.7f}" for value in sbg_3sigma_variance[csv_num][key])
        row.extend([f"{sbg_ave_sat_num[valid_num]:.2f}", f"{sbg_max_sat_num[valid_num]:.0f}", f"{sbg_min_sat_num[valid_num]:.0f}"])
        sbg_data.append(row)

    fig, ax = plt.subplots(figsize=(24, 5 + len(sbg_data) * 0.8))
    ax.axis("off")
    table = ax.table(cellText=sbg_data, colLabels=columns, rowLabels=index, loc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(12)
    table.scale(1.2, 2.0)
    table.auto_set_column_width(col=list(range(len(columns))))
    plt.savefig(output_dir / "sbg_latitude_longitude_average_and_variance.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
#########################################


else:
    print("please input sbg_csv_file")


### 測定回ごとの比較グラフ作成 ###
plot_count = min(len(ev1_csv), len(sbg_csv), len(sbg_rtk_csv))

# 全測定回で同じ軸範囲を使い、目盛り間隔も統一する
all_plot_lat = []
all_plot_lon = []
for csv_num in range(plot_count):
    all_plot_lat.extend(ev1_plot_lat[csv_num])
    all_plot_lat.extend(sbg_plot_lat[csv_num])
    all_plot_lat.extend(sbg_rtk_plot_lat[csv_num])
    all_plot_lon.extend(ev1_plot_lon[csv_num])
    all_plot_lon.extend(sbg_plot_lon[csv_num])
    all_plot_lon.extend(sbg_rtk_plot_lon[csv_num])

if all_plot_lat and all_plot_lon:
    lat_min = min(all_plot_lat)
    lat_max = max(all_plot_lat)
    lon_min = min(all_plot_lon)
    lon_max = max(all_plot_lon)
    lat_padding = (lat_max - lat_min) * 0.2 or 0.000001
    lon_padding = (lon_max - lon_min) * 0.2 or 0.000001
    lat_axis_range = (lat_min - lat_padding, lat_max + lat_padding)
    lon_axis_range = (lon_min - lon_padding, lon_max + lon_padding)

for csv_num in range(plot_count):
    if csv_num not in ev1_valid_csv_nums or csv_num not in sbg_valid_csv_nums or not (ev1_plot_lat[csv_num] and sbg_plot_lat[csv_num] and sbg_rtk_plot_lat[csv_num]):
        print(f"N{csv_num + 1}: グラフに必要な有効座標データがないためスキップします。")
        continue

    fig, ax = plt.subplots(figsize=(9, 7))
    ax.scatter(sbg_rtk_plot_lat[csv_num], sbg_rtk_plot_lon[csv_num], label="SBG RTK", alpha=0.6, s=18)
    ax.scatter(sbg_plot_lat[csv_num], sbg_plot_lon[csv_num], label="SBG single positioning", alpha=0.6, s=18)
    ax.scatter(ev1_plot_lat[csv_num], ev1_plot_lon[csv_num], label="EV-1 single positioning", alpha=0.6, s=18)
    ax.set_xlabel("Latitude", fontsize=18)
    ax.set_ylabel("Longitude", fontsize=18)
    ax.tick_params(axis="both", labelsize=16)
    ax.ticklabel_format(axis="both", style="plain", useOffset=False)
    ax.set_xlim(lat_axis_range)
    ax.set_ylim(lon_axis_range)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=6))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6))
    ax.set_title(f"GNSS comparison (N{csv_num + 1})", fontsize=20)
    ax.legend(loc="best", fontsize=16, framealpha=0.85)
    ax.grid(True)
    plt.savefig(output_dir / f"measurement_N{csv_num + 1}_scatter.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
