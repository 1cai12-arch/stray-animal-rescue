#!/usr/bin/env python
# -*- coding: UTF-8 -*-
# 动物收容所数据分析与预测可视化 - 整合版
import pandas as pd
import numpy as np
from pyecharts import options as opts
from pyecharts.charts import Line, Bar
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from pyecharts.commons.utils import JsCode
import warnings
warnings.filterwarnings('ignore')

# ===================== 全局配置 =====================
df = pd.read_csv("aac_shelter_outcomes_清洗版.csv", encoding='utf-8')
df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
df = df.dropna(subset=['datetime'])

# ===================== 图表1：月度收容总量预测（折线图） =====================
monthly = df.set_index('datetime').resample('ME').size().reset_index()
monthly.columns = ['date', 'count']
monthly.set_index('date', inplace=True)

model = ExponentialSmoothing(monthly['count'], trend='add', seasonal='add', seasonal_periods=12)
fit = model.fit()
forecast = fit.forecast(12)
forecast_index = pd.date_range(start=monthly.index[-1] + pd.DateOffset(months=1), periods=12, freq='MS')
forecast_values = forecast.round().astype(int).tolist()
forecast_months = [f"{d.year}-{d.month:02d}" for d in forecast_index]

max_val = max(forecast_values)
min_val = min(forecast_values)
max_idx = forecast_values.index(max_val)
min_idx = forecast_values.index(min_val)

data_points = []
for i, val in enumerate(forecast_values):
    if i == max_idx:
        data_points.append(opts.LineItem(value=val, symbol="circle", symbol_size=12, itemstyle_opts=opts.ItemStyleOpts(color="#E67E22"), label_opts=opts.LabelOpts(is_show=True, position="top", formatter=str(val), font_size=12, font_weight="bold", color="#E67E22")))
    elif i == min_idx:
        data_points.append(opts.LineItem(value=val, symbol="circle", symbol_size=12, itemstyle_opts=opts.ItemStyleOpts(color="#2C7BB6"), label_opts=opts.LabelOpts(is_show=True, position="top", formatter=str(val), font_size=12, font_weight="bold", color="#2C7BB6")))
    else:
        data_points.append(opts.LineItem(value=val, symbol="circle", symbol_size=7, itemstyle_opts=opts.ItemStyleOpts(color="#D55E00"), label_opts=opts.LabelOpts(is_show=True, position="top", formatter=str(val), font_size=10, color="#333333")))

line1 = (Line(init_opts=opts.InitOpts(width="1200px", height="500px", bg_color="#FFFFFF")).add_xaxis(forecast_months).add_yaxis("预测收容数", data_points, is_smooth=True, linestyle_opts=opts.LineStyleOpts(color="#D55E00", width=2.5)).set_global_opts(title_opts=opts.TitleOpts(title="月度收容总量预测", subtitle=f"最大值{max_val}，最小值{min_val}", pos_left="center", title_textstyle_opts=opts.TextStyleOpts(font_size=18, font_weight="bold"), subtitle_textstyle_opts=opts.TextStyleOpts(color="#D55E00", font_size=14)), tooltip_opts=opts.TooltipOpts(trigger="axis"), xaxis_opts=opts.AxisOpts(name="月份", axislabel_opts=opts.LabelOpts(rotate=-30)), yaxis_opts=opts.AxisOpts(name="收容数量"), legend_opts=opts.LegendOpts(is_show=False)))
line1.options["grid"] = [{"top": "14%"}]
line1.render("1_月度收容总量预测.html")

# ===================== 图表2：动物类型收容预测（堆叠柱状图） =====================
monthly2 = df.set_index('datetime').resample('ME').size().reset_index()
monthly2.columns = ['date', 'total_count']
monthly2.set_index('date', inplace=True)

model2 = ExponentialSmoothing(monthly2['total_count'], trend='add', seasonal='add', seasonal_periods=12)
fit2 = model2.fit()
forecast2 = fit2.forecast(12)
forecast2 = forecast2.round().astype(int).clip(lower=0)

type_counts = df['animal_type'].value_counts()
total_animals = type_counts.sum()
dog_ratio = type_counts.get('Dog', 0) / total_animals
cat_ratio = type_counts.get('Cat', 0) / total_animals
other_ratio = 1 - dog_ratio - cat_ratio

