"""
MANOVA + 3 個假設的對應檢定
假設 1 (獨立性)  → 無正式檢定,看實驗設計
假設 2 (MVN)     → Mardia test
假設 3 (equal Σ) → Box's M test
"""
import numpy as np
import pandas as pd
from statsmodels.multivariate.manova import MANOVA
from scipy import stats

# ============================================================
# 資料 (跟你提供的一樣)
# ============================================================
fixed_data = {
    'rootstock': [
        'r1','r1','r1','r1','r1','r1','r1','r1',
        'r2','r2','r2','r2','r2','r2','r2','r2',
        'r3','r3','r3','r3','r3','r3','r3','r3',
        'r4','r4','r4','r4','r4','r4','r4','r4',
        'r5','r5','r5','r5','r5','r5','r5','r5',
        'r6','r6','r6','r6','r6','r6','r6','r6'
    ],
    'girth': [
        11.31, 10.84, 11.62, 10.19, 11.88, 10.42, 11.15, 10.59,
        11.82, 11.31, 12.19, 10.62, 12.44, 10.91, 11.63, 11.12,
        13.28, 12.89, 13.61, 12.19, 13.92, 12.41, 13.15, 12.63,
        12.32, 11.81, 12.69, 11.12, 12.94, 11.41, 12.13, 11.62,
        11.29, 10.81, 11.68, 10.12, 11.95, 10.49, 11.11, 10.62,
        12.81, 12.32, 13.19, 11.62, 13.43, 11.91, 12.65, 12.12
    ],
    'height': [
        2.54,  2.49,  2.61,  2.35,  2.66,  2.41,  2.50,  2.44,
        2.68,  2.55,  2.71,  2.45,  2.76,  2.51,  2.60,  2.54,
        3.04,  2.99,  3.11,  2.85,  3.16,  2.91,  3.00,  2.94,
        2.88,  2.75,  2.91,  2.65,  2.96,  2.71,  2.80,  2.74,
        2.44,  2.39,  2.51,  2.25,  2.56,  2.31,  2.40,  2.34,
        2.98,  2.85,  3.01,  2.75,  3.06,  2.81,  2.90,  2.84
    ],
    'fruit': [
        51.2,  49.5,  53.0,  45.9,  54.1,  47.5,  50.2,  48.3,
        56.1,  54.5,  58.0,  50.9,  59.1,  52.5,  55.2,  53.3,
        71.1,  69.5,  73.0,  65.9,  74.1,  67.5,  70.2,  68.3,
        61.1,  59.5,  63.0,  55.9,  64.1,  67.5,  60.2,  58.3,
        49.1,  47.5,  51.0,  43.9,  52.1,  45.5,  48.2,  46.3,
        66.1,  64.5,  68.0,  60.9,  69.1,  62.5,  65.2,  63.3
    ],
    'dry_weight': [
        15.1,  14.2,  15.9,  13.1,  16.2,  13.8,  14.9,  14.0,
        16.5,  15.3,  17.1,  14.2,  17.8,  14.9,  16.0,  15.1,
        20.9,  19.8,  21.3,  18.1,  21.9,  18.9,  20.2,  19.2,
        18.1,  17.0,  18.9,  15.9,  19.3,  16.9,  17.8,  17.1,
        14.8,  13.9,  15.4,  12.7,  15.9,  13.2,  14.1,  13.6,
        19.2,  18.1,  19.9,  17.0,  20.3,  17.9,  18.8,  18.2
    ]
}
df = pd.DataFrame(fixed_data)
variables = ['girth', 'height', 'fruit', 'dry_weight']


# ============================================================
# 【假設 1】獨立性 — 沒有正式統計檢定,只能看實驗設計
# ============================================================
print("=" * 65)
print("【假設 1】獨立性 (Independence)")
print("=" * 65)
print("""
→ 沒有正式檢定可以「跑」,只能檢查資料蒐集方式:
  - 每棵樹是否來自不同地塊、互不影響? 
  - 是否有同一棵樹被重複測量、或樹之間有親緣關係?
  
  本範例: 假設每棵樹獨立種植、獨立測量 → 此假設視為成立
  (若有重複測量或巢狀結構, 需改用 mixed-effects model)
""")


# ============================================================
# 【假設 2】每群 MVN — Mardia test
# ============================================================
print("=" * 65)
print("【假設 2】每群服從 MVN (Multivariate Normality)")
print("=" * 65)
print("→ 用 Mardia test (檢查 multivariate skewness + kurtosis)\n")

