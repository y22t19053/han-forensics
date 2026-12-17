# Project Breaking Ground (破土计划 · 16C): Four-Archive Pure-Manuscript Five-Arts (`山·医·命·相·卜`) Harvest, Diplomatic Transcriptions & Cross-Collection Collation

**Author:** Jason Yao (Independent Researcher, `@y22t19053`)  
**Date:** 2026-12-17  
**Engine License:** `GNU AGPL-3.0-only` (`fangji_harvester.py`, `test_fangji_harvester.py`)  
**Dataset & Edition License:** `CC BY-SA 4.0` (`multi_archive_pure_mss_targets_v2.tsv`, zero-EXIF diagnostic crops)

## 初衷与方法 · Why This Exists

海外图书馆数以万计的中文与东亚写本早已被扫成高清图像，却因编目盲区长期贴着“年代未详、未定名”的标签沉睡库房。本阶段在 `han-forensics v1.1.0` 一刀剥离惠康 83 条混乱记录中 85% 刻本/石印本/拓片的基础上，将纯手抄本筛查扩展至**伦敦惠康隐藏民间方技散叶（`Wellcome Collection`）× 柏林国家图书馆文树德民间秘抄专藏（`Staatsbibliothek zu Berlin, Slg. Unschuld`）× 牛津大学博德利图书馆（`Oxford Digital Bodleian MS.Chin.`）× 法国国家图书馆敦煌写卷（`Paris BnF Pelliot chinois`）**四大海外馆藏，自动剔除雕版/石印本、扶正倒置扫描（如 `Or (Chinese) 14` $180^\circ$ 翻转复原），并逐叶回到高清原图完成一手录文与跨馆互证。

Building on `han-forensics v1.1.0`, which separated 49 mislabelled printed editions and 2 stone rubbings from genuine manuscripts in Wellcome's undated corpus, this dossier expands automated print-exclusion, orientation restoration, and primary-scan diplomatic transcription across four international holdings: **London Wellcome Collection**, **Staatsbibliothek zu Berlin (`Sammlung Unschuld`, `Public Domain Mark 1.0`)**, **Oxford Digital Bodleian (`MS.Chin.`)**, and **Bibliothèque nationale de France (`Pelliot chinois`)**. Every transcription below is read directly from high-resolution IIIF scans; restricted-redistribution archives (`BnF Gallica`, `Oxford Bodleian`) are cited strictly via pure-text diplomatic editions and IIIF canvas pointers (`0` restricted raster redistribution).

## 1. London Wellcome Collection: Complete Decipherment of the Lost Codex Title *Twenty-Four Celestial-Physician Obstetrical Talismans* (`《產科天醫符二十四道》`, `L0039753–L0039760`) & Meridian/Moxibustion Leaves

### A. `酉 4/1123` (`Qiu 456`, `L0039753–L0039760`, 8 Yellow-Paper Leaves = Folios `十九` to `廿三v`)
Previously uncatalogued as unnamed single charms, visual collation of the upper-left foliation numerals (`十九`, `廿`, `廿一`, `廿二`, `廿三`) on `L0039753–L0039760` recovers a continuous 5-folio (`10`-side, `8` extant) section from a folk ritual-obstetrical manual titled on `L0039753` col. 1: **`產科天醫付［符］二十四道`** (*Twenty-Four Celestial-Physician Talismans for Obstetrics*). Throughout the set, the scribe systematically writes `付` for `符` and `医` for the verb `醫/治` ("to treat"), flanking continuous Tantric-Daoist cloud-seal (`雲篆`) talismans (devoid of the late-Ming/Qing printed *Zhuyou shisan ke* `三台 + 尚字頭` frame) with Sino-Sanskrit *Oṃ... hūṃ* (`唵……𤙖`) mantras:

1. **`L0039753` (Fol. `十九r`) — Section Opening & Prenatal/Postpartum General Talisman**:
   - **Diplomatic Transcription**: `產科天醫付［符］二十四道 ｜ 医［治］胎前產后付［符］ ｜ 右咒：唵茲細靈叱婆野𤙖 ｜ 左咒：唵啼娑明應光𤙖〔旁注：利〕 ｜ 右 ｜ 下方奉請：奉召產科天医［醫］速降臨`
   - **简体校录**：产科天医符二十四道。治胎前产后符。唵兹细灵叱婆野𤙖；唵啼娑明应光𤙖（利）。奉召产科天医速降临。