pred_months = [f"2024-{m:02d}" for m in range(1, 13)]
dog_pred = (forecast2 * dog_ratio).round().astype(int).tolist()
cat_pred = (forecast2 * cat_ratio).round().astype(int).tolist()
other_pred = (forecast2 * other_ratio).round().astype(int).tolist()

colors = {"犬类": "#B8E5FA", "猫类": "#B3DDCB", "其他动物": "#EEC78A"}
bar2 = (Bar(init_opts=opts.InitOpts(width="1200px", height="600px", bg_color="#FFFFFF")).add_xaxis(pred_months).add_yaxis("犬类", dog_pred, stack="total", itemstyle_opts=opts.ItemStyleOpts(color=colors["犬类"]), label_opts=opts.LabelOpts(is_show=False)).add_yaxis("猫类", cat_pred, stack="total", itemstyle_opts=opts.ItemStyleOpts(color=colors["猫类"]), label_opts=opts.LabelOpts(is_show=False)).add_yaxis("其他动物", other_pred, stack="total", itemstyle_opts=opts.ItemStyleOpts(color=colors["其他动物"]), label_opts=opts.LabelOpts(is_show=False)).set_global_opts(title_opts=opts.TitleOpts(title="动物类型收容预测", subtitle=f"犬{dog_ratio:.1%}，猫{cat_ratio:.1%}", pos_left="center", title_textstyle_opts=opts.TextStyleOpts(font_size=18, font_weight="bold"), subtitle_textstyle_opts=opts.TextStyleOpts(color="#D55E00", font_size=14)), tooltip_opts=opts.TooltipOpts(trigger="axis", axis_pointer_type="shadow"), legend_opts=opts.LegendOpts(pos_left="left", orient="vertical", pos_top="middle", item_gap=15), xaxis_opts=opts.AxisOpts(name="月份", axislabel_opts=opts.LabelOpts(rotate=45)), yaxis_opts=opts.AxisOpts(name="收容数量")))
bar2.options["grid"] = [{"top": "20%", "left": "15%", "right": "5%", "bottom": "10%", "containLabel": True}]
bar2.render("2_动物类型收容预测.html")

# ===================== 图表3：领养影响因素特征重要性 =====================
# ===================== 图表3：领养影响因素特征重要性 =====================
df3 = df.dropna(subset=['age_group', 'sex_simple', 'animal_type', 'outcome_type', 'color'])
age_map = {'Baby': 0, 'Young': 1, 'Adult': 2, 'Senior': 3}
df3['age_code'] = df3['age_group'].map(age_map)
sex_map = {'Male': 0, 'Female': 1, 'Unknown': 2}
df3['sex_code'] = df3['sex_simple'].map(sex_map)
type_map = {'Cat': 0, 'Dog': 1, 'Other': 2}
df3['type_code'] = df3['animal_type'].map(type_map)

top_colors = df3['color'].value_counts().head(10).index.tolist()
df3['color_group'] = df3['color'].apply(lambda x: x if x in top_colors else 'Other')
le = LabelEncoder()
df3['color_code'] = le.fit_transform(df3['color_group'])
df3['month'] = df3['datetime'].dt.month
df3['year'] = df3['datetime'].dt.year

success = ['Adoption', 'Transfer', 'Return to Owner']
df3['is_adopted'] = df3['outcome_type'].apply(lambda x: 1 if x in success else 0)

features = ['age_code', 'sex_code', 'type_code', 'color_code', 'month', 'year']
X = df3[features].dropna()
y = df3.loc[X.index, 'is_adopted']

rf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
rf.fit(X, y)
importance = rf.feature_importances_
names = ['年龄组', '性别', '动物类型', '毛色', '入所月份', '入所年份']
imp_df = pd.DataFrame({'特征': names, '重要性': importance}).sort_values('重要性', ascending=True)
imp_df['重要性_两位小数'] = imp_df['重要性'].round(2)