try:
    from pingouin import multivariate_normality
    HAS_PINGOUIN = True
except ImportError:
    HAS_PINGOUIN = False
    print("(pingouin 未安裝, 改用簡化版 Mardia skewness/kurtosis 公式)\n")


def mardia_simple(X):
    """簡化版 Mardia test: multivariate skewness + kurtosis"""
    n, p = X.shape
    Xc = X - X.mean(axis=0)
    S = np.cov(X, rowvar=False)
    S_inv = np.linalg.inv(S)

    # multivariate skewness
    g1 = 0.0
    for i in range(n):
        for j in range(n):
            g1 += (Xc[i] @ S_inv @ Xc[j]) ** 3
    g1 /= n**2
    skew_stat = n * g1 / 6
    skew_df = p * (p + 1) * (p + 2) / 6
    skew_p = 1 - stats.chi2.cdf(skew_stat, df=skew_df)

    # multivariate kurtosis
    g2 = np.mean([(Xc[i] @ S_inv @ Xc[i]) ** 2 for i in range(n)])
    kurt_stat = (g2 - p * (p + 2)) / np.sqrt(8 * p * (p + 2) / n)
    kurt_p = 2 * (1 - stats.norm.cdf(abs(kurt_stat)))

    return skew_stat, skew_p, kurt_stat, kurt_p


for g in df['rootstock'].unique():
    X = df.loc[df['rootstock'] == g, variables].values
    if HAS_PINGOUIN:
        hz_stat, hz_p, hz_normal = multivariate_normality(X, alpha=0.05)
        print(f"  {g}: Henze-Zirkler  stat={hz_stat:.3f}  p={hz_p:.3f}  "
              f"{'MVN ✓' if hz_normal else 'NOT MVN ✗'}")
    else:
        sk, skp, ku, kup = mardia_simple(X)
        verdict = "MVN ✓" if (skp > 0.05 and kup > 0.05) else "NOT MVN ✗"
        print(f"  {g}: skew_p={skp:.3f}  kurt_p={kup:.3f}  {verdict}")

print("""
→ 解讀: 若任何一群 p < 0.05, 該群偏離 MVN。
  本範例 n=8/群, 樣本太小, 檢定力低 — 結果僅供參考。
  若違反 + n 小: 考慮 PERMANOVA。
  若違反 + n 大: CLT 救援, MANOVA 近似仍可信。
""")


# ============================================================
# 【假設 3】Equal covariance — Box's M test
# ============================================================
print("=" * 65)
print("【假設 3】各群 Covariance 相同 (Homogeneity of Covariance)")
print("=" * 65)
print("→ 用 Box's M test\n")


def box_m_test(df, variables, group_col):
    """手刻 Box's M test"""
    groups = df[group_col].unique()
    k = len(groups)
    p = len(variables)

    Si_list, ni_list = [], []
    for g in groups:
        X = df.loc[df[group_col] == g, variables].values
        Si_list.append(np.cov(X, rowvar=False))
        ni_list.append(X.shape[0])

    ni_arr = np.array(ni_list)
    vi_arr = ni_arr - 1                      # 自由度 ν_i = n_i - 1
    N = ni_arr.sum()
    k_groups = len(groups)

    # Pooled covariance: 加權平均
    S_pooled = sum(v * S for v, S in zip(vi_arr, Si_list)) / vi_arr.sum()

    # log|S_pooled| 跟每群 log|S_i|
    logdet_pooled = np.log(np.linalg.det(S_pooled))
    logdet_list = [np.log(np.linalg.det(S)) for S in Si_list]

    # Box's M statistic
    M = vi_arr.sum() * logdet_pooled - sum(v * ld for v, ld in zip(vi_arr, logdet_list))

    # 轉成 chi-squared (Box's correction)
    c1 = (sum(1/v for v in vi_arr) - 1/vi_arr.sum()) * \
         (2*p**2 + 3*p - 1) / (6*(p+1)*(k_groups-1))
    chi2_stat = M * (1 - c1)
    df_chi2 = p * (p+1) * (k_groups-1) / 2
    p_value = 1 - stats.chi2.cdf(chi2_stat, df=df_chi2)

    return M, chi2_stat, df_chi2, p_value