2. **`L0039754` (Fol. `廿r`) — Infertility, Abdominal Distension & Restless Pregnancy**:
   - **Diplomatic Transcription**: `医［治］久無子息腹中脹滿怀［懷］妊不安付［符］ ｜ 右咒：唵医［醫］速陀明痊急々［急］𤙖 ｜ 左咒：唵速卿光水塗尼理𤙖 ｜ 右`
3. **`L0039755` (Fol. `[廿v]`) — Acute Intrapartum Complications**:
   - **Diplomatic Transcription**: `医［治］產中稟惡候付［符］ ｜ 右咒：元明鈔降謹利般𤙖 ｜ 左咒：唵啼勅明飛茲利𤙖 ｜ 右`
4. **`L0039756` (Fol. `廿一r`) — Menstrual Irregularity & Gynecological Syndromes**:
   - **Diplomatic Transcription**: `医［治］月水不調諸異症付［符］ ｜ 右咒：唵針洗尼定光法𤙖 ｜ 左咒：唵提茲靈南恩帝𤙖 ｜ 右`
5. **`L0039757` (Fol. `[廿一v]`) — Acute Uterine Hemorrhage (`血崩`) with Hemostatic Decoction Vehicle (`符藥同服`)**:
   - **Diplomatic Transcription**: `医［治］血崩付［符］ ｜ 右咒：烏羅牟𢘆〔旁補：至〕應血𤙖 ｜ 左咒：中光盧靈南婆吒𤙖 ｜ 服法：右用荊芥湯、新綿灰同服`
   - **Clinical Materia Medica Discovery**: Rather than relying on empty talismanic ash alone, `L0039757` directs the patient to swallow the talisman with ***Schizonepeta* decoction (`荊芥湯`) and charred new silk/cotton ash (`新綿灰`)**—two classical astringent hemostatics prescribed for metrorrhagia in *Furen daquan liangfang* and *Bencao gangmu*.
6. **`L0039758` (Fol. `廿二r`) — Dysmenorrhea (`經候不調疼痛`) with Wine-Decocted *Angelica sinensis***:
   - **Diplomatic Transcription**: `医［治］經候不調疼痛付［符］ ｜ 右咒：茲部吒尼通化𤙖 ｜ 左咒：呼定真利定南𤙖 ｜ 服法：右用當歸煎酒調服`
   - **Clinical Discovery**: Uses warm wine-decocted *Danggui* (`當歸煎酒`), a blood-quickening emmenagogue and uterine analgesic, as the liquid vehicle.
7. **`L0039759` (Fol. `廿三r`) — Threatened Miscarriage (`胎動不安`) with Dilute Vinegar Vehicle**:
   - **Diplomatic Transcription**: `医［治］胎動不安付［符］ ｜ 右咒：噠婆帝南塗急𤙖 ｜ 左咒：都母吒婆利般𤙖 ｜ 服法：右用淡醋湯服`
8. **`L0039760` (Fol. `[廿三v]`) — Habitual Miscarriage / Unstable Gestation (`胎孕不牢`)**:
   - **Diplomatic Transcription**: `医［治］胎孕不牢付［符］ ｜ 右咒：尼那實都摩噠唎𤙖 ｜ 左咒：尊利般實婆那𤙖 ｜ 右`

