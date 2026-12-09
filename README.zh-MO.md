# Lean Macau Law · 澳門法律雙語核驗

[English](README.md) · [Português](README.pt-MO.md) · [持續驗證](https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml)

一筆剛好二十萬澳門元的回收業資助，首筆應發放多少？本研究從這類問題出發，比較澳門法規的中葡文本如何適用於同一組事實。先在整個語料庫核對條號與引用，再選取個案，用 Lean 4 驗證不同解讀會產生甚麼具體結果。[研究範圍](CHARTER.md) · [個案、假設及法源](docs/LEGAL_MODELS.md)

## 樣本與語言覆蓋

固定名錄收錄 **3,481 部本地法規**，包括特區立法會法律 441 部、特區行政法規 917 部、回歸前本地法律 340 部及法令 1,783 部。每部至少編入一個條號。**2,653 部在中葡兩語均有條號，其餘 828 部本版只編入葡文條號。** 語料庫另收《基本法》中葡正文各 145 條，以及 16 部獨立刊載的法典或法律制度。[固定名錄](data/census.tsv) · [逐部逐語覆蓋表](results/language-coverage.tsv)

覆蓋表標明節錄與僅有標題的情形。例如，兩部法規的雙語記錄採用原刊 OCR 節錄，第 6/87/M 號法令則從葡文原刊恢復了 42 個條文標題。部分歷史中文本另刊於其他期數，已找到的原件可在來源表查閱。[原件網址、頁碼及 SHA-256](data/sources.tsv) · [全庫統計](results/counts.json)

## 如何閱讀結果

**條文引用。** 在 **152 部文書的 210 個位置**，中葡記錄從同一個已編碼位置引向不同的條文集合。其中 192 處見於本地法規名錄，18 處見於另列的法典或法律制度。結果表列出來源位置及兩語分別引用的條號，方便逐處回查《公報》，判斷對應條款的法律效果是否有差異。[逐處比較結果](results/classified-bilingual-citation-sites.tsv) · [分類及已核案例](docs/DEFECT_TAXONOMY.md)

**二十萬元的資助門檻。** 按第 32/2018 號行政法規第十二條的字面解讀，獲批金額恰為二十萬澳門元時，中文同時符合一次付清和分三期發放的條件，葡文在該金額只適用分期安排。Lean 驗證了兩種安排的首筆金額分別為二十萬元和十五萬元，**相差五萬澳門元**。若要確定某宗申請實收多少，還須查閱該案的批給決定。[Lean 模型](MoLaw/Bilingual.lean) · [《公報》原文](https://bo.dsaj.gov.mo/bo/i/2018/47/regadm32_cn.asp)

已核個案可追溯至原刊頁碼和修訂條款。例如，《工業產權法律制度》第 302 條所引條號的修正於 2025 年 1 月 7 日生效。[逐行公報證據](evidence/enactment-type-review.tsv) · [修訂依據](evidence/reference-history.tsv)

## 復現

安裝 Python 3.11 及庫內指定的 Lean 4.12.0 後，在倉庫根目錄執行以下指令。建置會編譯全部 76 個分片，再從公開結構快照重建和逐位元組比較產物。[復現指南](REPRODUCE.md)

```sh
python3 -m pip install -r requirements.txt
python3 -B -m unittest discover -s tests
bash tools/build-all.sh
```

作者為澳門大學政府與行政學系 Weiwen Yin。[引用資訊](README.md#author-and-citation) · [MIT 授權](LICENSE)
