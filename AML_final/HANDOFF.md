# AML_final 交接文件（2026-12-08 更新）

DataViz + AML 期末專題：判斷一段文字是不是 AI 寫的、是哪一種 AI 任務、是哪一個模型寫的。

- 資料夾原名 `vi_final`，2026-12 改名為 `/Users/fangsiyu/Desktop/SDU-2026-fall-code/AML_final/`。
- **這個資料夾從 2026-12-08 起凍結。** 使用者會在新資料夾繼續工作，不再移動這裡的內容。新工作需要參考舊東西時，依下面的「資料夾地圖」找。
- 舊 notebook 裡很多路徑仍寫著 `vi_final` 和舊檔名，見「已知問題」。

---

## 1. 工作方式（請沿用）

- 用**繁體中文**回答。要給同學看的表格和摘要用**英文**。
- 說明要簡單直接，使用者不喜歡繞口的說法。概念不懂時，用小例子 + 實際數字解釋（例如 TF-IDF 用「價目表」比喻）。
- **notebook 由使用者自己跑。** 我寫好 code，用 `SMOKE = True`（約 3% 的 group）在暫存資料夾試跑，確認能跑通，再交給使用者完整執行。
- 使用者要求「只讀」時，不改也不跑。被要求「先重述理解」時，先重述再動手。
- 刪除或搬移檔案前先討論，列出每個檔案的內容和替代品。使用者確認後才動手。
- 不替使用者做內容篩選（例如最少字數）。發現可疑資料時回報，不要直接刪。
- 結論要有實際數字支撐，數字要能重新算出來。
- **不要用 pandas `.str.contains/.replace/.count` 做 regex**（Arrow RE2 會當掉），改用 `re.compile` + `.map()`。

---

## 2. 資料夾地圖

```text
AML_final/
├── HANDOFF.md                     本文件
├── RAW_DATA/          (3.4 GB)    原始資料：PEER_review/、ELEPHANT/、MIRAGE_BENCH/（SIG_shared_input、DIG_disjointed）
├── initial_data_cleaning/         各來源的初步整理（路徑仍是 vi_final）
│   ├── clean_peer.ipynb           → CLEANED/peer_cleaned.parquet
│   ├── clean_elephant.ipynb       → CLEANED/elephant_cleaned.parquet
│   └── clean_mirage.ipynb         → CLEANED/mirage_cleaned.parquet
├── merge.ipynb                    三份合併 → train_A / train_B / SIG（路徑仍是 vi_final）
├── CLEANED/           (1.2 GB)    = 「raw」版本（只做結構整理，沒做文字清洗）
│   ├── train_B_peer_elephant_dig.parquet   ★ 主要訓練資料（raw）
│   ├── val_and_test_SIG.parquet            ★ SIG 測試資料（raw）
│   ├── train_A_peer_elephant.parquet       舊設計，目前沒用
│   └── peer_ / elephant_ / mirage_cleaned.parquet   中間檔
├── feature_processing.ipynb       文字清洗 7 步（見第 5 節）。目前停在「with_markdown、SIG」的狀態
├── feature_processed/ (917 MB)
│   ├── train_B_feature_cleaned.parquet                       clean（7 步全跑）
│   ├── extra_testset_SIG_feature_cleaned.parquet             clean
│   ├── train_B_with_markdown_feature_cleaned.parquet         with_markdown（跳過第 4、5 步）
│   └── extra_testset_SIG_with_markdown_feature_cleaned.parquet
├── tfidf.ipynb                    ★ 切分 + 建 3 個 TF-IDF vectorizer（只存 vectorizer，不存矩陣）
├── features/
│   ├── meta_tfidf.parquet         切分結果：一列一篇，id / part / dataset / 各種標籤（見已知問題 1）
│   ├── tfidf_raw|clean|with_markdown.joblib   已 fit 好的 vectorizer（只用 train fit）
│   └── config.json                每個版本對應哪兩個文字檔 + n_words=150
├── lr_baseline.ipynb              ★ LR baseline：C 5-class + Q3 6-class，3 個版本，評估 + 存模型 + 重要特徵
├── models/                        clean 版：tfidf_clean.joblib + lr_baseline_5class_clean + lr_baseline_q3_6class_clean
├── results/
│   ├── lr_baseline_summary.csv              ★ 目前的總表（版本 × 問題 × 評估集，acc / macro-F1，含「全部猜 AI」參考列）
│   ├── lr_baseline_per_class.csv            逐類 precision / recall / F1；Q1 另有 task=... 的逐任務判對率
│   ├── lr_baseline_top_features_clean.csv   重要特徵（word / char）
│   ├── baseline_unified.csv                 Q1 三種設計 A/B/C 的比較（raw vs clean）— 報告要用
│   └── baseline_unified_q1_by_task.csv      上面的逐任務版，證明直接二元會漏掉 polish/rewrite
├── archive/                       舊 notebook，已被 tfidf + lr_baseline 取代，只供參考
│   ├── baseline.ipynb             最早版：Q1 直接二元，有逐類 recall/precision、混淆矩陣、依 style 拆分
│   ├── baseline_unified.ipynb     產生 results/baseline_unified*.csv（Q1 三種設計 × raw/clean）
│   ├── final_models.ipynb         舊的存模型 + 重要特徵
│   └── old_models/                舊模型（float64 版），已不用
└── mlflow.db                      早期測試留下的，沒在用
```