### B. Extra-Meridian Moxibustion & *Najia* Mother-Child Supplementation (`L0037877`, `L0039519`, `L0020650`, `L0020840`)
- **`L0037877` (`寅 11/1898`, 《痞根穴》)**: Full reading correcting cursive `各` in verse line 2: `痞塊灸痞根穴。其穴在脊十三椎下，傍開三寸半。痞塊多在左則灸左，在右則灸右；如左右俱有，左右俱灸之。歌：十三椎下痞根穴，各開三寸零五分。二穴左右灸七壯，難消痞塊可除根。` Directly explains why local anterior rib needling (`放針不行`) failed in the Poyang Lake farmer's autograph case sheet `Or Chinese, 13` (`L0020813`).
- **`L0039519` (`Wang Shumin II 220`, 《己脾》)**: Handwritten *Tiangan Najia* (`天干納甲`) Spleen-Meridian diagram marking `陰陵泉`, `商丘瀉` (Metal/child sedation), `大都補` (Fire/mother tonification), `太白`, and `上隱白`, pairing with `f7u5hcak` (`L0001143`).
- **`Or (Chinese) 14` (`L0020650`, 180°-Inverted Scan Restored)**: Auto-uprighting $180^\circ$ recovers the self-titled preface `今藥之集，名曰《彙抄》` citing five Gong Tingxian treatises (`TPQ >= 1594`, *Lufu jinfang*), cross-verifying Berlin `Slg. Unschuld 8214` (`PPN1752081862`).
- **`Or Chinese, 66` (`L0020840`)**: Complete decipherment of 35 cursive apothecary ingredients across three late-Qing clinical prescriptions (`截瘧之劑` with `何首烏一錢為引`; `補氣之劑` using Shanxi `潞參` `TPQ >= 1757`; `肚疼之劑` embedding wind-herbs `防風一錢、薄荷七分` inside `附子、肉桂、公丁香` warming therapy).

## 2. Staatsbibliothek zu Berlin (`Sammlung Unschuld`): 1857 Wuzhou Siege Colophon & Compiler `張其翰 / 純埜子` Discovered on Anonymous Scroll `Slg. Unschuld 8255`

All **12** open IIIF multi-page pure folk manuscripts (`Public Domain Mark 1.0`, **`1,043` canvases** verified) pass `fangji_harvester.py` print-exclusion (`is_pure_manuscript = True`). Primary-scan reading of the two rare handcopied recipe scrolls (`8255`, `8261`) and bound folk recipe book `8538` yields major dating, attribution, and clinical discoveries:

### A. `Slg. Unschuld 8255` (`PPN3346230961`, `[醫方卷子之一]`, 6 Canvases) — Newly Dated (`TPQ >= 1857 CE`) & Attributed to `張其翰` (`純埜子`)
Catalogued in StaBiKat without author, date, or region, Canvases 2–4 preserve five folk formulas using Suzhou apothecary numerals (`又內托流氣飲` 21 herbs; `治走痢方` boiled eggs stir-fried in oil & braised in vinegar; `做韮菜花方` 7-day fermented chive-blossom condiment; `否［痞］氣方` with `伏龍肝為引`; `九龍壯筋丹`; `救荒千金麵方` 10-year shelf-life steamed honey-sesame-*Fuling* famine flour `以防兵燹之不虞`; and `改烟方` opium-cessation paste tapering `烟灰四兩、粟殼二兩` with `明黨、紋黨、洋參、玉竹`), culminating in a first-person historical eyewitness account of the **1857 (`咸豐丁巳`) 100-day Dacheng-Kingdom siege of Wuzhou, Guangxi**:

- **Verbatim Transcription (`Canvases 3–4`, `呂祖救飢符`)**:
  `呂祖救飢符：咸豐丁巳，廣西梧州被圍百餘日，余宗人振郎及廣州賈客七人同在城中，食盡，取草根、樹皮、粗紙、皮靴等物充饑，閱數日各物俱盡，枵腹待斃。有人教服此符，服至第二、三日，頭面手足浮腫漸消；第四日惟腰眼微脹；第五、六日則精神如舊，輕健異常，了無所苦。城陷逃出，奔走數十里，始出賊境，俱免于難。又有壯勇六百，因食此符，七日不食五谷，一月餘與賊打杖［仗］，屢次獲勝，歸為余述之……書符時盥手面東畫之，且誦咒曰：「符名辟谷，我名根，點墨成硃最好方。把清泉來寫就，廣傳濟眾救飢荒。」（朝吞此符三道 ／ 暮吞此符四道）……切不可過飽，若不依法服食，驟行食飯，則腸胃乾枯，必不能容，反致傷命，至嘱切嘱！張其翰識。……純埜子附識。`
- **Historical & Medical Significance**: Locks the scroll to **`TPQ >= 1857 CE`** (Lingnan / Guangxi–Guangdong network), recovers compiler **Zhang Qihan (`張其翰`)** and annotator **Chunyezi (`純埜子`)**, and preserves a physiologically astute refeeding-syndrome warning (`腸胃乾枯，必不能容，反致傷命` — instructing famine survivors to sip thin rice湯/congee for 4–5 days rather than eating solid rice abruptly!).

