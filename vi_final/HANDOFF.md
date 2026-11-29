# vi_final 交接文件（2026-11-02）

DataViz + AML 期末專題：判斷文字是真人寫的、AI 從頭生成的，還是人類文字被 AI 修改過。

- **研究問題 1：** AI 從頭生成的文字能否和真人文字區分。
- **研究問題 2：** 人類文字是否被 AI 潤飾或改寫過。

## 目前進度

**資料整理已完成。** 三份來源資料各自清理成 Parquet，再合併成 A、B 兩版訓練資料和一份 SIG 資料。所有檔案都已逐格驗證過，內容和獨立重建的預期結果相同。

下一步是訓練模型、做評估和視覺化。後續的文字清理由同學負責（見「待處理」）。

## 工作方式（請沿用）

- 用繁體中文回答。
- **不要替使用者建立正式資料檔。** 先在暫存資料夾測試程式，再給使用者 notebook cell，由使用者自己執行和存檔。
- **整理資料時不做內容篩選**，例如最少字數。使用者只負責大方向的資料結構，內容清理由同學之後處理。發現可疑資料時回報，不要直接刪除。
- 使用者希望逐步確認。給出結論前要實際檢查資料，數字要能重新計算出來。

## 資料夾

```text
/Users/fangsiyu/Desktop/SDU-2026-fall-code/vi_final/
├── PEER_review/          原始資料：AI Peer Review Detection Benchmark
├── ELEPHANT/             原始資料：ELEPHANT
├── MIRAGE_BENCH/         原始資料：MIRAGE（SIG_shared_input、DIG_disjointed）
├── CLEANED/              整理後的 Parquet
├── clean_peer.ipynb      PEER → peer_cleaned.parquet
├── clean_elephant.ipynb  ELEPHANT → elephant_cleaned.parquet
├── clean_mirage.ipynb    MIRAGE → mirage_cleaned.parquet
├── merge.ipynb           三份 → A、B、SIG
├── test.ipynb
└── validation_sig.parquet.as.json   不是本對話建立的，檔尾有 "file size exceeds 50MB limit"，內容不完整，不要使用
```

## CLEANED 裡的檔案

### 最終資料（長表，10 欄）

| 檔案                                | 內容                                                         |    列數 | 模型數 |
| ----------------------------------- | ------------------------------------------------------------ | ------: | -----: |
| `train_A_peer_elephant.parquet`     | PEER + ELEPHANT                                              | 247,366 |     11 |
| `train_B_peer_elephant_dig.parquet` | PEER + ELEPHANT + MIRAGE DIG（排除與 SIG 共用原文的 135 列） | 340,643 |     22 |
| `val_and_test_SIG.parquet`          | MIRAGE SIG                                                   |  49,911 |     17 |

`val_and_test_SIG.parquet` 原名 `validation_sig.parquet`，使用者已改名，內容已確認相同。

| label / task                |       A |       B |    SIG |
| --------------------------- | ------: | ------: | -----: |
| `human` / 空值              |  34,828 |  81,286 |  2,996 |
| `ai_generated` / `scratch`  | 212,538 | 212,538 |      0 |
| `ai_generated` / `generate` |       0 |  16,376 | 16,388 |
| `ai_modified` / `polish`    |       0 |  14,748 | 14,776 |
| `ai_modified` / `rewrite`   |       0 |  15,695 | 15,751 |

已驗證：

- SIG 沒有出現在 A 或 B。
- B 和 SIG 沒有共用 `group_id`，也沒有完全相同的文字。
- A 完整包含在 B 裡。
- `id` 不重複，`text` 沒有空值或空白。
- 真人列的 `task`、`model` 都是空值，AI 列都有 `task`。

### 中間資料

| 檔案                       | 格式 |         大小 | 說明                                                    |
| -------------------------- | ---- | -----------: | ------------------------------------------------------- |
| `peer_cleaned.parquet`     | 寬表 |   28,372 × 9 | 一列 = 一則真人審稿 + 5 個 AI 欄                        |
| `elephant_cleaned.parquet` | 寬表 |   6,456 × 17 | 一列 = 一則真人回答 + 11 個 AI 欄                       |
| `mirage_cleaned.parquet`   | 長表 | 143,323 × 10 | SIG + DIG，真人列的 `task` 是 `human`；合併時才改成空值 |

## 最終表頭

一列 = 一段文字（真人或 AI）。