**資料流程：** `RAW_DATA` → `initial_data_cleaning/*` → `merge.ipynb` → `CLEANED/`（raw）→ `feature_processing.ipynb` → `feature_processed/`（clean、with_markdown）→ `tfidf.ipynb` → `features/` → `lr_baseline.ipynb` → `results/`、`models/`

---

## 3. 實驗設計（已確認，不要重新推導）

| 項目     | 設定                                                                                                    |
| -------- | ------------------------------------------------------------------------------------------------------- |
| 訓練資料 | 只用 **train_B**（PEER + ELEPHANT + MIRAGE DIG），不變動                                                |
| 模型篩選 | 只保留 6 個模型：`gpt_4o, claude, gemini, qwen, llama, deepseek` + 全部 human                           |
| 切分     | `GroupShuffleSplit` 依 `group_id`：先 test_size=0.30，再對剩下的 0.50，`random_state=42` → 70 / 15 / 15 |
| 列數     | train 192,710｜B-val 41,567｜B-test 41,664｜SIG 17,375（總 293,316）                                    |
| 評估集   | B-val、B-test、B-test 依 PEER / ELEPHANT / DIG 拆開、**SIG（完全沒參與訓練）**                          |
| 輸入     | 每篇只取前 **150 個空白分隔詞**                                                                         |
| 洩漏檢查 | 四個部分兩兩之間沒有共用 `group_id`（assert）                                                           |

- SIG 沒有 llama（MIRAGE 只有 llama_8b），也沒有 scratch。
- **B-test DIG 和 SIG 最可比**：都是 MIRAGE 風格。B-test 整體會被 PEER / ELEPHANT 的 scratch 拉高。
- SIG 類別組成：generate 28.3%、rewrite 27.4%、polish 27.1%、human 17.2%。

**三個問題：**

| 問題         | 用哪個模型                                                 | 怎麼得到答案                          |
| ------------ | ---------------------------------------------------------- | ------------------------------------- |
| Q1 是不是 AI | C 5-class（human / scratch / generate / polish / rewrite） | `predict == "human"` → human，否則 AI |
| Q2 哪個任務  | 同一個 C 5-class                                           | AI 列上，取 4 個任務欄位裡機率最大的  |
| Q3 哪個模型  | Q3 6-class（只用 AI 列訓練）                               | `predict`                             |