### B. `Slg. Unschuld 8261` (`PPN3346231089`, `[醫方卷子之七]`) & `Slg. Unschuld 8538` (`PPN3346231860`, 李殿元《中醫秘方》)
- **Trauma Styptic `鐵扇散` (`PPN3346231089`, Canvas 2)**: `真象皮四兩（生焙黃色研）、龍骨四兩、千年石灰四兩、枯白礬四兩、寸柏香四兩（即松香黑者方是）、松香四兩……遇刀石破傷，或食嗓割斷，或腹破腸出，用藥即敷傷口，以扇搧之，立時收口結疤；如處發腫，煎黃連水以翎毛蘸塗之即消` (explaining the name *Iron-Fan Powder*: vigorous fanning accelerates alum-colophony hemostatic crusting, paired with sterile feather-brushed *Coptis* wash), followed by `七釐散` (`麝香、梅花片、硃砂、紅花、乳香、沒藥、兒茶、血竭`) and `忍冬湯` (`金銀藤連枝帶葉五兩`).
- **High-Dose Surgical Carbuncle Decoction (`PPN3346231860`, Canvas 5)**: `金銀花四兩、當歸二兩、公英一兩、元參一兩，水五中碗，煎一至二付立消，切勿嫌分兩重` (a potent folk *蒲公英*-substituted variant of Chen Shiduo's *Simiao Yong'an Tang*, explicitly instructing practitioners not to shrink from the heavy 8-*liang* dosage).

## 3. Oxford Digital Bodleian (`MS.Chin.`): Six Newly Mined Five-Arts Manuscripts, `MS.Chin.d.27` Chronological Fix (`TPQ >= 1653`), and Full 9-Page Resolution of `MS.Chin.d.77`

Mining Bodleian's TEI repository (`bodleian/east-asian-mss`) alongside 3000px IIIF inspection establishes **7** pure handwritten holdings:

1. **`MS.Chin.c.24` (`50313e87-8752-4194-8deb-39636ddea40a`, 214 Canvases — Ming Jiajing Red-Ruled `《符籙秘訣》`)**:
   - Fol. `1a` (`Canvas 9`) preserves an imperial-grade *zhusilan* (`朱絲欄`) plague-demonology & *Jiao* ritual manual naming Marshals **Zhang Xun (`張巡`), Taibao Kang Ying (`太保康應`), Guan Yu (`關羽`), and Earth-Deity Wen Qiong (`地祇溫瓊`)** operating under an Eastern Peak Emperor (`東嶽大帝`) plague tribunal (`分司判局`), prescribing *San-Guan* & Dipper repentance rituals (`命道修醮誦經，禮謝三官星斗，改釋前過`).
2. **`MS.Chin.d.25` (`e2ad8545-c750-41dd-832c-bf1d79313ad3`, 20 Canvases — Illustrated *Daoyin* Manual `《調氣煉外丹圖說》`)**:
   - Authored by **Wuhuai Yiren (`無懷逸人`)** (`Canvas 3`), rejecting both tendon-straining force exercises (`拔力斷筋`) and sexual/mercurial heterodoxy (`採戰煉汞`) in favor of `服氣益神、習勞健飯`. Posture 1 (`第一套第一式`, illustrated) directs facing East and counting $7\times 7 = 49$ silent characters while mentally lifting the ten fingertips and pressing down both palms (`每數一字，十指尖想往上蹺，兩掌想往下按，須四十九蹺按也`).
3. **`MS.Chin.d.27` (`71eae677-11ce-44ce-81f5-afa32083aca4`, 30 Canvases — `《天文占》` Chronological Erratum: Not Ming, `TPQ >= 1653 CE` Qing)**:
   - Bodleian's 2024 TEI record dates `MS.Chin.d.27` to `"明代"` (Ming Dynasty, pre-1644) while noting that Chapter 1 (`《天象》`) derives from `《管窺輯要·卷之四·天占考》`. Because Huang Ding (`黃鼎`) completed and prefaced *Guankui jiyao* in **Shunzhi 10 (`順治十年癸巳 = 1653 CE`, Qing Dynasty)**, `MS.Chin.d.27` has a strict chronological lower bound **`TPQ >= 1653 CE` (Qing copy, not Ming)**.