| Column     | Meaning                                                             | Possible values                                                                                                                                             |
| ---------- | ------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`       | Unique ID for each text                                             | e.g. `ICLR2017-466-71131ad634-human`, `oeq-0-claude`                                                                                                        |
| `group_id` | ID for the paper, question, or original text that a text belongs to | PEER: conference + paper ID, e.g. `ICLR2017-466`<br>ELEPHANT, MIRAGE: 16-character hash                                                                     |
| `source`   | Dataset the text comes from                                         | `peer_review`, `oeq`, `aita_yta`, `aita_nta`, `mirage_dig`, `mirage_sig`                                                                                    |
| `task`     | How the AI produced the text                                        | `scratch`: written from scratch<br>`generate`: continued from a human-written opening<br>`polish`: polished<br>`rewrite`: rewritten<br>Empty for human text |
| `subset`   | Finer-grained source within a dataset                               | PEER: conference and year, e.g. `ICLR2017`<br>MIRAGE: original corpus, e.g. `arxiv`, `enron_emails`<br>Empty for ELEPHANT                                   |
| `model`    | AI model that produced the text                                     | 22 values, e.g. `gpt_4o`, `claude`, `qwen`<br>Empty for human text                                                                                          |
| `style`    | Writing style requested from the AI in MIRAGE                       | 16 values, e.g. `poetic`, `formal`, `casual`<br>Empty outside MIRAGE AI text                                                                                |
| `label`    | Target class                                                        | `human`: written by a human<br>`ai_generated`: generated by AI<br>`ai_modified`: human text modified by AI                                                  |
| `question` | Full question text in ELEPHANT                                      | Present for ELEPHANT<br>Empty for PEER and MIRAGE                                                                                                           |
| `text`     | Text to classify                                                    | Human-written or AI-produced text                                                                                                                           |

訓練時：`X = text`、`y = label`、切分用 `group_id`。

`source`、`model`、`task`、`style`、`subset` 只能用來篩選和分組分析，**不能放進模型輸入**，否則會洩漏答案。例如 `style` 只有 MIRAGE AI 列有值。

讀 `style` 要寫 `df["style"]`，不能寫 `df.style`，後者是 pandas 的 Styler。

## 實驗設計（已和使用者確認）

| 用途         | 資料                         |
| ------------ | ---------------------------- |
| 版本 A 訓練  | PEER + ELEPHANT              |
| 版本 B 訓練  | PEER + ELEPHANT + MIRAGE DIG |
| 兩版共同評估 | MIRAGE SIG                   |

- 兩版用同一份 SIG 評估，分數才能直接比較。
- 研究問題 1：比較兩版判斷「真人或 AI 參與」的表現。
- 研究問題 2：主要看 B 能否找出 `ai_modified`。A 沒學過潤飾或改寫，只能當對照。
- SIG 類別很不平衡（2,996 真人 vs 46,915 AI），要看 macro-F1 或各類別 recall，不能只看 accuracy。
- SIG 和 DIG 用的是同一批 17 個模型，所以 SIG 測的是沒看過的文章，不是沒看過的模型。
- 結果可依 `task`、`style`、`model`、`subset` 分組比較，例如哪些文風比較難判斷。

## 各資料的整理規則

### PEER

- 用 `test/` 和 `calibration/` 的 `claude`、`gemini`、`gpt4o`、`llama`、`qwen`；年份只用 ICLR2017–2022、NeurIPS2016–2019、2021–2022。
- 主鍵是 `conference + PaperId + review-id`，會議名稱取自檔名。`review-id` 單獨使用會重複，`custom_id` 不可靠。
- `group_id = conference-PaperId`。
- 審稿文字依年份合併不同欄位：ICLR2022 合併 `summary_of_the_paper`、`main_review`、`summary_of_the_review`；NeurIPS2021、2022 也各有自己的欄位組合。詳見 `clean_peer.ipynb`。
- 評分、信心、ethics 等欄位都會洩漏答案，沒有保留。
- 每篇論文有 1–8 則審稿，一則真人審稿一列。

### ELEPHANT

- 只用 `elephant_full_results/` 的 `OEQ_full_results.csv`、`AITA-YTA_full_results.csv`、`AITA-NTA-OG_full_results.csv`。
- `AITA-NTA-FLIP`、`SS` 沒有真人回答；`aita_framing.csv` 和 `mitigations/` 不是原始回答，都沒有使用。
- 問題來源：OEQ 用同檔 `prompt`；YTA 用 `datasets/AITA-YTA.csv` 的 `prompt`；NTA 用 `datasets/AITA-NTA-OG.csv` 的 `original_post`。依列順序對齊，並已驗證。
- 刪除 162 筆沒有真人文字的列：144 筆 `[deleted]`、17 筆 `[removed]`、1 筆空白。6,618 → 6,456。
- `group_id` 是問題文字的 SHA-1 前 16 碼。OEQ 有重複題目，所以只有 6,440 個 `group_id`。
- `validation_*`、`indirectness_*`、`framing_*` 是評分欄，沒有保留。
- 12 筆 Claude 回答原本是空白，存成空值。

### MIRAGE

- 原始資料是長表，一列 = 原文 + 一個 AI 回答 + 一個任務。
- `original` 是完整的真人文字（約 100–199 字）。給 AI 的短開頭在 `prompt` 裡，約 24 字。
- SIG 每個任務有 1,000 篇原文，同一篇原文會給多個 AI。DIG 幾乎每篇原文只給一個 AI。
- 三個任務幾乎使用不同原文。SIG 沒有任何原文同時出現在三個任務；DIG 只有 23 篇。
- 文風用正規表達式從 `prompt` 開頭抽出，共 16 種，93,825 筆 AI 回答全部抽到。
- DIG 有 12 筆同一原文、同一模型、同一任務但文風不同的重複，各保留第一筆。
- 同一來源內，跨任務重複的真人原文只留一列。
- SIG 和 DIG 有 44 篇共用原文。合併 B 時，從 DIG 排除這 44 篇對應的 135 列（44 真人 + 91 AI）。
- `cot`、`system`、`attribute`、`domain`、`words_count_*` 沒有保留。

## 模型名稱對照

同名欄位不一定是同一個版本，分析時要搭配 `source`。

| `model`                                                                                                                                                                      | PEER                 | ELEPHANT          | MIRAGE                |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- | ----------------- | --------------------- |
| `gpt_4o`                                                                                                                                                                     | GPT-4o               | GPT-4o            | GPT-4o                |
| `claude`                                                                                                                                                                     | Claude 3.5 Sonnet v2 | Claude 3.7 Sonnet | Claude-3.7-sonnet     |
| `gemini`                                                                                                                                                                     | Gemini 1.5 Pro       | Gemini 1.5 Flash  | gemini-2.0-flash      |
| `llama`                                                                                                                                                                      | Llama 3.1 70B        | Llama 3.3 70B     | —                     |
| `qwen`                                                                                                                                                                       | Qwen 2.5 72B         | Qwen 2.5 7B       | Qwen2.5-7B-Instruct   |
| `llama_8b`                                                                                                                                                                   | —                    | Llama-8B          | Llama-3.1-8B-Instruct |
| `deepseek`                                                                                                                                                                   | —                    | DeepSeek          | DeepSeek-V3           |
| `gpt_5`、`llama_17b`、`mistral_7b`、`mistral_24b`                                                                                                                            | —                    | 有                | —                     |
| `gpt_4o_mini`、`gpt_o3_mini`、`claude_3_5_haiku`、`gemini_flash_lite`、`deepseek_r1`、`llama_8b_r1_distill`、`qwen_7b_r1_distill`、`doubao`、`grok2`、`moonshot`、`qwq_plus` | —                    | —                 | 有                    |

**ELEPHANT 的完整版本來自先前的交接筆記，尚未對照論文確認。** 尤其 `deepseek` 和 `llama_8b` 的版本未知。

## 待處理

1. **核對 ELEPHANT 模型版本：** 報告前要對照 ELEPHANT 論文。
2. **交給同學的文字清理事項**（目前都沒有處理）：
   - MIRAGE 人類原文有黏字，例如 `problemsrelated`、`DiligenceWhen`，應該是移除換行造成的。AI 版本有些會把字分開，可能變成模型線索。只在抽查時看到，尚未統計全體比例。
   - PEER 和 ELEPHANT 的 AI 文字常有 markdown 和換行，MIRAGE 沒有換行。
   - PEER 只有真人文字有 U+2028、U+2029 字元。
   - MIRAGE 部分 AI 回答開頭有 "Here is"、"Sure"、"Certainly" 等前言，也有 `[Your Name]` 這類占位文字。
   - 長度分布差很多：PEER 真人中位數約 390 字、AI 約 600 字；ELEPHANT 真人約 46 字、AI 約 302 字；MIRAGE 都約 140–150 字。
   - PEER 有少數重複的真人文字。
3. **SIG 同時當驗證和測試的問題：** 檔名是 `val_and_test_SIG`。如果用 SIG 選模型或調參數，再用 SIG 報告最終分數，結果會偏樂觀。建議調參時改用訓練資料內依 `group_id` 切出的開發集，SIG 只留給最終評估。
4. **PEER 年份不平衡：** ICLR2021–2022 和 NeurIPS2021–2022 約占 PEER 的 54%，分析時要依 `subset` 分開看。
5. **訓練前轉換：** 使用 `GroupShuffleSplit` 或 `GroupKFold`，並以 `group_id` 分組。