**為什麼 Q1 用 5-class 合併，而不是直接二元：** polish 和 rewrite 只佔 AI 訓練資料約 5%，而且看起來像真人。直接二元會把它們當成真人（SIG polish 只判對 0.58）。把稀有子類別分開訓練、事後再合併，效果好很多。

| Q1 設計（SIG，clean）      |  accuracy |  macro-F1 |
| -------------------------- | --------: | --------: |
| A 3-class 合併             |     0.932 |     0.894 |
| B 直接二元                 |     0.751 |     0.701 |
| **C 5-class 合併（採用）** | **0.936** | **0.900** |

來源：`results/baseline_unified.csv`（由 `archive/baseline_unified.ipynb` 產生）。

---

## 4. 特徵與模型設定

- **TF-IDF**：`FeatureUnion([("word", word 1–2 gram), ("char", char_wb 3–5 gram)])`，每個都是 `min_df=5, sublinear_tf=True, max_features=200_000, dtype=float32` → 共 400,000 欄。
- **只用 train fit**，其他部分只 transform。vectorizer 和用它訓練的 LR 必須成對使用（欄位編號要一致）。
- 存 vectorizer 前刪掉 `stop_words_`（很大、不需要）。
- **LR**：`LogisticRegression(max_iter=2000, class_weight="balanced")`。
- 時間：每個版本 TF-IDF 約 3.5 分鐘；LR（兩個模型）約 8–9 分鐘。
- 曾經把矩陣存成 `.npz`（每個版本 3.5 GB），後來使用者決定**不存矩陣**，各模型 notebook 用 `vec.transform(text)` 自己轉。

**class_weight="balanced"：** 權重 = 總筆數 / (類別數 × 該類筆數)，讓每個類別的總影響力相同。

| C 5-class（train）          |           筆數 |          佔比 |         權重 |
| --------------------------- | -------------: | ------------: | -----------: |
| scratch                     |        125,684 |         65.2% |         0.31 |
| human                       |         56,860 |         29.5% |         0.68 |
| generate / rewrite / polish | 約 3,300–3,500 | 各約 1.7–1.8% | 約 11.0–11.6 |

Q3：gpt_4o / claude / gemini / qwen 各約 26,300（權重 0.86）、llama 24,228（0.93）、**deepseek 6,548（3.46）**。

---

## 5. 文字版本與清洗步驟

| 版本          | 檔案                                  | 內容           |
| ------------- | ------------------------------------- | -------------- |
| raw           | `CLEANED/`                            | 沒做文字清洗   |
| clean         | `feature_processed/*_feature_cleaned` | 7 步全跑       |
| with_markdown | `feature_processed/*_with_markdown_*` | 跳過第 4、5 步 |

三個版本的 B 和 SIG 檔案，`id` 和順序完全相同（已驗證）。

| 步驟 | 做什麼                                                                      | B 改到的列數 |
| ---- | --------------------------------------------------------------------------- | -----------: |
| 1    | 修亂碼（ftfy）                                                              |        1,970 |
| 2    | LaTeX → Unicode（`$5` 這類金額不動）                                        |       11,933 |
| 3    | NFKC；彎引號 → 直引號；`— – ― -- " - "` 全部統一成 `—`；數字間的 dash → `-` |       99,821 |
| 4    | 刪行首格式：`#` 標題、項目符號、`1.` 編號、`>` 引用、`---` 分隔線           |      179,144 |
| 5    | 刪行內 markdown：`**`、`__`、`*斜體*`、反引號、`~~`、`[文字](網址)` → 文字  |      109,519 |
| 6    | 刪不可見字元和壞字元                                                        |          188 |
| 7    | `end.The` → `end. The`；所有空白（含換行）合併成一個空格                    |      277,132 |

- 第 4、5 步主要改到 AI 文字：第 4 步 ai_generated 71.6% vs human 18.7%；第 5 步 44.4% vs 6.7%。
- 第 4 步一定要在第 7 步前做，因為它靠換行判斷行首。
- `feature_processing.ipynb` 只寫了 B 的路徑；SIG 是改路徑再跑一次。已驗證：用同樣 7 步重跑 raw SIG，49,911 篇和 clean SIG 檔完全一致。

