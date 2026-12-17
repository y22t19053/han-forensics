# `han-forensics` · Project Breaking Ground (破土计划) Computational Philology & Five-Arts Forensics Engine

License: Code under **`GNU AGPL-3.0-only`** | Reconciled Archival Errata under **`CC BY-SA 4.0`**
Author: **Jason Yao** (`@y22t19053`)

## 初衷与方法 · Why This Exists

海外图书馆数以万计的中文与东亚写本早已被扫成高清图像，却因编目盲区长期贴着“年代未详、未定名”的标签沉睡库房。本项目走一条“小而美”的路子：用轻量代码与多模态脚本承担拉图、粗筛与全文检索的苦力，再逐字回到原刻本与印记做铁证对校，存疑处宁缺毋滥；所有考证直接化作馆员五分钟即可核实入库的编目勘误表与开源复核工具，让流散异国的无名手稿早日复世，也为古籍研究者省去重复探路的脚力。

Tens of thousands of Chinese and East Asian manuscripts sit digitized in overseas libraries under "Uncatalogued" or "Undated" labels—caught in the gap between Western cataloguing systems and classical philology. We keep our approach small, open, and verifiable: lightweight scripts and multimodal tools handle the heavy lifting of IIIF retrieval and candidate search, while every identification is clinched word-for-word against printed primary editions, leaving genuine uncertainties unmarked rather than guessed. Instead of locking findings behind slow journal queues, we ship curator-ready cataloguing tables, single-focus diagnostic crops, and reproducible open-source tools—so nameless overseas manuscripts return to light and fellow researchers can build straight from verified ground.

## Architecture: Five Deterministic Engines on One Spine

`han-forensics` (`v1.2.0`, **Project Breaking Ground / 破土计划**) unites five zero-fee computational philology and archival forensics engines:

1. **Blade 1 (`han_forensics.codicology` — 写印拓形制取证与散页拼合)**:
   - Normalizes heterogeneous museum shelfmarks (`Or 53` vs `Or (Chinese) 53`, `Or 45` vs `Or Chinese, 45(i)`, `Or 10` vs `Or 10i`) to collapse shattered single-page records back into unified physical volumes.
   - Separates genuine handwritten/hand-painted manuscripts (`9 / 60 = 15.0%` in the Wellcome undated `"Chinese manuscript"` corpus) from mislabelled printed editions (`49 / 60 = 81.7%`, spanning woodblock `刻本`, 1853 Hong Kong metallic movable-type `活字本`, Shanghai Saoye Shanfang `上海掃葉山房校印`, 1911 typeset plague gazette `鉛印官報`, and Japanese Edo `和刻本`) and white-on-black stone-stele ink rubbings (`2 / 60 = 3.3%`, 1124 Song `千金寶要` and 754 Tang Yan Zhenqing `東方先生畫贊碑陰記`).
   - Matches duplicate cross-decade B&W-microfilm vs color-flatbed rescans of the exact same physical leaf via 256-bit inner-crop perceptual difference hashing (`dHash = 38 / 256` on Wellcome `L0050539 == L0020660`).
2. **Blade 2 (`han_forensics.chronology_sat` & `han_forensics.cpsat_guangyun` — 《广韵》反切多音超图法庭、CP-SAT 最小割与年代不等式求解器)**:
   - Audits all **3,874** *Guangyun* (`廣韻`) small-rimes (`小韻`) and **3,872** two-character *fanqie* spellings against **25,334** character readings (`BYVoid/ytenx`), proving that **168 / 3,872 (`4.34%`)** upper spellers (`反切上字`) carry multiple distinct initials and **638 / 3,872 (`16.48%`)** lower spellers (`反切下字`) carry multiple sub-rime/tone classes (**280 / 3,872 = `7.23%`** across toneless rime bases).
   - Solves the exact global minimum polyphonic/*leige* (`類隔`) incidence-edge cut via multi-core **OR-Tools CP-SAT** (`OPTIMAL = 65 / 4,465` bipartite edges: `31` lexical reading cuts + `34` *fanqie*/*leige* cuts, automatically recovering classical `端/知` `'丁'`, `泥/孃` `'奴'`, and `幫/非` `'方'` cuts with `0` post-cut initial contamination across `89` pure connected chains; includes graceful exact fallback when `ortools` is absent) plus an unbiased $10^5$-permutation Phipson–Smyth rhyme-coherence $p$-value court.
   - Intersects cited-book publication anchors, Ming/Qing reign-year + 60-Jiazi (`六十甲子`) congruences, and Qing imperial personal-name taboo (`避讳`) bounds (e.g., bounding blind anonymous leaf `Or Chinese MS 99` `L0050712` = Guizhou *Baimiao tu* `百苗圖·猓玀` to **`[1821, 1911] CE`** via `雍正七年` (`TPQ >= 1729`), Daoguang taboo orthography `威寕` (`U+5BD5`, bottom `丌`), and Qing `國朝` elevation).
