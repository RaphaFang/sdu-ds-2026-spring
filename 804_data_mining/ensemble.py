from scipy.stats import binom

def ensemble_error(k, err):
    """k 個獨立 base classifier，各自 error=err，回傳 ensemble error。
    ensemble 錯 = 至少 ceil(k/2) 個成員錯。"""
    threshold = -(-k // 2)        # ceil(k/2)
    return binom.sf(threshold - 1, k, err)   # P(X >= threshold)



print(ensemble_error(25, 0.35))  # 0.0615  ← 單一 0.35，集成後降到 ~6%
print(ensemble_error(25, 0.50))  # ~0.5    ← 剛好沒幫助
print(ensemble_error(25, 0.65))  # 0.938   ← 比成員還差