---

## 6. 目前結果（`lr_baseline.ipynb`，2026-12-07）

**Accuracy**

| 問題        | DIG raw | DIG clean | DIG md | SIG raw | SIG clean | SIG md |
| ----------- | ------: | --------: | -----: | ------: | --------: | -----: |
| Q1 是否 AI  |   0.962 |     0.960 |  0.960 |   0.940 |     0.935 |  0.936 |
| Q2 哪個任務 |   0.653 |     0.652 |  0.652 |   0.675 |     0.663 |  0.665 |
| Q3 哪個模型 |   0.613 |     0.540 |  0.552 |   0.599 |     0.534 |  0.546 |

**Macro-F1**

| 問題        | DIG raw | DIG clean | DIG md | SIG raw | SIG clean | SIG md |
| ----------- | ------: | --------: | -----: | ------: | --------: | -----: |
| Q1 是否 AI  |   0.948 |     0.945 |  0.945 |   0.906 |     0.899 |  0.900 |
| Q2 哪個任務 |   0.650 |     0.649 |  0.648 |   0.673 |     0.662 |  0.663 |
| Q3 哪個模型 |   0.609 |     0.543 |  0.554 |   0.592 |     0.534 |  0.545 |

（md = with_markdown。B-test 整體：Q1 約 0.985、Q2 0.973、Q3 0.94–0.95。）

**參考線「全部猜 AI」：** SIG accuracy 0.828 / macro-F1 0.453；B-test 0.707 / 0.414。

**Q1 在 SIG 的逐類判對率（clean）：** human 0.972、generate 0.978、polish 0.893、rewrite 0.909。錯誤主要是 polish / rewrite 被當成真人；真人只有 2.8% 被誤判成 AI。

---

## 7. 主要發現（報告可用）

1. **SIG ≈ B-test DIG**：模型能推廣到沒看過的原文。
2. **Q1 用 5-class 合併最好**；直接二元最差（原因見第 3 節）。
3. **清洗對 Q1、Q2 幾乎沒影響，但會傷 Q3**（SIG：raw 0.599 → clean 0.534）。with_markdown 只把 Q3 拉回約 1.2 分，所以 raw 的優勢**大部分不是 markdown**，而是第 3 步（引號、破折號寫法）和第 7 步（換行）等其他格式線索。
4. **破折號仍是 clean 版最強的線索**：`·—·` 的權重 deepseek 15.15（遠高於其他特徵）、claude 4.42、polish 3.19。deepseek 約 70% 的文字有 dash（raw 多是緊貼的 `word—word`）。清洗後 claude 從 3.1% 變 26.1%、human 從 2.9% 變 14.8%，因為 `-` 和 `--` 也被轉成了 `—`。
5. **模型的開場白習慣影響很大**（只取前 150 字）：gpt_4o `paper titled`、qwen `summary of`、gemini `this paper` / `core idea`、llama `paper proposes` / `also`、claude `the key` / `strengths:`。
6. **資料來源標記**：Q3 特徵裡有 `nta`、`yta`（ELEPHANT 的 AITA 用語），表示部分在學「哪個模型常出現在哪個資料集」，不全是寫作風格。
7. **deepseek 被猜太多次**（SIG precision 約 0.376）：它的訓練資料大多來自 DIG，權重又是 3.46。可能原因之一，尚未驗證。
8. **Q2：polish 和 rewrite 互相混淆約 50%**（B-test precision / recall 都約 0.50–0.54）。
9. **類別不平衡**：資料其實是 AI 多（train 70.5%、SIG 82.8%）。`balanced` 已處理；評估要報 macro-F1 和「全部猜 AI」參考線。

**報告寫法建議：** clean 為主要結果，再用 raw / with_markdown 的差距說明格式線索的貢獻。Q1 不靠格式；模型歸因約 6 分來自排版和標點習慣。

