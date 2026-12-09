<p align="center">
  <img src="assets/banner.svg" alt="Lean Macau Law · 澳門法律形式化驗證" width="900">
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>繁體中文（澳門）</strong> · <a href="README.pt-MO.md">Português (Macau)</a> · <a href="docs/DEFECT_TAXONOMY.md">缺陷分類學總表</a> · <a href="REPRODUCE.md">復現指南</a> · <a href="CHARTER.md">項目憲章</a>
</p>

<p align="center">
  <a href="https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml"><img src="https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml/badge.svg" alt="Lean 4 Kernel Verification"></a>
  <img src="https://img.shields.io/badge/Lean_4-v4.12.0-0B3D36" alt="Lean 4 v4.12.0">
  <img src="https://img.shields.io/badge/Theorems-30%2C043_(0_sorry)-C59B27" alt="30,043 Theorems">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License"></a>
</p>

# Lean Macau Law · 澳門法律形式化與雙語核驗

以 **Lean 4 定理證明器**對澳門特別行政區全部本地法規、十六部獨立大法典及《澳門基本法》（**中文、葡文雙正式語文**）進行結構化編碼與內核級形式化驗證，統一檢驗三個核心規範函數：

- **`Ref`（引用完整性）**：條、款、項內部引用、跨法規引用及「上款／前數款」相對引用的存在性與邊界；
- **`Status`（跨時間效力）**：依《民法典》第 6 條第 4 款（「廢止一法律之法律被廢止時，不引致先前被該法律廢止之法律再生效」）及暫停生效事件序列的歷史重演；
- **`Eq`（中葡雙語規範等價）**：雙語條號結構、引據目標、數值區間分區完備性、道義模態與體系解釋收斂條件。

> **版權與法律聲明**：本倉庫嚴格遵循「**不發全文，只發結構**」原則，僅發佈法條層級雙射座標（`ns × art × suf × par × item`）、引用圖邊與 Lean 4 證明定理，不轉載《澳門特別行政區公報》或「搜法易」受保護之全文編排。形式化內核檢查旨在定位結構、引據與給定解釋模型下的邏輯分歧，不構成具有拘束力的法律解釋；權威條文請查閱印務／法務局公報網站（[bo.dsaj.gov.mo](https://www.bo.dsaj.gov.mo)）。

---

## 覆蓋規模與內核驗證看板

全部計數由 [`tools/generate.py`](tools/generate.py) 自動生成並經 [`tools/verify_repo.py`](tools/verify_repo.py) 逐行對賬（詳見 [`results/counts.json`](results/counts.json)）：

- **本地法規普查覆蓋率**：**`3,481 / 3,481`（`100.00%`）**（涵蓋 1999 年後全部特區立法會法律 `441` 部、特區行政法規 `917` 部，以及 1976–1999 年本地法律 `340` 部、法令 `1,783` 部）
- **憲制性法律與十六部大法典**：
  - **《澳門特別行政區基本法》**：中、葡文各 `145` 條（[`MoLaw/BasicLaw.lean`](MoLaw/BasicLaw.lean)）
  - **十六部獨立刊載法典／規章（`16 / 16`）**：《民法典》《民事訴訟法典》《商法典》《刑事訴訟法典》《刑法典》《工業產權法律制度》《民事登記法典》《公證法典》《行政訴訟法典》《行政程序法典》《物業登記法典》《法院訴訟費用制度》《商業登記法典》《道路法典規章》《勞動訴訟法典》《道路法典》
- **已形式化獨立法律文書總數**：**`3,498` 部**（共 **`6,168` 份官方語文文本**：含 `2,670` 對中葡雙語配對文本［含原刊 OCR 恢復 2 部］及 `828` 部回歸前僅具葡文電子正文之歷史法規）
- **編碼條數（Articles）**：**`129,913` 條**
- **編碼款項細分節點（Subdivisions）**：**`504,777` 個**（合計 **`634,690`** 個可尋址規範節點）
- **Lean 4 內核校驗交叉引用數**：**`73,490` 條**（內部引用 `25,232`、跨法規外部引用 `20,899`、相對款項引用 `27,359`）
- **Lean 4 內核通過定理總數**：**`30,043` 條定理**（分佈於 `83` 個 `.lean` 文件，**`0 sorry` · `0 admit` · `0 axiom`**）。

---

## 代表性實證發現（嚴格區分立法缺陷、修法引用腐爛與網頁匯編瑕疵）

詳見 [`docs/DEFECT_TAXONOMY.md`](docs/DEFECT_TAXONOMY.md) 及 `results/*.tsv`：

1. **大法典與 2024 年適應化重刊法中的「層級詞錯稱」**：
   - **《商法典》第 811 條第 1 款**：中文在**第一款**誤寫「一、**上款**所指責任……」，葡文正確寫為 *o artigo anterior*（指第 810 條）。
   - **第 27/2024 號法律重刊文本（`ns10`）第 54 條第 1 款**：中葡兩文均在**第一款**誤引「**上款**／*no número anterior*」（原意指第 53 條）。
   - **第 26/2024 號法律重刊《稅務鼓勵法律》（`ns2`）第 4 條第 1 款 e 項**：中文誤將「上項 `d)` 工業不動產」寫成「上款」，葡文 e 項則字面漏掉工業用途限定（[`MoLaw/Bilingual.lean`](MoLaw/Bilingual.lean) 已建立三層證明：結構懸空、第 1 款 10 萬澳門元稅額反例、以及併入第 4 款「維持同一業務」後的體系解釋收斂定理）。
2. **大法典罰則共同懸空引用**：
   - **《工業產權法律制度》第 302 條**（最高 50 萬澳門元罰款）：中葡兩文均援引「第 236 條**第 1 款** b 項」，惟第 236 條全條無分款。
3. **局部廢止後遺「活體引用腐爛」（Citation Rot）**：
   - **第 9/2018 號法律《設立市政署》第 30 條第 2 款**：仍引用已被廢止的第 20 條第 2 款（`二**` / `2**`）。
4. **法規文種錯引（`23` 處，見 [`classified-external-miscitations.tsv`](results/classified-external-miscitations.tsv)）**：
   - 如 **第 46/2021 號行政法規**葡文四處把藥劑活動法令 *`Decreto-Lei n.º 58/90/M`* 錯引為 *`Lei n.º 58/90/M`*；**第 17/2009 號行政法規**把 *`DL 35/96/M`* 錯引為 *`Lei 35/96/M`*。
5. **官方公報網頁 HTML 匯編漏標（T3 數據庫缺陷）**：
   - **《民法典》**公報中文 HTML 漏排「第八百五十一條」與「第一千三百九十九條」標題標籤，致其正文被併入第 850 及 1398 條（葡文 `2,116` 條 vs 中文 `2,114` 條）。

---

## 本地驗證命令

```bash
git clone https://github.com/Witmanyin/lean-macau-law.git
cd lean-macau-law
bash tools/build-all.sh          # 低內存逐分片內核驗證（適合 6-7 GB 機器與 CI）
lake build && python3 -B tools/verify_repo.py   # 多核並行全量構建
```

## 作者與授權

- **作者**：Weiwen Yin（澳門大學政府與行政學系 · Department of Government and Public Administration, University of Macau，`wwyin@um.edu.mo`）
- **開源協議**：MIT License（[`LICENSE`](LICENSE)）
