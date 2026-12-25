\# 城市流浪动物救助智能决策系统



基于 Austin Animal Center 公开救助数据，完成数据清洗、多维分析、时间规律挖掘、领养预测与资源需求预测，并通过可视化图表和数据看板辅助救助决策。



\## 项目背景



流浪动物救助机构普遍面临收容数量波动大、领养转化路径不清晰、笼位与疫苗等资源难以提前安排等问题。本项目从救助记录中挖掘动物类型、年龄、性别、时间等因素与救助结果之间的关系，并尝试预测未来收容量和资源需求。



\## 数据说明



\- 数据来源：Kaggle Austin Animal Center 公开数据集

\- 原始文件：`aac\_shelter\_outcomes.csv`

\- 清洗后文件：`aac\_shelter\_outcomes\_清洗版.csv`

\- 主要字段：`animal\_id`、`animal\_type`、`datetime`、`outcome\_type`、`age\_upon\_outcome`、`breed`、`color`、`sex\_upon\_outcome` 等



> 注：仓库中未上传完整原始数据。运行前需自行下载数据集，并将文件放在源码同级目录。



\## 项目结构



```text

stray-animal-rescue/
├── README.md
├── requirements.txt
├── 源码/
│   ├── 流浪动物收容所数据清洗代码.py
│   ├── 数据分析图代码.py
│   ├── 预测模型图代码.py
│   └── 模型评估图代码.py
├── 图集/
└── 作品集/
    ├── 流浪动物救助智能决策系统-数据分析作品集.pdf
    └── 流浪动物救助智能决策系统-数据分析作品集.pptx




