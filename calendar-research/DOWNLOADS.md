# מה שאינו ב-git: מקורות גולמיים וסביבת Python

כל מה שהמחקר בנה כבר נמצא ב-git: הטקסט של כל שלב, טבלאות האסטרונומיה, תוצרי הסוכנים והלוחות. הקבצים כאן נדרשים רק כדי **לבנות הכול מחדש מאפס**, או כדי לבנות שלבים חדשים.

אין צורך בחשבון, במפתח או באישור רישיון. כל המקורות ציבוריים ב-GitHub, וחבילות Python מגיעות מ-PyPI.

## 1. מקורות גולמיים (`calendar-research/_downloads/`, כ-3.2GB)

כל מאגר משוכפל לתיקייה משלו בתוך `_downloads/`. הסקריפטים ב-`tools/build/` מחפשים אותם בדיוק בנתיבים האלה.

| # | מה זה | מי משתמש בו | מקור | גרסה (commit) בדיוק | גודל | רישיון |
|---|---|---|---|---|---|---|
| 1 | נוסח המסורה: Westminster Leningrad Codex בקובצי OSIS XML, ספר לכל קובץ, דרך Open Scriptures Hebrew Bible | `build_stage.py` (כל ספרי התנ"ך בכל השלבים). נקרא רק `wlc/*.xml` | https://github.com/openscriptures/morphhb | `db6c5c9b46b8f39346f10915ddb1a70dcd429901` (2026-11-14) | 113MB (מתוכם `wlc/` ‏28MB) | WLC: נחלת הכלל; תוספות OSHB: CC BY 4.0 |
| 2 | מגילות ים המלח: תעתיקי Martin Abegg בפורמט Text-Fabric (ETCBC/CACCHT) | `export_dss.py`, שמייצא ל-`_work/dss_txt/`, ומשם `build_stage.py` בשלבים 6-8. נקרא רק `tf/2.0.5/` (‏213MB) ו-`docs/` | https://github.com/ETCBC/dss | `0b7774a72b6d0e91712aa2156d2a1d354f1f5e6d` (2026-11-10), נתונים בגרסה 2.0.5 | 2.6GB (מלא) | CC BY-NC 4.0 (שימוש לא מסחרי) |
| 3 | ספר חנוך א וספר היובלים, תרגום R.H. Charles (1917), JSON | `build_stage.py` (שלבים 6-8). נקראים רק `sources/en/1-enoch/1-enoch.json` ו-`sources/en/book-of-jubilees/book-of-jubilees.json` | https://github.com/scrollmapper/bible_databases_deuterocanonical | `271173ef8be658239edcb4fc753cd39d2b2731d3` (2026-07-10) | 533MB (מלא); שני הקבצים יחד כ-1.5MB | אין קובץ רישיון במאגר; תרגומי Charles מ-1917 הם נחלת הכלל |

### הפקודות שהרצתי בפועל
```
cd calendar-research
mkdir -p _downloads && cd _downloads
git clone --depth 1 https://github.com/openscriptures/morphhb.git
git clone --depth 1 https://github.com/ETCBC/dss.git
git clone --depth 1 https://github.com/scrollmapper/bible_databases_deuterocanonical.git
```
בלי sparse checkout, בלי LFS ובלי הורדות נוספות של Text-Fabric.

### לשחזור מדויק של אותן גרסאות (מומלץ)
`--depth 1` מוריד את הגרסה העדכנית ביותר באותו רגע. כדי לקבל בדיוק את הגרסאות שלי:
```
cd calendar-research/_downloads
for spec in "morphhb https://github.com/openscriptures/morphhb.git db6c5c9b46b8f39346f10915ddb1a70dcd429901" \
            "dss https://github.com/ETCBC/dss.git 0b7774a72b6d0e91712aa2156d2a1d354f1f5e6d" \
            "bible_databases_deuterocanonical https://github.com/scrollmapper/bible_databases_deuterocanonical.git 271173ef8be658239edcb4fc753cd39d2b2731d3"; do
  set -- $spec
  git init -q "$1" && git -C "$1" remote add origin "$2"
  git -C "$1" fetch -q --depth 1 origin "$3" && git -C "$1" checkout -q FETCH_HEAD
done
```

### אפשרות חסכונית: רק הקבצים שבשימוש (כ-250MB במקום 3.2GB)
```
cd calendar-research/_downloads
git clone --depth 1 --filter=blob:none --sparse https://github.com/ETCBC/dss.git
git -C dss sparse-checkout set tf/2.0.5 docs
git clone --depth 1 --filter=blob:none --sparse https://github.com/scrollmapper/bible_databases_deuterocanonical.git
git -C bible_databases_deuterocanonical sparse-checkout set sources/en/1-enoch sources/en/book-of-jubilees
git clone --depth 1 https://github.com/openscriptures/morphhb.git
```
(אפשר לשלב עם ה-`fetch` של ה-commit המדויק שלמעלה.)

### המבנה הנדרש
```
calendar-research/
  _downloads/
    morphhb/wlc/Gen.xml ... (39 ספרים)
    dss/tf/2.0.5/*.tf
    bible_databases_deuterocanonical/sources/en/1-enoch/1-enoch.json
    bible_databases_deuterocanonical/sources/en/book-of-jubilees/book-of-jubilees.json
```

## 2. Python
- **Python 3.13.18** (כל גרסה מ-3.10 ומעלה אמורה לעבוד).
- חבילות: `requirements.txt` בתיקייה הזו:
  ```
  pip install -r calendar-research/requirements.txt
  ```

| חבילה | גרסה | למה | רישיון |
|---|---|---|---|
| ephem (PyEphem) | 4.2.1 | כל החישובים האסטרונומיים (`astro_tables.py`, `eclipses.py`). כולל בתוכו את מודלי השמש והירח (VSOP87/ELP) ואת ΔT | MIT |
| text-fabric | 13.1.2 | רק `export_dss.py`, לקריאת נתוני קומראן | MIT |

**מה לא צריך:**
- **קובצי ephemeris** (de421.bsp / skyfield): לא בשימוש, כי PyEphem מחשב בעצמו.
- **מטמון Text-Fabric** (`~/text-fabric-data`): לא נוצר, כי הנתונים נטענים ישירות מ-`_downloads/dss/tf/2.0.5` בלי הורדה מהרשת.
- **גופנים**: לא בשימוש.

## 3. בנייה מחדש (מתוך `calendar-research/`)
```
python -I tools/build/export_dss.py _downloads/dss/tf/2.0.5 _work/dss_txt
python -I tools/build/astro_tables.py _work/astronomy
python -I tools/build/eclipses.py _work/astronomy
python -I tools/build/build_stage.py "$PWD" 1      # וכך לכל שלב 1..8
```
בשתי הפקודות האסטרונומיות, הקובץ `_work/astronomy/README.md` נכתב ידנית. עותק שלו נמצא ב-`methodology/astronomy_README.md`, וצריך להעתיק אותו לשם אחרי החישוב.

**הערות:**
- בענן הרצתי את החישובים האסטרונומיים עם `unshare -n` (בידוד מהרשת, בלינוקס בלבד). אין לזה השפעה על התוצאה, וב-Windows פשוט מריצים בלי זה.
- `build_stage.py` מוחק ובונה מחדש רק את `sandbox/stage-NN/corpus/` ו-`astronomy/`. התיקייה `output/` נשמרת.

## 4. אפליקציית כוונה (שורש המאגר, מחוץ ל-calendar-research)
סשן המחקר הזה לא שינה שום קוד של האפליקציה. הענף `main` המקומי זהה ל-`origin/main` (`1f7ffeb`), ולכן כל קוד האפליקציה כבר נמצא ב-git.

**מה צריך כדי להריץ:**
- **Node.js:** בסביבת הענן מותקן v22.23.5. אין במאגר `.nvmrc` ואין שדה `engines`. Next.js 16 דורש Node 20.9 ומעלה, ו-22 LTS מומלץ.
- **התקנה והרצה** (בשורש המאגר):
  ```
  npm ci                        # לפי package-lock.json
  cp .env.example .env.local    # ולמלא ערכים (לא ב-git)
  npm run dev                   # http://localhost:3000
  ```
- **משתני סביבה** שהקוד קורא (שמות בלבד). הערכים לא נמצאים ב-git ואסור להכניס אותם:

| משתנה | חובה? | מאיפה לוקחים את הערך |
|---|---|---|
| `NEXT_PUBLIC_SUPABASE_URL` | כן | Supabase ← Project Settings ← API (Project URL) |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | כן | Supabase ← Project Settings ← API (anon / publishable key) |
| `NEXT_PUBLIC_SUPABASE_SCHEMA` | לא (ברירת מחדל `kavana`) | שם הסכמה ב-Postgres |
| `SUPABASE_SERVICE_ROLE_KEY` | לא | Supabase ← Project Settings ← API (service_role). בשרת בלבד, רק למסך האדמין. `docs/HANDOFF.md` ממליץ לא להגדיר אותו בפרויקט המשותף |
| `ANTHROPIC_API_KEY` | כן | Claude Console ← Settings ← API Keys |
| `ANTHROPIC_MODEL` | לא | שם מודל (ברירת מחדל בקוד) |
| `GEMINI_API_KEY` | לא | Google AI Studio ← API key. רק אם `GEMINI_FALLBACK=true` |
| `GEMINI_FALLBACK` | לא | `true` כדי להפעיל גיבוי Gemini |
| `GEMINI_MODEL` | לא | שם מודל Gemini |
| `ADMIN_EMAILS` | לא | רשימת אימיילים מופרדת בפסיקים, למי מותר להיכנס ל-`/admin` |

- **Supabase:** אין צורך ב-Supabase CLI ואין מסד נתונים מקומי. האפליקציה פונה לפרויקט מתארח ב-supabase.co. לפי `docs/HANDOFF.md` זה הפרויקט `knnsdwvusbnidloyvugb`, שמשותף עם אפליקציה אחרת. `supabase/schema.sql` מורץ ידנית ב-SQL Editor של Supabase, ולפי HANDOFF הוא כבר הורץ. צריך גם להוסיף את `kavana` ל-Exposed schemas, ולכניסה מקומית להוסיף את `http://localhost:3000/auth/callback` ל-Redirect URLs.
- **פריסה:** לפי `docs/HANDOFF.md` האפליקציה מוגשת ב-Vercel (`prayer-app-sand.vercel.app`), ושם מוגדרים משתני הסביבה לייצור.

## 5. דברים נוספים מחוץ ל-git
- `.claude/settings.local.json`: הגדרות של הסשן בענן שחוסמות גישה לרשת לסוכני המחקר. מקומי בלבד, ולא נדרש לשחזור.

## תוספת לשלב 9: נוסח השומרונים ותרגום השבעים

| # | מה זה | מי משתמש בו | מקור | גרסה (commit) בדיוק | גודל | רישיון |
|---|---|---|---|---|---|---|
| 4 | נוסח השומרונים לתורה, Text-Fabric (CACCHT; כתבי היד Chester Beatty 751 ו-Garizim 1, מהדורת Schorch; כולל קריאות מהדורת טל-פלורנטין) | `export_lxx_sp.py` ← `_work/sp/` ← `build_stage.py` (שלב 9). נקרא רק `tf/7.5.1/` | https://github.com/DT-UCPH/sp | `eec6ab2249bea5a7e96a2e51c42de64fd0579f2a` | 1009MB (מלא) | CC BY-NC 4.0 |
| 5 | תרגום השבעים, מהדורת Rahlfs (1935), עם תגי דקדוק | `export_lxx_sp.py` ← `_work/lxx/` ← `build_stage.py` (שלב 9). נקרא רק `11_end-users_files/MyBible/Bibles/` | https://github.com/eliranwong/LXX-Rahlfs-1935 | `21f5a75ca4369dc88f355f07716db901c05755f4` | 825MB (מלא) | CC BY-NC-SA 4.0 |
| 6 | תרגום השבעים, מהדורת Swete (חלקי, 18 ספרים) | לא בשימוש כרגע (הורד לבדיקה) | https://github.com/sleeptillseven/LXX-Swete | `b54817435e4de153d045fd418385843b1bc716fa` | 30MB | CC BY-NC-SA 4.0 |

הורדה (אותה שיטה כמו "שחזור מדויק" למעלה):
```
cd calendar-research/_downloads
for spec in "LXX-Rahlfs-1935 https://github.com/eliranwong/LXX-Rahlfs-1935.git 21f5a75ca4369dc88f355f07716db901c05755f4" \
            "LXX-Swete https://github.com/sleeptillseven/LXX-Swete.git b54817435e4de153d045fd418385843b1bc716fa" \
            "sp https://github.com/DT-UCPH/sp.git eec6ab2249bea5a7e96a2e51c42de64fd0579f2a"; do
  set -- $spec
  git init -q "$1" && git -C "$1" remote add origin "$2"
  git -C "$1" fetch -q --depth 1 origin "$3" && git -C "$1" checkout -q FETCH_HEAD
done
cd .. && python3 -I tools/build/export_lxx_sp.py "$PWD" && python3 tools/build/build_stage.py "$PWD" 9
```
המגילות המקראיות של שלב 9 באות מאותו מאגר ETCBC/dss (מקור 2), דרך `_work/dss_txt/biblical/`.

## תוספת לשלב 11: תרגומים ארמיים, פשיטתא, בן סירא העברי

| # | מה זה | מי משתמש בו | מקור | גרסה (commit) בדיוק | גודל | רישיון |
|---|---|---|---|---|---|---|
| 7 | פשיטתא (סורית): מהדורת ליידן, ובשאר הספרים קודקס אמברוזיאנוס; כולל ספרים חיצוניים | `export_stage11.py` ← `_work/peshitta/`. נקרא רק `plain/0.2/` | https://github.com/ETCBC/peshitta | `9850f5addade26f681334aa475570bef9b0b440a` | 46MB | CC BY-NC 4.0 |
| 8 | התרגומים הארמיים לתורה: אונקלוס, נאופיטי, "יונתן" לתורה, תרגומי הקטעים, קטעי הגניזה (על בסיס CAL) | `export_stage11.py` ← `_work/targum/`. נקרא רק `tf/0.1/` | https://github.com/ETCBC/targum | `b57577486b80c438a898ee8a3597c7708d761d7b` | 746MB | CC BY-NC 4.0 |
| 9 | בן סירא העברי: טבלאות השוואה מילה-מילה בין כתבי היד (מצדה, גניזה A-F, 11QPsa) | `export_stage11.py` ← `_work/bensira_heb/` (הרכבה מחדש לפי כתב יד ופסוק) | https://github.com/metz-theolab/Variant_Analysis_of_Ben_Sira_Hebrew_Manuscripts | `a46e0ea84ca18ccfff2334fb1475785bddfa2a99` | 68MB | אין קובץ רישיון במאגר |

הערות: Sefaria-Export (`b271cadec2cb978599a7742a7626eefc37a41cfa`) נבדק ואינו מכיל עוד טקסטים בגיט, ולכן לא שימש (הורד רק עץ הקבצים, בלי תוכן).
בטבלאות בן סירא חסרים לעתים סימוני פרק; הסקריפט מסיק מעבר פרק כשמספר הפסוק יורד, ומדפיס את המקומות.
```
cd calendar-research/_downloads
for spec in "peshitta https://github.com/ETCBC/peshitta.git 9850f5addade26f681334aa475570bef9b0b440a" \
            "targum https://github.com/ETCBC/targum.git b57577486b80c438a898ee8a3597c7708d761d7b" \
            "bensira-metz https://github.com/metz-theolab/Variant_Analysis_of_Ben_Sira_Hebrew_Manuscripts.git a46e0ea84ca18ccfff2334fb1475785bddfa2a99"; do
  set -- $spec
  git init -q "$1" && git -C "$1" remote add origin "$2"
  git -C "$1" fetch -q --depth 1 origin "$3" && git -C "$1" checkout -q FETCH_HEAD
done
cd .. && python3 -I tools/build/export_stage11.py "$PWD" && python3 tools/build/build_stage.py "$PWD" 11
```

## תוספת לשלב 12: בן סירא במהדורה ביקורתית, תרגומים לנביאים ולכתובים

| # | מה זה | מי משתמש בו | מקור | גרסה | גודל | רישיון |
|---|---|---|---|---|---|---|
| 10 | בן סירא העברי, תעתיק TEI של כל כתבי היד (Rey ו-Reymond, Brill 2024) | `export_stage12.py` ← `_work/bensira_tei/`. נקרא רק `tei_files/` | https://github.com/metz-theolab/bensira-xml | commit `ea95ad1fcb49c5561254a79ca0420292489eb4aa` | כ-1MB | CC BY-SA 4.0 |
| 11 | תרגום יונתן לנביאים, תרגומים לכתובים, תרגום שני לאסתר | `fetch_stage12.py`, `export_stage12.py` ← `_work/targum_np/` | הדלי הציבורי של Sefaria (`storage.googleapis.com/sefaria-export`), לפי `books.json` שב-https://github.com/Sefaria/Sefaria-Export | הורד 2026-12-22; טביעות אצבע (sha256) נכתבות ל-`_downloads/sefaria/targum/INDEX.tsv` | כ-5MB | Public Domain לפי הקבצים; תרגום שני לאסתר: "unknown" |

התוצרים המעובדים (`_work/`) נמצאים ב-git, כך שאין צורך להוריד כדי לקרוא או לבנות את ארגז החול.
```
cd calendar-research && mkdir -p _downloads/sefaria
git clone --depth 1 https://github.com/metz-theolab/bensira-xml.git _downloads/bensira-xml
curl -o _downloads/sefaria/books.json https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json
python3 -I tools/build/fetch_stage12.py "$PWD/_downloads"
python3 -I tools/build/export_stage12.py "$PWD"
python3 -I tools/build/fullmoon_day.py _work/astronomy
python3 tools/build/build_stage.py "$PWD" 12
```