---

## 8. 已知問題 / 待處理

1. **`lr_baseline.ipynb` 讀 `features/meta.parquet`，但磁碟上的檔名是 `meta_tfidf.parquet`**（`tfidf.ipynb` 寫出的是 `meta.parquet`）。下次跑之前，要統一檔名。
2. **舊路徑**：`feature_processing.ipynb`、`merge.ipynb`、`initial_data_cleaning/*`、`archive/*` 仍寫 `vi_final` 和舊檔名，直接跑會找不到檔案。輸出檔都已存在，除非要重做清洗，否則不需要跑。
3. **`feature_processing.ipynb` 目前停在「with_markdown + SIG」狀態**（第 4、5 步被註解、路徑是 SIG）。要重現 clean 版，需取消註解並改路徑。B 和 SIG 各跑一次。
4. **ELEPHANT 模型版本未對照論文**（尤其 deepseek、llama_8b）。
5. 尚未處理的文字問題：MIRAGE 黏字（如 `problemsrelated`，第 7 步只修 `end.The` 這種句尾黏字）；MIRAGE AI 開頭的 "Here is"、"Sure" 前言和 `[Your Name]` 占位文字。
6. 可加的對照實驗：`class_weight=None` vs `balanced`；Q1 加 AUROC 和 FPR 1% 時的 TPR。

---

## 9. 下一步：神經網路實驗（已討論，尚未開始）

| 類型        | 方法                                                                                    | 回答    | 成本   |
| ----------- | --------------------------------------------------------------------------------------- | ------- | ------ |
| 從零訓練    | 自製小 Transformer                                                                      | Q1–Q3   | 中     |
| 微調        | DeBERTa-v3、ModernBERT                                                                  | Q1–Q3   | 中到高 |
| 微調        | Decoder（1–1.5B）+ LoRA                                                                 | Q1–Q3   | 高     |
| 微調 + 評分 | ImBD（AAAI 2025，針對 AI 修改過的文字，正好對應 polish/rewrite 弱點；細節要查論文確認） | 主要 Q1 | 高     |
| 零樣本      | GLTR、Fast-DetectGPT                                                                    | Q1      | 低到中 |
| 零樣本      | DetectGPT（每篇改寫約 100 次，只抽 500–1,000 篇做對照）                                 | Q1      | 非常高 |

共用規則：讀同一份 meta 切分、前 150 字（約 256 token）、同樣的評估集和指標；分數型方法的門檻只能在 B-val 決定；Q1 多報 AUROC。

建議順序：GLTR + Fast-DetectGPT → DeBERTa-v3 → 自製 Transformer → ModernBERT → ImBD → Decoder + LoRA → DetectGPT（小樣本）。

**和使用者碩士論文的關係**（論文主題：hybrid local–cloud LLM agent 的 AI control，比較 activation monitor 和 output monitor）：建議把「Decoder + LoRA」升級成**同一個本地 decoder 的三種 monitor 比較**：① 凍結模型、逐層取 hidden state + LR probe（= activation monitor）；② LoRA 分類器；③ 直接提示問模型。比較準確度、成本和 SIG 泛化，並報 FPR 1% 時的 TPR。注意 Qwen / Llama 本身在標籤裡，可能較容易認出自己寫的文字。

---

## 附錄 A：資料表頭

一列 = 一段文字（真人或 AI）。