4. **`MS.Chin.c.25` (`d547c5a0-f642-4dbe-92f4-6766edac9943`, `《司天考驗圖》`)**, **`MS.Chin.e.5` (`f3d6ed59-5d47-4ec8-8fa5-ddbb68d0fa97`, 1850 `道光參拾年庚戌` Shanghai Daoist Dipper-Ordination Certificate & Account Book for `信女王門汪氏法名真泰`)**, and **`Backhouse 578` (`f786131a-6334-4c0e-af69-ed507a90697a`, `《兵鈐》` Inner/Outer 16 *Juan* + Compass Treatise `《指南正法》`)**.
5. **`MS.Chin.d.77` (`878bf2d0-8e83-4a68-b4a1-16e59a98eb28`, All 9 Canvases Resolved at 3000px)**:
   - Uncatalogued in Digital Bodleian (and tentatively misglossed from low-res thumbnails as a generic wedding hemerology card), full 3000px reading proves `MS.Chin.d.77` is a **3-part April 1902 (`光緒二十八年三月`) Hubei Protestant missionary dossier** addressed to **"Elder Pastor Pan" (`潘大牧師 / 潘老牧師 / 潘師母 / 潘奶奶`, `大北街福音會堂`)**:
     - `MS.Chin.d.77/1–2` (`Canvases 1–6`): Two crimson accordion invitations from church member **Ye Rongshan (`教末葉榮善拜`)** inviting Pastor Pan's household to a Sunday 3 p.m. wedding banquet (`謹詹於禮拜日下午三点鐘喜酌恭候光臨`).
     - `MS.Chin.d.77/3` (`Canvases 7–9`, wrapped in black swastika-fret brocade labeled `稟`): A 22-column handwritten legal-ecclesiastical petition (`具稟`) by **Guo Shoutang (`郭壽堂`, age 28, Xionglinghe, North District, Mianyang Zhou `沔陽州`, Hubei)** reporting the murder of his elder brother **Guo Shoubai (`兄壽柏`)** by local gang leaders (`林望、林女娃、紅巾賊林咬臍、林三保、哈巴大王林芳嬋`) and appealing to Pastor Pan to discipline church member **Ouyang Baoshan (`歐陽寶善`)**, who took a 170-string bribe (`賄錢一百七十貫`) while impersonating pastoral authority (`冒牧教師之言`) to obstruct the Mianyang magistrate's murder inquest.

## 4. Bibliothèque nationale de France (`BnF`, Paris): Pure Handwritten Dunhuang Five-Arts Scrolls (`Gate-A` IIIF Pointers)

Completing the four-archive `山·醫·命·相·卜` pentagon without redistributing restricted BnF Gallica rasters:
- **`Pelliot chinois 3803` (`ark:/12148/btv1b83026290`, `卜×命`)**: Reclassified from 3-tier 125-*gua* *Lingqi jing* to a 2-register `(verticals, horizontals)` vernacular rod/coin cleromancy manual (`祥雲之卦`, `鵬之卦`, `老君之卦`, `飛鴻之卦`, cols. 1–28) + 4 *Liuren* Yellow/Black-Path hemerological formulas (`詠黃道決`, `詠黃道決歌`, `推六合法`, `龍母決`, cols. 28–56).
- **`Pelliot chinois 2675` (`ark:/12148/btv1b8302137w`, `醫`)**: Tang Xiantong 2 (`861 CE`) handwritten moxibustion & emergency formula scroll (`《新集備急灸經》` copied from the Chang'an East Market Li-family exemplar + `《神靈藥方》`).
- **`Pelliot chinois 2558` (`ark:/12148/btv1b8302032b`, `山×卜`)**: Pure handwritten Buddho-Daoist talismanic longevity scroll (`《佛說七千佛神符益算經》`), providing the medieval Dunhuang precursor to Wellcome `L0039753–L0039760` cloud-seal *zhuyou* talismans.
- **`Pelliot chinois 3390` (`ark:/12148/btv1b8300083x`, `相`)**: Five Dynasties (c. 950 CE) polychrome illustrated facial-physiognomy scroll (`《相書》`), cross-verifying British Library `Or.8210/S.9987B` Verso.
