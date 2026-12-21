import numpy as np
from collections import Counter

def entropy(labels):
    n = len(labels)
    probs = np.array([c / n for c in Counter(labels).values()])
    return -np.sum(probs * np.log2(probs))

def gini(labels):
    n = len(labels)
    probs = np.array([c / n for c in Counter(labels).values()])
    return 1 - np.sum(probs ** 2)

D = ['A', 'A', 'A', 'B', 'B', 'B', 'B', 'B']  # 3A, 5B
print(entropy(labels=D))  # 0.9544
print(gini(labels=D))     # 0.4688


def entropy_p(probs):
    probs = np.asarray(probs)
    probs = probs[probs > 0]          # log2(0) 會炸，先濾掉
    return -np.sum(probs * np.log2(probs))

def gini_p(probs):
    return 1 - np.sum(np.asarray(probs) ** 2)