#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
单独导出每个图表为 HTML 文件，样式与原大屏完全一致。
"""

import pandas as pd
from pyecharts import options as opts
from pyecharts.charts import Bar, Line, Pie, Funnel, HeatMap
from pyecharts.commons.utils import JsCode

# ====================== 配置 ======================
# 直接读取同文件夹下的CSV文件，无绝对路径
DATA_PATH = "aac_shelter_outcomes_清洗版.csv"
df = pd.read_csv(DATA_PATH, encoding="utf-8")

ZH_MAP = {
    "Dog": "犬类", "Cat": "猫类", "Other": "其他动物", "Bird": "鸟类", "Livestock": "家畜",
    "Male": "雄性", "Female": "雌性", "Unknown": "未知",
    "Adoption": "领养", "Transfer": "转移", "Return to Owner": "归还主人",
    "Euthanasia": "安乐死", "Died": "死亡", "Rto-Adopt": "归还后领养",
    "Disposal": "处置", "Missing": "失踪", "Relocate": "迁移",
    "Baby": "幼龄", "Young": "青年", "Adult": "成年", "Senior": "老年",
    "Monday": "星期一", "Tuesday": "星期二", "Wednesday": "星期三",
    "Thursday": "星期四", "Friday": "星期五", "Saturday": "星期六", "Sunday": "星期日",
}
COLORS = {
    "bg": "#FFFFFF", "panel": "#F4F6F8", "border": "#E0E0E0",
    "blue": "#3A86FF", "cyan": "#4CC9F0", "green": "#2EC4B6",
    "orange": "#FCA311", "red": "#E15759", "purple": "#B07AA1", "gray": "#ADB5BD",
    "title": "#1F2D3D", "text": "#2F3B52", "subtext": "#6B778C",
}

def zh(x):
    return ZH_MAP.get(str(x), str(x))

# 加载数据
df = pd.read_csv(DATA_PATH)
df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce")
df = df.dropna(subset=["datetime"])
df["hour"] = df["datetime"].dt.hour
df["weekday"] = df["datetime"].dt.day_name()
df["animal_type_zh"] = df["animal_type"].map(zh)
df["sex_simple_zh"] = df["sex_simple"].map(zh)
df["outcome_type_zh"] = df["outcome_type"].map(zh)
df["age_group_zh"] = df["age_group"].map(zh)
df["weekday_zh"] = df["weekday"].map(zh)

def monthly_trend():
    monthly = df.groupby(df["datetime"].dt.to_period("M")).size()
    x = [str(i) for i in monthly.index]
    y = monthly.values.tolist()
    avg = sum(y) / len(y)

    line = (Line(init_opts=opts.InitOpts(width="800px", height="500px", bg_color=COLORS["panel"]))
            .add_xaxis(x)
            .add_yaxis("救助数量", y, is_smooth=True, symbol="circle", symbol_size=6,
                       linestyle_opts=opts.LineStyleOpts(width=3, color="#e56d4e"),
                       itemstyle_opts=opts.ItemStyleOpts(color="#e56d4e"),
                       areastyle_opts=opts.AreaStyleOpts(opacity=0.35, color=JsCode(
                           "new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'#e56d4e'},{offset:1,color:'#E3F2FD'}])")),
                       label_opts=opts.LabelOpts(is_show=False))
            .set_series_opts(markline_opts=opts.MarkLineOpts(
                data=[opts.MarkLineItem(y=avg, name="平均值")],
                linestyle_opts=opts.LineStyleOpts(type_="dashed", color="#FCA311", width=2),
                label_opts=opts.LabelOpts(color=COLORS["text"])),
                markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max", name="峰值"),
                                                        opts.MarkPointItem(type_="min", name="最低")]))
            .set_global_opts(title_opts=opts.TitleOpts(title="月度救助趋势", pos_left="center",
                                                       title_textstyle_opts=opts.TextStyleOpts(color=COLORS["title"], font_size=16, font_weight="bold")),
                             tooltip_opts=opts.TooltipOpts(trigger="axis"),
                             xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45)),
                             legend_opts=opts.LegendOpts(is_show=False)))
    return line

def animal_type_bar():
    counts = df["animal_type_zh"].value_counts()
    animal_colors = ["#264a56", "#248d82", "#b4b87f", "#f1a464", "#e56d4e"]
    bar = Bar(init_opts=opts.InitOpts(width="600px", height="400px", bg_color=COLORS["panel"]))
    bar.add_xaxis(counts.index.tolist())
    bar.add_yaxis("数量", [opts.BarItem(name=name, value=value, itemstyle_opts=opts.ItemStyleOpts(color=animal_colors[i%len(animal_colors)]))
                           for i,(name,value) in enumerate(zip(counts.index.tolist(), counts.values.tolist()))],
                  label_opts=opts.LabelOpts(position="top"))
    bar.set_global_opts(title_opts=opts.TitleOpts(title="动物类型分布", pos_left="center",
                                                  title_textstyle_opts=opts.TextStyleOpts(color=COLORS["title"], font_size=15, font_weight="bold")),
                        legend_opts=opts.LegendOpts(is_show=False),
                        xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(font_size=11)),
                        yaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(font_size=11)))
    return bar

def sex_donut():
    counts = df["sex_simple_zh"].value_counts()
    total = int(counts.sum())
    pie = (Pie(init_opts=opts.InitOpts(width="700px", height="500px", bg_color=COLORS["panel"]))
           .add("", [list(z) for z in zip(counts.index.tolist(), counts.values.tolist())],
                radius=["48%","72%"], center=["50%","55%"], rosetype="radius")
           .set_colors(["#60aa84","#b4b87f","#eabc6b","#f1a464"])
           .set_global_opts(title_opts=opts.TitleOpts(title="性别结构", subtitle=f"总计 {total:,} 条记录",
                                                      pos_left="center", pos_top="2%",
                                                      title_textstyle_opts=opts.TextStyleOpts(color=COLORS["title"], font_size=15, font_weight="bold"),
                                                      subtitle_textstyle_opts=opts.TextStyleOpts(color=COLORS["subtext"], font_size=11)),
                            legend_opts=opts.LegendOpts(orient="vertical", pos_left="2%", pos_top="22%"),
                            tooltip_opts=opts.TooltipOpts(trigger="item", formatter="{b}<br/>数量：{c}<br/>占比：{d}%"))
           .set_series_opts(label_opts=opts.LabelOpts(is_show=True, formatter="{b}\n{d}%", color=COLORS["text"], font_size=11)))
    return pie

def chart_outcome_funnel():
    counts = df["outcome_type_zh"].value_counts().sort_values(ascending=False).head(6)
    total = int(counts.sum())
    max_value = int(counts.max())
    data = [list(z) for z in zip(counts.index.tolist(), counts.values.tolist())]
    funnel = (Funnel(init_opts=opts.InitOpts(width="700px", height="500px", bg_color=COLORS["panel"]))
              .add("救助结果", data, sort_="descending", min_=0, max_=max_value,
                   min_size="10%", max_size="92%", gap=3, pos_left="10%", pos_top="20%", pos_bottom="8%",
                   label_opts=opts.LabelOpts(position="inside", formatter="{b}\n{c}", color="#FFFFFF", font_size=11, font_weight="bold"),
                   tooltip_opts=opts.TooltipOpts(trigger="item", formatter=JsCode(
                       f"function(params){{var total={total}; var percent=(params.value/total*100).toFixed(2); return params.name+'<br/>数量：'+params.value+'<br/>占比：'+percent+'%';}}")))
              .set_colors(["#248d82","#60aa84","#b4b87f","#eabc6b","#e56d4e"])
              .set_global_opts(title_opts=opts.TitleOpts(title="救助结果漏斗", subtitle=f"总计 {total:,} 条记录",
                                                         pos_left="center", pos_top="2%",
                                                         title_textstyle_opts=opts.TextStyleOpts(color=COLORS["title"], font_size=15, font_weight="bold"),
                                                         subtitle_textstyle_opts=opts.TextStyleOpts(color=COLORS["subtext"], font_size=10)),
                               legend_opts=opts.LegendOpts(is_show=False)))
    return funnel

def age_outcome_stack():
    pivot = pd.pivot_table(df, index="age_group_zh", columns="outcome_type_zh", values="animal_id", aggfunc="count", fill_value=0)
    top_cols = pivot.sum().sort_values(ascending=False).head(5).index
    pivot = pivot[top_cols]
    bar = Bar(init_opts=opts.InitOpts(width="800px", height="500px", bg_color=COLORS["panel"]))
    bar.add_xaxis(pivot.index.astype(str).tolist())
    color_list = ["#ec9e59","#dcc992","#7cc0ce","#4098ac","#53999d"]
    for i,col in enumerate(pivot.columns):
        bar.add_yaxis(str(col), pivot[col].tolist(), stack="stack1", itemstyle_opts=opts.ItemStyleOpts(color=color_list[i]), label_opts=opts.LabelOpts(is_show=False))
    bar.set_global_opts(title_opts=opts.TitleOpts(title="年龄组-救助结果结构", pos_left="center",
                                                  title_textstyle_opts=opts.TextStyleOpts(color=COLORS["title"], font_size=15, font_weight="bold")),
                        legend_opts=opts.LegendOpts(pos_top="8%"), tooltip_opts=opts.TooltipOpts(trigger="axis"))
    return bar

def top_breeds():
    counts = df["breed"].value_counts().head(10).sort_values()
    bar = (Bar(init_opts=opts.InitOpts(width="700px", height="500px", bg_color=COLORS["panel"]))
           .add_xaxis(counts.index.tolist())
           .add_yaxis("数量", counts.values.tolist(), itemstyle_opts=opts.ItemStyleOpts(color=COLORS["green"]),
                      label_opts=opts.LabelOpts(position="right", color=COLORS["text"], font_size=10))
           .reversal_axis()
           .set_global_opts(title_opts=opts.TitleOpts(title="高频品种 Top10", pos_left="center",
                                                      title_textstyle_opts=opts.TextStyleOpts(color=COLORS["title"], font_size=15)),
                            legend_opts=opts.LegendOpts(is_show=False)))
    return bar

def weekday_hour_heatmap():
    weekday_order = ["星期一","星期二","星期三","星期四","星期五","星期六","星期日"]
    pivot = pd.pivot_table(df, index="weekday_zh", columns="hour", values="animal_id", aggfunc="count", fill_value=0).reindex(weekday_order)
    data = []
    for i,day in enumerate(weekday_order):
        for hour in range(24):
            value = int(pivot.loc[day, hour]) if hour in pivot.columns else 0
            data.append([hour, i, value])
    max_value = max(d[2] for d in data)
    max_item = max(data, key=lambda x: x[2])
    max_hour = max_item[0]
    max_day = weekday_order[max_item[1]]
    heatmap = (HeatMap(init_opts=opts.InitOpts(width="1000px", height="500px", bg_color=COLORS["panel"]))
               .add_xaxis([f"{i:02d}:00" for i in range(24)])
               .add_yaxis("救助数量", weekday_order, data, label_opts=opts.LabelOpts(is_show=False))
               .set_global_opts(title_opts=opts.TitleOpts(title="星期-小时救助热力矩阵", subtitle=f"高峰时段：{max_day} {max_hour:02d}:00，救助数量 {max_value}",
                                                         pos_left="center", pos_top="2%",
                                                         title_textstyle_opts=opts.TextStyleOpts(color=COLORS["title"], font_size=15, font_weight="bold"),
                                                         subtitle_textstyle_opts=opts.TextStyleOpts(color=COLORS["red"], font_size=10, font_weight="bold")),
                                tooltip_opts=opts.TooltipOpts(trigger="item", formatter=JsCode("""function(params){var hour=params.data[0];var dayIndex=params.data[1];var value=params.data[2];var days=['星期一','星期二','星期三','星期四','星期五','星期六','星期日'];return days[dayIndex]+' '+(hour<10?'0'+hour:hour)+':00<br/>救助数量：'+value;}""")),
                                visualmap_opts=opts.VisualMapOpts(min_=0,max_=max_value,orient="horizontal",pos_left="center",pos_bottom="2%",
                                                                 range_color=["#F4F6F8","#D9EAD3","#B4B87F","#60AA84","#248D82","#E56D4E"]),
                                xaxis_opts=opts.AxisOpts(name="小时", axislabel_opts=opts.LabelOpts(rotate=45)),
                                yaxis_opts=opts.AxisOpts(name="星期"),
                                legend_opts=opts.LegendOpts(is_show=False)))
    heatmap.options["grid"] = [{"top":"24%","left":"8%","right":"5%","bottom":"22%","containLabel":True}]
    return heatmap

def risk_score():
    group = df.groupby("animal_type_zh").agg(total=("animal_id","count"), euthanasia_rate=("outcome_type_zh",lambda x:(x=="安乐死").mean()), unknown_sex_rate=("sex_simple_zh",lambda x:(x=="未知").mean())).reset_index()
    group["count_rate"] = group["total"]/group["total"].sum()
    group["risk_score"] = (group["count_rate"]*0.5 + group["euthanasia_rate"]*0.3 + group["unknown_sex_rate"]*0.2)*100
    def risk_color(score):
        return "#53999d" if score>=35 else "#4098ac" if score>=15 else "#e56d4e"
    group["color"] = group["risk_score"].apply(risk_color)
    group = group.sort_values("risk_score", ascending=True)
    bar_data = [opts.BarItem(name=row["animal_type_zh"], value=round(row["risk_score"],2), itemstyle_opts=opts.ItemStyleOpts(color=row["color"])) for _,row in group.iterrows()]
    chart = (Bar(init_opts=opts.InitOpts(width="800px", height="500px", bg_color=COLORS["panel"]))
             .add_xaxis(group["animal_type_zh"].tolist())
             .add_yaxis("综合风险评分", bar_data, label_opts=opts.LabelOpts(position="right", formatter="{c}"))
             .reversal_axis()
             .set_global_opts(title_opts=opts.TitleOpts(title="动物类型综合风险评分", subtitle="评分由数量占比、安乐死比例、性别未知比例加权构成",
                                                        pos_left="center", pos_top="2%",
                                                        title_textstyle_opts=opts.TextStyleOpts(color=COLORS["title"], font_size=15, font_weight="bold"),
                                                        subtitle_textstyle_opts=opts.TextStyleOpts(color=COLORS["subtext"], font_size=10)),
                              legend_opts=opts.LegendOpts(is_show=False),
                              tooltip_opts=opts.TooltipOpts(trigger="item", formatter="{b}<br/>综合风险评分：{c}"),
                              xaxis_opts=opts.AxisOpts(name="风险评分"),
                              yaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(font_size=11))))
    chart.options["grid"] = [{"top":"25%","left":"12%","right":"10%","bottom":"10%","containLabel":True}]
    return chart

# ====================== 单独渲染每个图表 ======================
charts = [
    ("图1_月度救助趋势.html", monthly_trend()),
    ("图2_动物类型分布.html", animal_type_bar()),
    ("图3_性别结构.html", sex_donut()),
    ("图4_救助结果漏斗.html", chart_outcome_funnel()),
    ("图5_年龄组救助结果.html", age_outcome_stack()),
    ("图6_高频品种Top10.html", top_breeds()),
    ("图7_星期小时热力矩阵.html", weekday_hour_heatmap()),
    ("图8_风险评分.html", risk_score()),
]

for filename, chart in charts:
    chart.render(filename)
    print(f"已生成：{filename}")
import os
print("文件保存在：", os.getcwd())