3. **Blade 3 (`han_forensics.entropy_anatomy` & `han_forensics.surprisal_gpu` — 汉语文本熵坍缩与词元惊奇度爆发度解剖刀)**:
   - Interoperable with `y22t19053/novel-lint` (`v0.3.0`), combining 6 deterministic syntactic/entropy invariants (`clause_length_cv`, `MATTR-50`, character bigram conditional entropy $H(c_t \mid c_{t-1})$, bureaucratic nominalization density, template-connector density, and `boilerplate_collapse_index`) with optional local GPU causal-LM token-surprisal dispersion ($s_t = -\log_2 P(x_t \mid x_{<t})$, burstiness $B$, lag-1 autocorrelation, and 16-token rolling IQR; strictly corpus-level anonymized aggregate metrics).

4. **Blade 4 (`han_forensics.fangji_wushu` — 传统医学与「山·医·命·相·卜」五术方技取证引擎)**:
   - Classifies pre-modern texts across Traditional Medicine and the classical Five Arts (`山` Daoist liturgy/daoyin, `医` clinical formulas/materia medica/meridians, `命` natal stem-branch *guansha*, `相` Yangzhai geomancy, `卜` *tongshu* almanacs & temple medical divination lots), demonstrating that **`49 / 83` records (`59.0%`, `32 / 60` physical works = `53.3%`)** of Wellcome's undated corpus belong to the TCM & Five-Arts ecosystem.
   - Audits regional/chronological materia medica aliases (`潞參` `TPQ >= 1757`, Lingnan `紅棉花`, `抱木神`, `炮姜`, `馬百良` `TPQ >= 1822`), woodblock/bookhouse imprints (`宏盛堂藏板`, `永順堂`, `賈詠笙敬刊`, `上海掃葉山房校印`), Suzhou apothecary numerals, meridian acupoint vulgar variants (`足太陰脾經` 21 points & `九針`), and Western romanization traps (`玉田王清任著` mistaken for MS title; RTL `熊膽散毒丸` misread as `"Yu-kan szu ying"`).


5. **Blade 5 (`han_forensics.luopan_astronomy` & `han_forensics.fangji_harvester` — 二十八宿赤道岁差罗盘定年器与四馆纯手抄 IIIF 采掘引擎)**:
   - Full 3D IAU 1976 Lieske equatorial precession solver across all 28 Chinese Lunar Mansions (`-200..1950 CE`), proving the exact `1202 CE` `觜–參` RA zero-crossing and decoding Wellcome `A642257` (`L0045144`) across all 28 carved rim widths (`觜半=0.5, 鬼二=2.0, 星六太=6.75` -> exact `365.250000` du, `0.00` L1 residual) as an 18-ring Huizhou Xiuning *Sanhe + Lai Buyi Cuiguan* compass.
   - Polite multi-archive IIIF v2/v3 pure-manuscript harvester (`Wellcome` × `Berlin Slg. Unschuld` `/dms/` anti-429 resolver × `Oxford Digital Bodleian` × `Paris BnF/IDP`), shipping **38** four-archive pure Five-Arts manuscripts (`16C`), **26** Wellcome Wave-2 blind slays (`Or 96` Tiandihui *Yaoping* cloth diploma, `MS 103` Yunnan album, `500 Arhats`), and **386** pre-1912 Public-Domain Berlin `Slg. Unschuld` manuscripts (`8070` *Zhuyou* `尚將食兵` key, `8911` *Yuanguang* scrying chain, `8239` `1893` dating fix).

## Empirical Benchmarks Included in `v1.2.0`

