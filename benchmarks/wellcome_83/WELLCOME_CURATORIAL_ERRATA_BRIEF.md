# Wellcome Collection Undated "Chinese Manuscript" Corpus: 83-Record -> 60-Work Forensic Audit

Author: Jason Yao (`@y22t19053`)
Data License: Creative Commons Attribution-ShareAlike 4.0 International (`CC BY-SA 4.0`)
Engine License: GNU Affero General Public License v3.0 only (`AGPL-3.0-only`)

## 1. Complete 100% Visual IIIF Census (83 Catalogue Entries -> 60 Physical Works)

Querying the Wellcome Collection Catalogue API v2 for online items titled `"Chinese manuscript"` with empty structured production dates (`production.dates = []`) yields **83** live entries. Full-frame IIIF Image API v2 inspection of all 83 scans combined with `han-forensics` (`codicology` shelfmark normalization, 256-bit inner-crop `dHash` duplicate-leaf matching, dark-ground rubbing photometry, and `[TPQ, TAQ]` taboo/colophon dating) collapses the 83 entries into **60 distinct physical works**:

| Physical Medium Verified on IIIF Scan | Distinct Works | Catalogue Records | Share of Physical Works |
| :--- | :---: | :---: | :---: |
| **Printed Editions** (Chinese woodblock `刻本`, 1853 HK metallic movable-type `活字本`, Shanghai Saoye Shanfang `掃葉山房` edition, 1911 typeset newspaper `鉛印官報`, & 2 Japanese Edo woodblock reprints `和刻本`) | **49** | **70** | **81.7%** |
| **White-on-Black Stone-Stele Ink Rubbings** (`白字黑底石刻拓本`, automatically flagged by `inner_dark_ratio > 0.42`) | **2** | **2** | **3.3%** |
| **Genuine Handwritten / Hand-Painted Manuscripts** (`真迹寫本 / 彩繪圖冊`) | **9** | **11** | **15.0%** |
| **Total Reconciled Corpus** | **60** | **83** | **100.0%** |

## 2. Five Systemic Cataloguing Error Classes & Flagship Identifications

1. **Cross-Shelfmark Shattered Joins & Cross-Decade Duplicate Rescans (`23` redundant records across `6` multi-record works)**:
   - **`Or 53` + `Or (Chinese) 53` (`5` records -> `1` physical 1805 woodblock book)**: Four untitled entries (`uub68psp` `L0050538`, `spup6kdr` `L0050539`, `whwbvcvw` `L0050540`, `v4qj25za` `L0050541`, `"Chinese Manuscript, number 53"`) join `z2t9kdyg` (`L0020660`) as Alexander Pearson & Sir George Thomas Staunton's **1805** Canton woodblock treatise **`暎咭唎國新出種痘奇書`** (first treatise introducing Jennerian cowpox vaccination to China). Inner-crop 256-bit `dHash` proves color scan `L0050539` and B&W microfilm scan `L0020660` are **two scans of the exact same physical leaf** bearing ink numeral `7` (`Hamming = 38 / 256`, showing `此臂形一點處即種痘方位也`, `象牙小簪`, and `外科小刀`).
   - **`Or 45` + `Or Chinese, 45(i)` (`8` records -> `1` woodblock edition)**: Seven untitled `Or 45` entries (`L0050531..L0050537`) join `ubegcvkc` (`L0020837`) as a **woodblock print** of **`銀海精微`** (`唐孫真人原本 / 銀海精微 / 二酉堂藏板`, centerfold fishtail carved `銀海精微 | 卷上`).
   - **`Or 10` + `Or 10i` (`7` records -> `1` Ming/Qing woodblock book)**: Untitled entries `L0050516..L0050521` + `L0050612` are a woodblock print (`梅青樓刻本`) of Zhang Shixian's **`圖註王叔和脈訣`** (`圖註脉訣叙：四明張君世賢字天成者…版心鐫「梅青樓」`).
   - **`Or (Chinese) 98` (`4` records)**: Woodblock-engraved sheets of Li Zhaoluo's **1832** imperial map **`皇朝一統輿地全圖`** (`L0020667..L0020670`).
   - **`Or Chinese MS 103` (`3` records)**: Genuine Qing hand-painted Yunnan ethnographic album **`雲南營制苗蠻圖冊`** (`白倮儸`, `夷人`, `僕喇`, `L0020857..L0020859`).
   - **`Or (Chinese) 104` (`2` records)**: Fine folio woodblock **`影宋繪圖爾雅音圖`** (`TPQ >= 1801`, `L0020671..L0020672`).

2. **Newly Cracked Blind Anonymous Manuscript (`Or Chinese MS 99`, `r6pz67px`, `L0050712`)**:
   - Catalogued with zero title, zero date, and empty description as `"First page of Chinese manuscript no. 99, including an illustration showing a group of Chinese ladies"`.
   - Visual transcription identifies it as a genuine Qing hand-painted Guizhou ethnographic *Baimiao tu* album leaf **`百苗圖·猓玀`** depicting the Yi female chieftain **`女官耐德`** (`Naide`). The accompanying calligraphy elevates `國朝` (`抬頭`) and records: `本盧鹿，在威寧等處…國朝康熙三年改土歸流，置威寧府；雍正七年改州，隸大定府…`.
   - Intersecting the Qing elevation `國朝` (`TAQ <= 1911`), the administrative change `雍正七年` (`TPQ >= 1729`), and the two occurrences written **`威寕`** (`U+5BD5`, replacing bottom `丁` with `丌` per the **1821 CE** Daoguang Emperor `旻寧` personal-name taboo orthography) bounds this leaf to **`1821–1911 CE` (Daoguang–Xuantong; hard administrative `TPQ >= 1729`)**.

