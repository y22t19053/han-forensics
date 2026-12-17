# Project Breaking Ground (16D Cloud Wave-2): Blade 5 Luopan Precession Engine, Wellcome 26-Item Blind Five-Arts Slay & Berlin SBB 386-Manuscript Harvest

Author: Jason Yao (`@y22t19053`)
Date: 2026-12-17
Code License: `GNU AGPL-3.0-only` (`han_forensics/luopan_astronomy.py`, `patches/sbb_dms_resolver.py`)
Archival Data & Diagnostic Plates License: `CC BY-SA 4.0`

## 1. Executive Summary of Cloud Wave-2 Primary Breakthroughs

1. **Blade 5 (`han_forensics/luopan_astronomy.py`) — Zero-Free-Parameter 28-Lunar-Mansion Equatorial Precession & Luopan Classifier**:
   - Implements full 3D IAU 1976 Lieske equatorial precession from J2000.0 Hipparcos determinative stars (`距星`) across `-200..1950 CE`, proving the exact `1202 CE` right-ascension zero-crossing (`觜參赤經重合曆元`) between `λ Ori` (`觜`) and `δ Ori` (`參`), and automatically auditing museum geomantic compasses (`羅盤`) for `365.25`-du traditional vs. `360.0`-degree *Shixian* (`時憲`) closure and school lineage.
   - Visually transcribed all 28 carved outer-rim mansion widths of **Wellcome Museum No `A642257` (`L0045144`)**, resolving the narrow two-character stacked engravings `觜半` (`0.5` du), `鬼二` (`2.0` du), and `星六太` (`6.75` du) to close at **exact `365.250000` Chinese equatorial du (`三百六十五度四分度之一`, `0.00` L1 residual against the Huizhou *Sanhe-Cuiguan* canon)**, identifying an 18-ring **Huizhou Xiuning *Sanhe* + Lai Buyi *Cuiguan* Twenty-Four Celestial Stars Compass (`徽盤三合賴公催官二十四天星羅經`)**.

2. **Wellcome `Or Chinese, 96` (`cxjs77rs` / `L0020829`) — $180^\circ$-Inverted "Taoist Charm" Exposed as a Qing Tiandihui / Hongmen Cloth Initiation Diploma (*Yaoping* `洪門腰平布票`)**:
   - Catalogued blindly by Wellcome as `"Chinese cloth with illustrations and inscriptions. The cloth seems to be a charm as used in Taoist rituals; it appears to have some political connotations"` (`dates: []`), and scanned $180^\circ$ upside down along its primary reading axis.
   - Restoring orientation reveals the explicit self-title **`腰平詩`** (*Waist-Badge Poem*) above the central octagonal `洪 / 共同和合` seal, the cryptographic character-decomposition poem **`拆洪詩`** (`三條大路通長江，二十一年禾一字江，盤古初開分八卦，洪兒謹記便收藏`, decomposing `洪 = 氵 + 廿 + 一 + 八`), the **`紅花亭`** founder shrine (`陳近南、洪万昌 二位先生`), the explicit anti-Qing **`招軍牌`** (`揚中国，蕩天朝；千邦進貢，万国來朝；胡人占奪，此恨難消；招兵買馬，高搭花橋；復回故国，戰滅清朝`), the Five Lodges banners (`彪、壽、合、和、同`), and the Four Gatekeepers of Muyang City (`東門韓朋、西門韓福、南門鄭田、北門李昌國`).

3. **Wellcome Blind `WMS OR Chinese MS 103` (3-Work Join) & 21 Anonymous `"A man or deity"` Chinese Paintings Deciphered**:
   - Joined `qpv4v2pf` (`L0032631`, `雲南麗江等府… 夷人`), unlinked `tbcuuxh7` (`L0032632`, `雲南元江等府… 夷人`), and `qgttxcd2` (`L0032633`, `雲南廣南府… 倮喇`) as a single Qing hand-painted Yunnan ethnographic album (**《滇省夷人圖說》**), complementing Wave-1's Guizhou *Baimiao tu* (`Or Chinese MS 99`).
   - Deciphered all 20 anonymous `"A man or deity. Watercolour attributed to a Chinese painter."` album leaves (`V0018347`–`V0018366`) as two intact decads (**#31–#40** left-to-right & **#251–#260** right-to-left) of a Qing **Five Hundred Arhats (`五百羅漢圖冊`)** set, plus `V0018367` (`b14656589`) as **Bodhidharma Crossing the Yangtze on a Reed (`一葦渡江達摩祖師像`)**.

4. **Berlin Staatsbibliothek `Slg. Unschuld` Pre-1912 386-Manuscript Harvest, Anti-429 `/dms/` Harvester Patch & 3 Primary Five-Arts Discoveries**:
   - Harvested `386` digitized pre-1912 Public-Domain `Slg. Unschuld` manuscripts (`86` Five-Arts / Zhuyou / Pulse / Acu-Moxa highlights) via K10plus SRU (`opac-de-1`), and provided `patches/sbb_dms_resolver.py` routing multi-page image downloads through `content.staatsbibliothek-berlin.de/dms/PPN{ppn}/1200/0/{page:08d}.jpg` to bypass NGCS `429 Too Many Requests` and `15 MB` PNG truncation on 2026 digitizations.
   - **`Slg. Unschuld 8070` (`PPN3346230058`, 1858–1861《祝由科》, 238 talismans, p. 5)**: Uncovered the explicit algebraic construction rule of Ming-Qing *Zhuyou shisan ke* talismans: **「其訣：以尚字為將，食字為兵，各字為病，以一將一兵而驅一病也」** (`尚` = General, `食` = Soldier, `<variable character>` = Target Disease), alongside the Daoguang taboo spelling **`宋熙寕戊申年`** (`U+5BD5` avoiding `旻寧`, referencing the 1068 CE Yellow River 57-talisman stele origin account).
   - **`Slg. Unschuld 8911` (`PPN1950028615`, 2026 newly digitized Guangxu《圓光集要》, pp. 3 & 11)**: First full transcription of its palm/room scrying liturgy (`淨壇符/呪`, `攝光符/呪`, `手光太陽呪`) and 4-stage forensic thief-identification talisman sequence (`現像符` glossing esoteric thunder graphs `靐音普、靆音雲` -> `轉面符`「如光人不見面，化之則不背面」forcing a back-turned suspect in the vision to turn around -> `定魂符`「賊人魂定」-> `送神符`).
   - **`Slg. Unschuld 8239` (`PPN3346230473`, 鎮洞貞人《道法積中》, p. 1 & p. 3)**: Caught a Berlin OPAC dating erratum — catalogued as `1894`, whereas the brush cover colophon explicitly reads **`光緒癸巳年重陽佳節訂`** (`9th day of 9th lunar month, Guangxu 19 Guisi` = **`18 October 1893 CE`**) above the vermilion square seal **`鎮洞貞人`**, followed on p. 3 by paired sole-of-foot Yongquan protective talismans (`左脚心` / `右脚心`).