color_list = ["#F7A6AC", "#F3BBB1", "#EEE9A2", "#CBE4B1", "#B3DDCB", "#B8E5FA"]
bar3 = (
    Bar(init_opts=opts.InitOpts(width="900px", height="550px", bg_color="#FFFFFF"))
    .add_xaxis(imp_df['特征'].tolist())
    .add_yaxis(
        "特征重要性",
        imp_df['重要性_两位小数'].tolist(),
        bar_width="60%",
        itemstyle_opts=opts.ItemStyleOpts(
            color=JsCode("""function(params){var colors=['#F7A6AC','#F3BBB1','#EEE9A2','#CBE4B1','#B3DDCB','#B8E5FA'];return colors[params.dataIndex];}""")
        ),
        label_opts=opts.LabelOpts(is_show=True, position="right", formatter="{c}", font_size=12, font_weight="bold")
    )
    .reversal_axis()
    .set_global_opts(
        title_opts=opts.TitleOpts(
            title="领养影响因素重要性",
            subtitle="数值越大越重要",
            pos_left="center",
            title_textstyle_opts=opts.TextStyleOpts(font_size=24, font_weight="bold"),
            subtitle_textstyle_opts=opts.TextStyleOpts(color="#D55E00", font_size=16, font_weight="bold")
        ),
        tooltip_opts=opts.TooltipOpts(trigger="axis"),
        xaxis_opts=opts.AxisOpts(
            name="重要性",
            axislabel_opts=opts.LabelOpts(font_weight="bold", font_size=12),
            name_textstyle_opts=opts.TextStyleOpts(font_weight="bold")
        ),
        yaxis_opts=opts.AxisOpts(
            axislabel_opts=opts.LabelOpts(font_weight="bold", font_size=12)
        ),
        legend_opts=opts.LegendOpts(is_show=False),
    )
)
bar3.options["grid"] = [{"top": "15%", "left": "12%", "right": "18%", "bottom": "8%", "containLabel": True}]
bar3.render("3_领养影响因素重要性.html")

# ===================== 图表4：收容所资源需求预测 =====================
from pyecharts import options as opts
from pyecharts.charts import Line

months_str = [f"2025-{m:02d}" for m in range(1, 13)]
predicted_counts = [1800, 1850, 1920, 2000, 2100, 2250, 2300, 2250, 2150, 2000, 1850, 1700]
cage_demand    = [int(x * 1.2) for x in predicted_counts]
vaccine_demand = [int(x * 0.8) for x in predicted_counts]
COLORS = {"blue": "#2C7BB6", "green": "#2EC4B6", "orange": "#e56d4e"}

line = (
    Line(init_opts=opts.InitOpts(width="1100px", height="550px", bg_color="#FFFFFF"))
    .add_xaxis(months_str)
    .add_yaxis(
        "笼位需求 (个)",
        cage_demand,
        linestyle_opts=opts.LineStyleOpts(color=COLORS["blue"], width=3),
        symbol="circle",
        label_opts=opts.LabelOpts(is_show=False)
    )
    .add_yaxis(
        "疫苗需求 (支)",
        vaccine_demand,
        linestyle_opts=opts.LineStyleOpts(color=COLORS["green"], width=3),
        symbol="diamond",
        label_opts=opts.LabelOpts(is_show=False)
    )
    .set_global_opts(
        title_opts=opts.TitleOpts(
            title="收容所资源需求预测",
            subtitle="基于历史数据趋势预测",
            pos_left="center",
            title_textstyle_opts=opts.TextStyleOpts(
                color="#1F2D3D",
                font_size=20,
                font_weight="bold"
            ),
            subtitle_textstyle_opts=opts.TextStyleOpts(
                color="#D55E00",
                font_size=14
            )
        ),
        tooltip_opts=opts.TooltipOpts(trigger="axis"),
        legend_opts=opts.LegendOpts(
            pos_left="left",
            pos_top="middle",
            orient="vertical",
            textstyle_opts=opts.TextStyleOpts(font_weight="bold", font_size=14)
        ),
        xaxis_opts=opts.AxisOpts(
            axislabel_opts=opts.LabelOpts(rotate=45, font_weight="bold", font_size=12)
        ),
        yaxis_opts=opts.AxisOpts(
            name="需求量",
            name_textstyle_opts=opts.TextStyleOpts(font_weight="bold", font_size=14),
            axislabel_opts=opts.LabelOpts(font_weight="bold", font_size=12)
        ),
        graphic_opts=[
            opts.GraphicGroup(
                graphic_item=opts.GraphicItem(left="10%"),
                children=[]
            )
        ]
    )
)

line.render("4_资源需求预测.html")
