import pandas as pd
import numpy as np

# 读取原始数据
df = pd.read_csv("aac_shelter_outcomes.csv")

# 去重
df = df.drop_duplicates(subset=['animal_id', 'datetime'], keep='first')

# 删除关键字段为空的行
key_cols = ['animal_type', 'datetime', 'outcome_type', 'age_upon_outcome']
df = df.dropna(subset=key_cols)

# 填充普通空值
df['name'] = df['name'].fillna('Unknown')
df['color'] = df['color'].fillna('Unknown')
df['breed'] = df['breed'].fillna('Unknown')
df['sex_upon_outcome'] = df['sex_upon_outcome'].fillna('Unknown')  # 这里修复了！

# 时间格式统一
df['datetime'] = pd.to_datetime(df['datetime'])
df['year_month'] = df['datetime'].dt.strftime('%Y-%m')

# 年龄转天数
def age_to_days(age_str):
    try:
        num, unit = age_str.split()[:2]
        num = int(num)
        if 'day' in unit: return num
        elif 'week' in unit: return num * 7
        elif 'month' in unit: return num * 30
        elif 'year' in unit: return num * 365
    except:
        return np.nan
    return np.nan

df['age_days'] = df['age_upon_outcome'].apply(age_to_days)

# 年龄分组
def age_group(day):
    if pd.isna(day):
        return 'Unknown'
    elif day <= 90: return 'Baby'
    elif day <= 365: return 'Young'
    elif day <= 1825: return 'Adult'
    else: return 'Senior'

df['age_group'] = df['age_days'].apply(age_group)

# 性别简化（修复空值报错）
def simple_sex(x):
    if pd.isna(x):
        return 'Unknown'
    if 'Male' in x:
        return 'Male'
    elif 'Female' in x:
        return 'Female'
    else:
        return 'Unknown'

df['sex_simple'] = df['sex_upon_outcome'].apply(simple_sex)

# 保留有效结果
valid_outcome = ['Adoption', 'Return to Owner', 'Transfer', 'Euthanasia', 'Died']
df = df[df['outcome_type'].isin(valid_outcome)]

# 保留核心字段
final_cols = [
    'animal_id', 'animal_type', 'datetime', 'year_month', 'outcome_type',
    'age_days', 'age_group', 'breed', 'color', 'sex_simple'
]
df_clean = df[final_cols].reset_index(drop=True)

# 输出清洗后文件
df_clean.to_csv("aac_shelter_outcomes_清洗版.csv", index=False, encoding='utf-8')

print("数据清洗完成")
print(f"原始数据：{len(pd.read_csv('aac_shelter_outcomes.csv'))} 条")
print(f"清洗后：{len(df_clean)} 条")
print("输出文件：aac_shelter_outcomes_清洗版.csv")