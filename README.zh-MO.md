# Lean Macau Law · 澳門法律雙語核驗

[English](README.md) · [Português](README.pt-MO.md) · [持續驗證](https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml)

本研究用 Lean 4 核驗澳門法規中、葡文本的條款結構和引用，再為經原刊核對的個案寫出可驗證的法律解讀。同一組事實可能在兩個模型中產生不同結果，原文的取義、適用版本和行政或司法實務仍須逐案交代。[研究範圍](CHARTER.md) · [個案、假設及法源](docs/LEGAL_MODELS.md)

## 樣本與語言覆蓋

固定名錄收錄 **3,481 部**本地法規，包含特區立法會法律 441 部、特區行政法規 917 部、回歸前本地法律 340 部及法令 1,783 部。每部至少編入一個條號。**2,653 部中葡兩語均有條號，828 部本版只編入葡文**。雙語記錄中有兩部採用原刊 OCR 節錄。第 6/87/M 號法令從葡文印本恢復了 42 個標題，正文義務尚待提取。有些歷史中文本另刊於其他期數，來源表保留已定位的原件。[固定名錄](data/census.tsv) · [逐部逐語覆蓋表](results/language-coverage.tsv) · [原件網址、頁碼與指紋](data/sources.tsv)

研究另收《基本法》中葡正文各 145 條，以及 16 部獨立刊載的法典或法律制度。條號、層級、引用均按語言分開計算。供引用查找使用的簡寫地址另行列數，同一法定款項可有多個地址。[全庫統計](results/counts.json)

## 如何閱讀結果

同一來源條款在中葡兩語指向不同目標，會進入候選表。研究者可由文書、語言和條款位置回查是哪一版本的哪一句產生差異。各表分別按引用、條號或文書等單位計數。舊版 23 行「文種誤引」已逐行查核，兩行有中文印本支持。工業產權制度第 302 條所引條號已於 2025 年 1 月 7 日起修正。[分類及已核案例](docs/DEFECT_TAXONOMY.md) · [逐行公報證據](evidence/enactment-type-review.tsv)

例子是回收業資助。按第 32/2018 號行政法規第十二條的字面門檻，資助金額恰為澳門元二十萬元時，中文同時滿足一次付清及分期發放的條件，葡文只滿足分期條件。兩種安排的首期到款相差五萬元。要判斷某一宗申請實收多少，還需該案批給資料。[Lean 模型](MoLaw/Bilingual.lean) · [《公報》](https://bo.dsaj.gov.mo/bo/i/2018/47/regadm32_cn.asp)

## 復現

安裝 Python 3.11 及庫內指定的 Lean 4.12.0 後，在倉庫根目錄執行以下指令。建置會編譯全部 76 個分片，再從公開結構快照重建和逐位元組比較產物。[復現指南](REPRODUCE.md)

```sh
python3 -m pip install -r requirements.txt
python3 -B -m unittest discover -s tests
bash tools/build-all.sh
```

作者為澳門大學政府與行政學系 Weiwen Yin。[引用資訊](README.md#author-and-citation) · [MIT 授權](LICENSE)
