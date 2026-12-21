from sklearn.neighbors import LocalOutlierFactor

# 1. 建立標準 LOF 模型
# n_neighbors 就是公式裡的 k（鄰居數量），預設是 20
clf = LocalOutlierFactor(n_neighbors=4, novelty=False)

# 2. 訓練模型並預測（-1 代表異常點 Outlier，1 代表正常點 Inlier）
y_pred = clf.fit_predict(X)

# 3. 撈出每個點實打實的 LOF 分數（對應投影片公式的 LOF(p)）
# 註：sklearn 內部為了把問題變成「分數越低越異常」，所以存成負值，要加負號轉回來
lof_scores = -clf.negative_outlier_factor_



# ===============================

import numpy as np
from sklearn.neighbors import NearestNeighbors

k = 4
# 1. 叫 sklearn 幫我們找出每個點的第 k 個鄰居距離
nn = NearestNeighbors(n_neighbors=k+1).fit(X)
distances, indices = nn.kneighbors(X)

# 2. 取得每個點的 k-dist（第 k 個鄰居的距離，去除自己）
k_dists = distances[:, -1]

# 3. 計算每個點的 dens(p) = 1 / k-dist(p) （對應投影片第二個公式）
densities = 1.0 / (k_dists + 1e-10)  # 加一小數防除以 0

# 4. 計算 SimplifiedLOF(p) = mean(dens(o)) / dens(p) （對應投影片第三個公式）
simplified_lof = np.zeros(len(X))
for p_idx in range(len(X)):
    neighbor_indices = indices[p_idx, 1:]  # 撈出 p 的所有鄰居 o 的索引
    mean_neighbor_density = np.mean(densities[neighbor_indices]) # 鄰居平均密度
    simplified_lof[p_idx] = mean_neighbor_density / densities[p_idx]