3. **Two White-on-Black Stone-Stele Ink Rubbings Caught Automatically (`Or Chinese, 59` & `Or Chinese, 181 i`)**:
   - **`Or Chinese, 59` (`fs6z4udn`, `L0020887`, `inner_dark_ratio = 0.7723`)**: Stone-stele ink rubbing (`白字黑底石刻拓本`) of Guo Si's **1124 CE (Song Xuanhe 6)** Yaowangshan medical stele **`千金寶要`** (`有疾不能療之者非忠孝也`).
   - **`Or Chinese, 181 i` (`qvwpkpns`, `L0020681`, `inner_dark_ratio = 0.4506`)**: Stone-stele calligraphy copybook ink rubbing of Tang master Yan Zhenqing's (`顏真卿`) **754 CE (Tianbao 13)** **`東方先生畫贊碑陰記`** (`「［廟］西南一里，先生形像，今則捏素［為之］」`).

4. **Explicitly Dated Prints, Title Misreadings, & Japanese Edo Editions (`和刻本`)**:
   - **`Or (Chinese) 64` (`afbmbrnf`, `L0020661`)**: `"Yu-kan szu ying"` misreads the right-to-left woodblock header **`熊膽散毒丸`** (`丸毒散膽熊`) on a cinnabar-stamped Cantonese pharmacy handbill of **Ma Pak Leung Kwai Ning Tong (`馬百良貴寧堂`, est. 1822, Foshan `佛山鎮豆豉巷`)**.
   - **`Or Chinese, 39` (`awa3avj7`, `L0020814`)**: Woodblock **`增補達生編`** explicitly carved **`道光二十三年歲次癸卯夏仲之月榕東郭學埏拜序幷刷送`** (**Summer 1843 CE**).
   - **`Or Chinese, 180` (`ehxpxevh`, `L0020680`)**: Metallic movable-type titlepage **`約翰真經釋略`** explicitly printed **`咸豐三年鐫 / 香港英華書院活字印刷`** (**1853 CE**, Hong Kong Anglo-Chinese College Press, Benjamin Hobson).
   - **`Or (Chinese) 168` (`u23cht48`, `L0020675`) & `Or (Chinese) 165` (`vzcv47qn`, `L0020674`) & `Or Chinese, 54` (`qmufkzaf`, `L0020838`)**: Explicitly dated on scan to **1855 CE** (`咸豐五年新鐫讀本 / 文帝四字經`), **Spring 1870 CE** (`同治九年春月 / 敦善行編 / 兼善堂敬刊`), and **27 January 1911 CE** (`宣統二年十二月二十七日 / 奉天全省防疫總局 / 臨時刊發·防疫官報 第一號`).
   - **`Or (Chinese) 23c` (`sg7sjwne`, `L0020653`) & `Or (Chinese) 20` (`haum3e3b`, `L0020652`)**: Publisher imprint `江蘇上海墨海書館` (on Hobson's **1851** `全體新論`) and author credit `玉田王清任著` (on Wang Qingren's **1830** `醫林改錯`) were catalogued as manuscript titles.
   - **`Or Chinese, 42 i` (`xtfqnjmp`, `L0020815`) & `Or Chinese, 70` (`nz6qqsrn`, `L0020822`)**: Japanese Edo woodblock medical reprints (**`和刻本`**) of `喉科指掌` and `癰疽神秘灸經` (stamped `鐵研齋藏`).

5. **Ten $90^\circ$ or $180^\circ$ Mis-Oriented IIIF Scans**:
   - **Rotated $90^\circ$ CCW (`3` scans)**: `Or (Chinese) 14` (`L0020650`, true medical MS citing 1594 `魯府禁方`), `Or Chinese, 48` (`L0020816`, early left-to-right horizontal surgical bandaging manual `布帶裹紮法`), and `Or Chinese, 173` (`L0020679`, true Yangzhai fengshui manuscript `玉尺經通翰經真正序`).
   - **Rotated $180^\circ$ Upside Down (`5` scans)**: `Or Chinese, 2` (`L0020834`, 1858 `西醫五種`), `Or Chinese 35IC` (`L0020658`, 1858 `婦嬰新說`), `Or (Chinese) 29` (`L0020655`, Shanghai lithograph `上海掃葉山房校印` `改良外科圖說`), `Or (Chinese) 28 i` (`L0020654`, woodblock `瘡瘍經驗全書`), and `Or Chinese, 182` (`L0020860`, genuine Qing hand-painted numismatic coin album citing `洪遵《泉志》`).

All 83 row-level reconciliations are provided in `wellcome_83_reconciliation_v1.tsv`, accompanied by 8 zero-EXIF diagnostic crops in `diagnostic_crops/`.