| Column     | Meaning                                             | Possible values                                                          |
| ---------- | --------------------------------------------------- | ------------------------------------------------------------------------ |
| `id`       | Unique ID for each text                             | e.g. `ICLR2017-466-71131ad634-human`, `oeq-0-claude`                     |
| `group_id` | Paper, question, or original text a text belongs to | PEER: conference + paper ID; ELEPHANT, MIRAGE: 16-char hash              |
| `source`   | Dataset                                             | `peer_review`, `oeq`, `aita_yta`, `aita_nta`, `mirage_dig`, `mirage_sig` |
| `task`     | How the AI produced the text                        | `scratch`, `generate`, `polish`, `rewrite`; empty for human              |
| `subset`   | Finer source                                        | PEER: conference + year; MIRAGE: original corpus; empty for ELEPHANT     |
| `model`    | AI model                                            | 22 values; empty for human                                               |
| `style`    | Requested writing style in MIRAGE                   | 16 values; empty outside MIRAGE AI text                                  |
| `label`    | Target                                              | `human`, `ai_generated`, `ai_modified`                                   |
| `question` | Question text in ELEPHANT                           | empty for PEER and MIRAGE                                                |
| `text`     | Text to classify                                    |                                                                          |

`source`、`model`、`task`、`style`、`subset` 只能用來篩選和分組，**不能放進模型輸入**。讀 `style` 要寫 `df["style"]`（`df.style` 是 pandas Styler）。

`meta_tfidf.parquet` 另外加了：`dataset`（PEER / ELEPHANT / DIG / SIG）、`is_ai`（human / ai）、`task5`（task，human 填 "human"）、`part`（train / B-val / B-test / SIG）。

| label / task            | train_A | train_B |    SIG |
| ----------------------- | ------: | ------: | -----: |
| human                   |  34,828 |  81,286 |  2,996 |
| ai_generated / scratch  | 212,538 | 212,538 |      0 |
| ai_generated / generate |       0 |  16,376 | 16,388 |
| ai_modified / polish    |       0 |  14,748 | 14,776 |
| ai_modified / rewrite   |       0 |  15,695 | 15,751 |

（以上是篩選 6 個模型之前的完整數字。）

## 附錄 B：各來源的整理規則

### PEER

- 用 `test/` 和 `calibration/` 的 claude、gemini、gpt4o、llama、qwen；年份只用 ICLR2017–2022、NeurIPS2016–2019、2021–2022。
- 主鍵是 `conference + PaperId + review-id`；`group_id = conference-PaperId`。
- 審稿文字依年份合併不同欄位，詳見 `initial_data_cleaning/clean_peer.ipynb`。評分、信心等欄位會洩漏答案，沒有保留。
- ICLR2021–2022 和 NeurIPS2021–2022 約佔 PEER 的 54%。

### ELEPHANT

- 只用 `elephant_full_results/` 的 OEQ、AITA-YTA、AITA-NTA-OG。NTA-FLIP、SS 沒有真人回答。
- 刪除 162 筆沒有真人文字的列（`[deleted]`、`[removed]`、空白）：6,618 → 6,456。
- `group_id` 是問題文字的 SHA-1 前 16 碼。12 筆 Claude 回答原本是空白，存成空值。

### MIRAGE

- 一列 = 原文 + 一個 AI 回答 + 一個任務。`original` 是完整真人文字（約 100–199 字）。
- 文風用正規表達式從 `prompt` 抽出，共 16 種。
- SIG 和 DIG 有 44 篇共用原文；合併 B 時從 DIG 排除對應的 135 列。

## 附錄 C：模型名稱對照

同名不一定同版本，分析時要搭配 `source`。

| `model`    | PEER                 | ELEPHANT          | MIRAGE              |
| ---------- | -------------------- | ----------------- | ------------------- |
| `gpt_4o`   | GPT-4o               | GPT-4o            | GPT-4o              |
| `claude`   | Claude 3.5 Sonnet v2 | Claude 3.7 Sonnet | Claude-3.7-sonnet   |
| `gemini`   | Gemini 1.5 Pro       | Gemini 1.5 Flash  | gemini-2.0-flash    |
| `llama`    | Llama 3.1 70B        | Llama 3.3 70B     | —                   |
| `qwen`     | Qwen 2.5 72B         | Qwen 2.5 7B       | Qwen2.5-7B-Instruct |
| `deepseek` | —                    | DeepSeek          | DeepSeek-V3         |

ELEPHANT 的版本來自更早的交接筆記，尚未對照論文確認。