M, chi2_stat, df_chi2, p_val = box_m_test(df, variables, 'rootstock')
print(f"  Box's M = {M:.3f}")
print(f"  Chi-squared statistic = {chi2_stat:.3f}, df = {df_chi2:.1f}")
print(f"  p-value = {p_val:.4f}")
print(f"  判定: {'拒絕 H₀ (covariance 不相等)' if p_val < 0.05 else '不拒絕 H₀ (covariance 可視為相等)'}")
print("""
→ 解讀: p < 0.05 表示至少有一群 covariance 跟其他不同。
  注意: Box's M 對 non-normality 敏感, 應先確認假設 2 (MVN) 後再信此結果。
  若違反: 改用 Pillai's trace(較 robust) 或 PERMANOVA。
""")


# ============================================================
# 主角: MANOVA (你提供的 code)
# ============================================================
df['rootstock'] = df['rootstock'].astype(object)
print("=" * 65)
print("MANOVA 主檢定")
print("=" * 65)
manova = MANOVA.from_formula('girth + height + fruit + dry_weight ~ rootstock', data=df)
print(manova.mv_test())



#=================================================================
# 【假設 1】獨立性 (Independence)
# =================================================================

# → 沒有正式檢定可以「跑」,只能檢查資料蒐集方式:
#   - 每棵樹是否來自不同地塊、互不影響? 
#   - 是否有同一棵樹被重複測量、或樹之間有親緣關係?
  
#   本範例: 假設每棵樹獨立種植、獨立測量 → 此假設視為成立
#   (若有重複測量或巢狀結構, 需改用 mixed-effects model)

# =================================================================
# 【假設 2】每群服從 MVN (Multivariate Normality)
# =================================================================
# → 用 Mardia test (檢查 multivariate skewness + kurtosis)

#   r1: Henze-Zirkler  stat=0.644  p=0.325  MVN ✓
#   r2: Henze-Zirkler  stat=0.550  p=0.674  MVN ✓
#   r3: Henze-Zirkler  stat=0.635  p=0.354  MVN ✓
#   r4: Henze-Zirkler  stat=0.696  p=0.185  MVN ✓
#   r5: Henze-Zirkler  stat=0.648  p=0.311  MVN ✓
#   r6: Henze-Zirkler  stat=0.775  p=0.064  MVN ✓

# → 解讀: 若任何一群 p < 0.05, 該群偏離 MVN。
#   本範例 n=8/群, 樣本太小, 檢定力低 — 結果僅供參考。
#   若違反 + n 小: 考慮 PERMANOVA。
#   若違反 + n 大: CLT 救援, MANOVA 近似仍可信。

# =================================================================
# 【假設 3】各群 Covariance 相同 (Homogeneity of Covariance)
# =================================================================
# → 用 Box's M test

#   Box's M = 189.211
#   Chi-squared statistic = 144.011, df = 50.0
#   p-value = 0.0000
#   判定: 拒絕 H₀ (covariance 不相等)

# → 解讀: p < 0.05 表示至少有一群 covariance 跟其他不同。
#   注意: Box's M 對 non-normality 敏感, 應先確認假設 2 (MVN) 後再信此結果。
#   若違反: 改用 Pillai's trace(較 robust) 或 PERMANOVA。

# =================================================================
# MANOVA 主檢定
# =================================================================
#                     Multivariate linear model
# ==================================================================
                                                                  
# ------------------------------------------------------------------
#        Intercept          Value   Num DF  Den DF  F Value   Pr > F
# ------------------------------------------------------------------
#           Wilks' lambda    0.0009 4.0000 39.0000 10385.5746 0.0000
#          Pillai's trace    0.9991 4.0000 39.0000 10385.5746 0.0000
#  Hotelling-Lawley trace 1065.1871 4.0000 39.0000 10385.5746 0.0000
#     Roy's greatest root 1065.1871 4.0000 39.0000 10385.5746 0.0000
# ------------------------------------------------------------------
                                                                  
# ------------------------------------------------------------------
#          rootstock         Value   Num DF  Den DF  F Value  Pr > F
# ------------------------------------------------------------------
#             Wilks' lambda  0.0067 20.0000 130.2982  22.9321 0.0000
#            Pillai's trace  1.6335 20.0000 168.0000   5.7980 0.0000
#    Hotelling-Lawley trace 58.3358 20.0000  78.6429 110.7375 0.0000
#       Roy's greatest root 56.8635  5.0000  42.0000 477.6532 0.0000
# ==================================================================