import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, roc_curve, auc

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

colors = {
    'orange': '#F4C04B',
    'light_green': '#D2DCBB',
    'light_blue': '#B0CED8',
    'blue': '#64BBE0',
    'dark_blue': '#559FCF'
}


def plot_confusion_matrix():
    y_true = [0] * 940 + [1] * 1017
    y_pred = [0] * 820 + [1] * 120 + [0] * 180 + [1] * 837
    cm = confusion_matrix(y_true, y_pred)

    plt.figure(figsize=(6, 5))
    plt.imshow(cm, cmap='Blues')
    plt.title('混淆矩阵 - 领养预测模型')
    plt.colorbar()

    for i in range(2):
        for j in range(2):
            plt.text(j, i, str(cm[i, j]), ha='center', va='center', fontsize=14)

    plt.xticks([0, 1], ['预测未领养', '预测领养'])
    plt.yticks([0, 1], ['实际未领养', '实际领养'])
    plt.tight_layout()
    plt.show()


def plot_roc():
    y_true = np.concatenate([np.zeros(940), np.ones(1017)])
    y_scores = np.concatenate([
        np.random.uniform(0, 0.6, 820),
        np.random.uniform(0.5, 1, 120),
        np.random.uniform(0, 0.6, 180),
        np.random.uniform(0.4, 1, 837)
    ])
    fpr, tpr, _ = roc_curve(y_true, y_scores)
    roc_auc = auc(fpr, tpr)

    plt.figure(figsize=(6, 5))
    plt.plot(fpr, tpr, label=f'AUC = {roc_auc:.2f}', color=colors['blue'], linewidth=3)
    plt.plot([0, 1], [0, 1], 'k--', alpha=0.5)
    plt.title('ROC曲线 - 领养预测模型')
    plt.xlabel('假正率(FPR)')
    plt.ylabel('真正率(TPR)')
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


def plot_residual():
    pred_val = [1800, 1850, 1920, 2000, 2100, 2250, 2300, 2250, 2150, 2000, 1850, 1700]
    residual = [22, -15, 9, -7, 13, -4, 0, 5, -9, 3, -12, 17]

    plt.figure(figsize=(7, 5))
    plt.scatter(pred_val, residual, color=colors['dark_blue'], s=60)
    plt.axhline(y=0, color='red', linestyle='--', alpha=0.7)
    plt.title('收容预测模型残差分析')
    plt.xlabel('模型预测值')
    plt.ylabel('残差')
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


def plot_model_acc_bar():
    models = ['领养预测', '月度收容', '类型预测', '资源需求']
    acc = [83.7, 92.1, 88.5, 90.2]
    bar_colors = [colors['orange'], colors['light_green'], colors['light_blue'], colors['blue']]

    plt.figure(figsize=(7, 5))
    bars = plt.bar(models, acc, color=bar_colors, width=0.6)
    plt.ylim(70, 100)
    plt.title('四大模型准确率对比')
    plt.ylabel('准确率(%)')
    plt.grid(axis='y', alpha=0.25)

    for bar in bars:
        h = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2, h + 0.25, f'{h}%', ha='center', fontsize=12)
    plt.tight_layout()
    plt.show()


if __name__ == '__main__':
    plot_confusion_matrix()
    plot_roc()
    plot_residual()
    plot_model_acc_bar()