| Benchmark Suite | Dataset / Scope | Key Verified Finding | Reproducible Artifact / Command |
| :--- | :--- | :--- | :--- |
| **Wellcome Undated Chinese Corpus** | `83` live undated records (`60` physical works, 100% IIIF visually verified) | `49` printed works + `2` Tang/Song stone rubbings + `9` true MSS; `10` rotated scans ($90^\circ$/$180^\circ$); `L0050539 == L0020660` duplicate scan (`dHash 38/256`); blind `MS 99` cracked as `1821–1911 CE` `百苗圖·猓玀` (`威寕` taboo) | `benchmarks/wellcome_83/wellcome_83_reconciliation_v1.tsv` & `diagnostic_crops/` |
| **Guangyun Fanqie Hypergraph & CP-SAT Cut** | `3,874` *xiaoyun*, `3,872` *fanqie*, `476` upper spellers (`38` initials) | `168` (`4.34%`) polyphonic upper edges; exact CP-SAT global min-cut = **`65` edges** (`31` lexical + `34` *fanqie*/*leige*) -> **`0` contaminated components** in `0.58s` | `python -m han_forensics solve-guangyun-cuts --sieux-yonh SieuxYonh.txt --dzih Dzih.txt` |
| **Five-Arts (`山医命相卜`) & TCM Forensics** | `83` Wellcome records (`60` physical works) | **`49/83` (`59.0%`)** records (`32/60` works) are TCM & Five-Arts works (incl. `医×卜` `金花廟` medical lots & `医×命×相×卜` `大全通書`) | `python -m han_forensics scan-wushu --text "..."` |
| **Prose Entropy & GPU Surprisal** | Anonymized public-domain classical prose vs synthetic boilerplate | Classical prose: `5.06 bits/tok`, `BCI = 6.95` vs Synthetic boilerplate: `4.34 bits/tok` (`-0.72 bits` collapse), `BCI = 55.0` | `python -m han_forensics benchmark-surprisal` |

## Quick Start (Zero Paid Dependencies)

```bash
# 1. Triage all 83 undated Wellcome 'Chinese manuscript' records -> 60 physical works
python -m han_forensics triage-wellcome --manifest path/to/wellcome_undated_chinese_mss.json

# 2. Prove two IIIF scans (e.g. Color L0050539 vs B&W L0020660) are the exact same physical leaf
python -m han_forensics compare-scans L0050539.jpg L0020660.jpg

# 3. Audit Guangyun 3,874-xiaoyun polyphonic fanqie hypergraph & solve exact CP-SAT min-cut
python -m han_forensics audit-guangyun --sieux-yonh SieuxYonh.txt --dzih Dzih.txt
python -m han_forensics solve-guangyun-cuts --sieux-yonh SieuxYonh.txt --dzih Dzih.txt

# 4. Run 10^5-permutation Monte Carlo rhyme-coherence significance p-value test
python -m han_forensics test-rhyme-pvalue --sieux-yonh SieuxYonh.txt --dzih Dzih.txt --stanzas "東同空;支知奇;陽光霜;先天年"

# 5. Solve [TPQ, TAQ] historical dating bounds (e.g. Wellcome Or Chinese MS 99 -> [1729, 1820] CE)
python -m han_forensics solve-date --reign 雍正 --year 7 --avoid-taboo 寧
python -m han_forensics scan-wushu --text "金花廟 金花將軍仙方第十二：三分好炮姜，煎服乃安康，賈詠笙敬刊"
python -m han_forensics solve-date --reign 道光 --year 23 --jiazi 癸卯 --cite 達生編

# 6. Run deterministic entropy & optional local GPU causal-LM surprisal benchmarks
python -m han_forensics scan-entropy sample.txt
python -m han_forensics benchmark-surprisal

# 7. Run automated clean-room verification & repository hygiene suite
python -m unittest discover -s tests -v
```

## License & Open-Science Protection (`GNU AGPL-3.0-only`)

`han-forensics` is permanently free for libraries, museums, curators, students, and independent researchers worldwide. To prevent closed-source commercial SaaS platforms from wrapping this engine behind paywalls, all source code is strictly licensed under **`GNU AGPL-3.0-only`**, and all reconciled archival catalog errata tables and zero-EXIF diagnostic crops under `benchmarks/` carry **`CC BY-SA 4.0`** attribution protection (see `LICENSE`, `NOTICE`, and `CITATION.cff`).
