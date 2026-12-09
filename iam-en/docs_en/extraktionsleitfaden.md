# Extraction Guide (Can-Do / Raw Data)

Which SAP tables, which **columns**, and in what format are extracted. Guiding principle: **data
minimization** — only what the analysis needs. In particular, **no password hashes** and no
plain-text personal data that is not needed for the can-do analysis are extracted.

:::{admonition} Please verify against your own system
:class: warning
Some column/semantics details are release- and system-dependent. Verify points marked with ⚠️
once against the specific SAP system (SE11/SE16) before a production run.
:::

## Format Conventions

- **Delimiter: tab** (`\t`), UTF-8, with a header row. The converter generates this automatically
  from the SE16 "unconverted" export; for a direct CSV export, choose tab as the delimiter (the
  load scripts read `FIELDTERMINATOR '\t'`).
- **Column headers = SAP field names** (e.g., `BNAME`, `AGR_NAME`). This way the load scripts are
  independent of the extraction method (SE16 export, table download, report).
- **Further input formats (detected automatically):**
  - **Display names instead of field names in the header** (e.g. "Dynamic list output" with `Rolle | SP | Profil | Text`;
    currently the German column labels are recognised): for `AGR_PROF` and `AGR_1251` the converter maps them to the
    SAP field names (`AGR_NAME`, `LANGU`, `PROFILE`, `PTEXT` and `AGR_NAME`, `OBJECT`, `AUTH`, `FIELD`, `LOW`, `HIGH` …).
    The `MANDT` column may be missing.
  - **Excel (`.xlsx`)**: one file per table, table name in the file name (e.g. `AGR_1251 1.XLSX` is recognised as
    `AGR_1251`), first row = header, first worksheet. If a `.txt` of the same name is present as well, the `.txt` wins.
- Files live locally under `data/import/` and are referenced in Cypher as `file:///<name>.csv` —
  **no** Windows absolute paths (Linux container, AE-15).
- **`dataset`**: not a CSV field, but a **Cypher parameter** per run (e.g., `acme-2026-12-31`).
  The runner sets it; all nodes/edges receive it (the version dimension).
- **Date fields** (SAP `YYYYMMDD`): converted to Neo4j `date` on import (AE-07).
  `TO_DAT = '99991231'` (unbounded) → `9999-12-31`; empty/`00000000` → `1900-01-01`.
- **Date format of the extract.** SAP writes dates in the format of the extracting person's user master
  (`DD.MM.YYYY`, `MM/DD/YYYY`, `MM-DD-YYYY`, `YYYY.MM.DD`, `YYYY/MM/DD`, `YYYY-MM-DD`). The converter rewrites all
  formats to `DD.MM.YYYY` during import; the message "Date format … detected" appears after the import. Without
  this conversion, rows with day > 12 would not be loaded and all others would have day and month swapped.
  Folders imported earlier are converted once more on the next import.
- **`*`/unrestricted**: stored "as delivered" (no upfront mapping); normalization only happens in
  the query logic (AE-06).

## Alternative Delivery: KAAP extractor package

Instead of an SE16 list export, a SAP extractor can deliver the tables as a **package**. The import detects this
automatically (or via the "Source format" option, see the [manual](handbuch/funktionen.md)):

- **Container:** outer ZIP → one folder per extraction run → one ZIP per table `<prefix>_<TABLE>_<NNNN>.ZIP` with a
  `.TXT` of the same name (parts `_0001`, `_0002`, … for large tables). Newer versions also store the parts as several
  `.TXT` **inside one** table ZIP (`…_0001_001.TXT`, `…_002.TXT`); every part carries the header line, and the parts are
  assembled into one table. The prefix may contain underscores (`XY_26_<TABLE>_0001.ZIP`); the table name is resolved
  against the tables the import knows. Log files (`…_<date>_<time>.TXT`), images and XML descriptions are ignored.
- **Content:** UTF-8 (usually with BOM), LF line endings, delimiter **`#|#`**, first line = SAP field names (as in the
  SE16 export), dates `YYYYMMDD` (`00000000` = empty, `99991231` = unlimited) — the converter rewrites them to
  `DD.MM.YYYY`.
- **Several runs in one package:** per table the run with the most columns wins; tables the import does not know are
  not unpacked.
- **User master:** if `USR02` is missing (e.g. because the user group did not run in the extractor), the import still
  runs, with a clear warning (user type/lock/validity/last logon unknown). For complete results, deliver `USR02` —
  if needed together with `V_USERNAME`, `USREFUS` and `USR06`.
- The extractor logs the **source row count** per table (`…_RECORDCOUNT_…`); it can be held against the import log.

## Excel extractor (`CSI_Tabellen.xlsm`)

An **Excel extractor** for the SAP download is included: `data/extractors/CSI_Tabellen.xlsm` (sheet "Extractor" with a VBA
macro, sheet "Stammdaten" with the table and field list). It arrives with the installation or the daily update; the macros
have to be enabled once in Excel. The list in the "Stammdaten" sheet is generated from `config/required_tables.json`
(`python data/extractors/generate_csi_stammdaten.py`) and states per table whether it is required or optional —
**regenerate it after every change to the table list** so that the extractor does not deviate from the app's check. The file
deliberately contains no connection data (system name, credentials) — before checking in a changed version, verify that none
were added when saving.

![Extractor sheet with mode selection](_static/extraktoren/excel-01-extractor-modus.png)
![Mode dropdown: Schnell, Ausfuehrlich, S4](_static/extraktoren/excel-02-modus-dropdown.png)
![Start the macro and output folder](_static/extraktoren/excel-03-makro-start.png)
![Stammdaten sheet with the table list](_static/extraktoren/excel-04-stammdaten.png)

**Mode** (sheet "Extractor", cell "Modus"): the choice controls which tables the list contains.

| Mode | Tables |
| --- | --- |
| **Schnell** (quick) | required tables plus the **recommended** ones (see below) — the import then runs without a warning |
| **Ausfuehrlich** (detailed) | all can-do tables (required, recommended and optional) |
| **S4** | as detailed, plus the **S/4HANA additional tables** (see section "S/4HANA Extension") — for datasets from an S/4 system |

The Excel extractor downloads **all columns** of each table via SE16; the field lists only apply to the KAAP definitions. This matters
mainly for `BUT000` (contains name fields).

Everything under `data/extractors/` is distributed as well, including the extraction definitions `NEO-CSI.xml` (generated from
`config/required_tables.json` with `python data/extractors/generate_extraction_xml.py standalone`; it contains only table and field
lists) and `NEO_S4_CSI.xml` (only the S/4 additional tables, `python data/extractors/generate_extraction_xml.py s4`).

**Maintenance:** `python data/extractors/generate_csi_stammdaten.py` rewrites "Stammdaten", the mode selection and the mode filter in
the macro. The script drives Excel through automation (Excel must be installed); for the macro part, "Trust access to the VBA project
object model" must be enabled in Excel, otherwise the macro stays unchanged.

## Which Tables to Download?

The SE16 exports (one `.txt`/`.csv` per table, file name = table name) belong in the dataset
folder. The converter checks the **minimal set before import** (source:
`config/required_tables.json`) — **if a required table is missing, it aborts.** Only tables without which the
evaluation itself is impossible are required. Optional tables enrich the data: if they are missing, the import still runs;
for the **recommended** ones (`AGR_DEFINE`, `TSTCT`, `USOBT_C`, `T000`) the pre-check shows a warning with the consequences,
for the others the absence only appears in the import log.

### Required (Minimal Set)

| Table | Purpose |
| --- | --- |
| **USR02** | user master record (type, lock, last logon, validity) |
| **AGR_AGRS** | collective role → single roles |
| **AGR_USERS** | user ↔ role (with validity) |
| **AGR_PROF** | role → generated profile |
| **UST04** | user → directly assigned profile (e.g., `SAP_ALL`) |
| **AGR_1251** | role authorization data (object/field/values per role) |
| **UST10S** | profile authorizations (profile contents) |
| **UST12** | authorization field values for the profile authorizations |

### Recommended (optional, warning if missing)

The import runs without these tables; the **evaluation** (single filters, SoD) is not affected. The pre-check warns with the consequences.

| Table | Purpose — and what is missing without it |
| --- | --- |
| **AGR_DEFINE** | role definition (role text, creator/changer, collective/derived role via `PARENT_AGR`). Without it the roles are still created from the assignment and authorization tables; the role detail page and role rankings are limited |
| **TSTCT** | transaction texts. Without it TCodes have no plain text (display, role menu, reports) |
| **USOBT_C** | SU24 suggested values (transaction code → object/field; source for `CHECKS`/`PROPOSES`). Without it the PFCG proposal ("Derive from TCode", assistant in the structure tab) and the consistency check on SU24 checks return nothing |
| **T000** | client master data (company/client/location/currency). Without it the grouping by company/client on the start page and the header of the reports stay empty |
| **USORG** | registry of org-relevant authorization fields, (loader `23`). Without it, KARMA uses the standard list of SAP org fields (`config/org_fields_default.json`); the evaluation stays complete, only customer-specific org fields are not detected |

### Optional (Enrichment)

| Table | Adds |
| --- | --- |
| **USOBT** | SU24 suggested values, SAP standard (counterpart to `USOBT_C`) — the *effective* check indicator for a (transaction code, object) pair needs both layers, since the customer table can override standard values |
| **USOBX** | SU24 check indicator (active/suppressed), SAP standard — basis for a future check-indicator verification on authorization objects; ⚠️ column `OKFLAG` not yet verified |
| **USR11** | profile texts |
| **USR13** | authorization texts |
| **TOBJT** | authorization object texts |
| **AGR_TEXTS** | role texts (language-dependent, `$lang` switch) |
| **V_USERNAME** | user names (first/last name) |
| **USREFUS** | reference users |
| **UST10C** | collective profiles (profile → contained profiles) |
| **AGR_1252** | org levels of derived roles |
| **AGR_TCODES** | role menu (transaction codes of the role) |
| **AGR_1016** | profile generation status of roles (`GENERATED`/`PSTATE`, see section 22 below — **not** `AGR_1016B`) |
| **AGR_1016B** | profile assignment per role (`AGR_NAME`/`PROFILE`) — content-wise redundant with `AGR_PROF`, currently without its own loader |
| **AGR_FLAGS** | role flags/switches — usefulness for can-do still to be clarified, currently without a loader |
| **AGR_1250** | manually maintained (not via SU24 suggestion) authorizations per role — a potential deviation/risk indicator, currently without a loader |
| **USR06** | license type per user (`User.licenseType`, loader `31`) — basis of consistency checks **B8** (active dialog users without license type) and **B9** (license type overview). Validity fields (`VONDAT`/`BISDAT`) are often `00.00.0000` in exports and are not loaded |
| **T001**, **T001W**, **T014**, **T024E**, **TVKO** | org master data (company codes, plants, credit control areas, purchasing/sales organizations) — provide the **plain-text name** of org values (`:OrgValue`, loaders `26`–`30`); display enrichment only, e.g. "0001 – Plant North" in the value picker of the org variants. Key and name are enough per table (`BUKRS`/`BUTXT`, `WERKS`/`NAME1`, `KKBER`/`KKBTX`, `EKORG`/`EKOTX`, `VKORG`/`VTEXT`) |

> `ADRP` (first name in addition to `V_USERNAME`) is likewise listed as optional, but contains
> personally identifiable plain-text data (PII) — clarify the purpose of use before extraction;
> therefore deliberately not listed in the table above.

The exact load order follows from the file names under `load/` (`00…99`); the required **columns
per table** are listed below.

## Security Extension: RFC Trust Relationships (optional, no loader yet)

Deliberately **not** part of required/optional above, since unverified and without a load script
yet — data basis for the planned security attack-path view
(`backend/security.py`, [ROADMAP-V2.md, section "Security view — attack paths"](https://github.com/neoprehn/iam/blob/main/ROADMAP-V2.md#security-sicht--angriffspfade-folgeschritte)):
the goal is an edge "User X can switch to system Y via an RFC destination without logging in
again" — the already-loaded `S_RFC` only covers *whether* a user may execute RFC function
modules, not *where* a destination with stored credentials leads.

:::{admonition} Unverified — check against a real system before use
:class: warning
Field names come from documentation memory, not a verified extract (as of 2026-10-10, see
`config/required_tables.json` → `rfcTrust`). Verify against SE11/a real system before building a
loader — especially the encoding of `RFCOPTIONS`.
:::

| Table | Purpose | SAP source |
| --- | --- | --- |
| **RFCDES** | RFC destination definitions — connection type, logon method (stored user vs. current user vs. trusted system), encoded in `RFCOPTIONS` | SM59 |
| **RFCSYSACL** | Trusted-system trust relationships — which source system/client may log on via trusted RFC without a new login | SMT1/SMT2 |

Fields per table (identical to `config/required_tables.json` → `rfcTrust.fields`):

| Table | Fields |
| --- | --- |
| `RFCDES` | `MANDT`, `RFCDEST`, `RFCTYPE`, `RFCOPTIONS` |
| `RFCSYSACL` | `MANDT`, `RFCSYSID`, `RFCCLIENT` |

**Blocker:** there is currently no test system/dataset to verify this extension against real data
and build a loader — prepared purely as documentation until a suitable system becomes available.

## S/4HANA Extension (planned, no loader yet)

Datasets from an **S/4HANA system** (ruleset `sap_s4`) need additional tables to check sham controls, the release
and business-partner master data. The extension is planned in
[ROADMAP-V2.md, Phase 5](https://github.com/neoprehn/iam/blob/main/ROADMAP-V2.md) (steps S4-3 and S4-3b); the
functional derivation is in `SAP_S4_Vorüberlegungen.md` (German).

:::{admonition} As of 2026-11-13
:class: note
The **extractors** already deliver the S/4 tables (`NEO_S4_CSI.xml`, Excel mode "S4"). **Not implemented yet:** the import dialog,
the converter check and the loaders do not know the tables. The field lists (`config/required_tables.json`, group `s4`) are **not**
verified against a real S/4 system; where they are still missing, the definition requests all fields.
:::

**Intended flow**

- The **import dialog asks** for an S/4 import ("S/4HANA system?", plus Fiori yes/no and further questions about
  release and front-end server). If "yes", the S/4 tables are **mandatory for this import**.
- **KAAP extractor:** a dedicated definition `NEO_S4_CSI.xml` with the S/4 tables (alongside `NEO-CSI.xml`, run one after the other in
  the same system). *Available.*
- **Excel extractor:** `CSI_Tabellen.xlsm` has the mode "S4" (detailed plus S/4 tables). *Available.*

| Table | Purpose |
| --- | --- |
| `USOBAUTHINACTIVE` | evidence whether start objects such as `S_START` are actually checked in the system |
| `TOBJ_CD` | globally deactivated authorization objects (sham controls) |
| `CVERS` / `PRDVERS` | release and component level |
| `USOBHASH` | resolves `S_SERVICE` hashes to plain names (only needed for display) |
| `BUT000`, `BUT100`, `BUT050`, `TB003` / `TB003T` | business partner: population, roles in use, relationships, role catalog |
| `CVI_CUST_LINK`, `CVI_VEND_LINK` | completeness of customer/vendor integration (every customer/vendor has a business partner) |

An **S/4 consistency check** is added to the evaluations; when running with `sap_s4`, the evaluation points out
that it should be run as well.

## Did-Do: Obtaining Usage Data (STAD/ST03N) (optional, no loader yet)

Deliberately **not** part of Required/Optional above — data basis for the planned Did-Do analysis
([ROADMAP-V2.md, phase 4](https://github.com/neoprehn/iam/blob/main/ROADMAP-V2.md#phase-4--neuer-extraktor-und-did-do)):
Can-Do says what a user **may** do, Did-Do what they **actually executed** in the period under
review. This yields, among other things, "unused authorizations" (least privilege) and the
Can-Do × Did-Do comparison.

**Unlike the Can-Do tables, there is no simple SE16 export.** SAP stores the single-record
statistics (STAD) in a cluster (report `RSCOLL00` → table `MONI`) and only exposes them through
transactions, the service tool `/SDF/ST03DL`, or function modules.

:::{admonition} Unverified — check against a real system before use
:class: warning
As of 2026-10-13, no real extract is available yet. Specifically open: **whether and for how long
the workload aggregation keeps a user level (user × transaction).** The standard aggregation per
transaction contains no user; whether a user/transaction profile is available and how long it is
retained depends on release, ST-PI level and collector settings. For field names see
`config/required_tables.json` → `didDo`.
:::

**What Did-Do needs at minimum:** per `(user, tcode)` in the period under review (max. 1 year) the
number of calls plus first and last call. Did-Do attaches to the `Transaction` node (AE-12);
single records with runtime/database figures are not required for this.

### Possible Routes

| Route | Content | Assessment |
| --- | --- | --- |
| **ST03N** (expert mode, user/transaction profile) | aggregated per user and transaction: call count, period | Entry point without development; Basis can do the export. **Check availability of the user level and retention** (see warning). |
| **Function module `SWNC_COLLECTOR_GET_AGGREGATES`** | the same aggregates, machine-readable | Route for the later extractor; needs a small Z report or RFC call. Not a table export in the usual sense. |
| **STAD** (single-record statistics) | individual dialog steps with timestamps | Retention usually only days to a few weeks (parameters `stat/*`, archiving) — usable for a year only if the files were backed up regularly. |
| **`/SDF/ST03DL`** (SAP Note 2943445) | download of the workload data | Good if the ST-PI level allows it. |
| **Security Audit Log (SM20/SAL)** | audit events (logon, transaction start) | Only if it was active; **not a usage log** in the strict sense (AE-13), rather for forensics. |

### Recommended Order

1. **Obtain a sample.** Have someone with ST03N access export a small extract (user/transaction
   profile for the longest possible period). This verifies the field names in `didDo` against the
   real format — the current blocker for phase 4.
2. **Build the `EXECUTED` edge and the Can-Do × Did-Do matrix** (user → transaction with `count`,
   `firstSeen`, `lastSeen`, `asOf`, `runId`).
3. **Extractor** (Z report/RFC) only once the format is settled.

### To Clarify with the Customer Beforehand

- **Retention:** How far back do the workload data reach, and is the user level available over the
  whole period? Can be checked in ST03N and in the workload collector settings.
- **Data protection / works council:** usage data is personal. Planned: pseudonymization of the
  user ID, clear text only in justified individual cases.
- **Limits of the statement:** rare but important transactions (e.g. year-end closing) may fall
  outside the window; indirect calls (batch, RFC, calls from other programs) appear differently or
  not at all as a transaction. "Not used" is an indication, not proof.

## Columns per Table

### 01 — USR02 (Users) → `:User`
| Column | Usage |
| --- | --- |
| `BNAME` | user ID (business `id`) |
| `USTYP` | user type → subtype label (`A`=dialog, `B`=system, `C`=communication, `S`=service, `L`=reference) |
| `UFLAG` | lock indicator → subtype `Active`/`Locked` **plus** differentiated lock reasons (see below) |
| `GLTGV` | valid from (`date`) |
| `GLTGB` | valid to (`date`) |
| `TRDAT` | last logon (`date`, optional) |
| `CLASS` | user group (optional) |
| `PWDINITIAL` | password status indicator (`0`/`1`/`2`, **not a hash**) → `pwdInitial`, see below |
| `PWDCHGDATE` | last password change (`date`, **not a hash**) → `pwdChgDate` |
| `PWDSETDATE` | date of (initial/new) issuance (`date`, **not a hash**) → `pwdSetDate` |

**Lock reasons from `UFLAG`** (bit flags, decomposed on import via `apoc.bitwise.op`; ⚠️ confirm
values against your own system): `0` = not locked; bit `32` = due to failed logons; bit `64` =
by administrator (local); bit `128` = by administrator (global/ZBV). Combinations are possible
(sum of the bits, e.g., `192` = `64`+`128`). Stored as the property `lockReasons` (list) +
`uflag` (raw value); subtype label `Active` (UFLAG = 0) or `Locked` (otherwise).

**`PWDINITIAL` indicator** (⚠️ not consistently publicly documented by SAP, verify against your
own system before production use — derived empirically from the test data, see
`KONSISTENZCHECKS.md` B3): `1` correlates there consistently with `PWDCHGDATE = PWDSETDATE` ("password
never changed since issuance" — the solid finding); `2` is a mixed case (e.g., an admin-set/reset
password, a weaker signal); `0` = regularly changed.

**Deliberately NOT extracted — only the genuine hash/algorithm fields:** `BCODE*`, `BCDA*`,
`OCOD*`, `CODV*`, `PASSCODE`, `PWDSALTEDHASH`, `PWDHISTORY` (converter denylist
`convert.py:DROP_DEFAULT`). **Not** excluded are pure status/date fields such as
`PWDINITIAL`/`PWDCHGDATE`/`PWDSETDATE` — these are not hashes and do not allow the password itself
to be reconstructed (analogous to `UFLAG`/`TRDAT`, which have been loaded for a while already).
Plain-text name/address data (USR21/ADRP) is not needed for can-do — optional and separate
(did-do phase: observe pseudonymization).

> **Defense in depth:** If the hash columns were exported anyway, the converter already discards
> them during conversion (`Convert-Se16Export.ps1`, parameter `-DropColumnsLike`) — they end up
> in no CSV. The load scripts read only the needed columns anyway, so the actual hash data never
> reaches the graph.

### 02 — AGR_DEFINE (Roles) → `:Role`
| Column | Usage |
| --- | --- |
| `AGR_NAME` | role name (business `id`) |
| `PARENT_AGR` | **collective role** (confirmed) — the parent composite role; congruent with `AGR_AGRS` |
| `TEXT` | role description (single-language; canonically from `AGR_TEXTS`, see 21) → `r.text` |
| `CREATE_USR` / `CREATE_DAT` | creator / creation date (`dd.mm.yyyy` → `date`) → `r.createUsr` / `r.createDat` |
| `CHANGE_USR` / `CHANGE_DAT` | last changer / change date → `r.changeUsr` / `r.changeDat` |

Creator/changer + dates feed the **role detail page** (master-data tab). A separate **generation
date** is not contained in `AGR_DEFINE`/`AGR_1016` and is therefore not displayed.

Subtype `Composite`/`Single` is **derived**: composite = occurs in `AGR_AGRS` as `AGR_NAME` (or as
`PARENT_AGR` in AGR_DEFINE), otherwise `Single`. The subtype `Derived` and the `DERIVED_FROM` edge
(derived role → master) have **no confirmed source** in the currently extracted tables
(`PARENT_AGR` = collective role, not a derivation template) → **deferred** until the derivation
information is available.

### 21 — AGR_TEXTS (Role Texts) → `:Role.text`
| Column | Usage |
| --- | --- |
| `AGR_NAME` | role name (joins to `:Role`) |
| `SPRAS` *(or `SPRSL`)* | language key → `$lang` switch; the loader robustly reads either |
| `TEXT` | role description → `r.text` |

The canonical, **language-dependent** source for role texts (`AGR_DEFINE.TEXT` in `02` is
single-language and has gaps). Runs after `02`: the preferred language from `$lang` overwrites,
otherwise the first existing text remains. See `load/21_role_texts.cypher`.

### 22 — AGR_1016 (Profile Generation Status) → `:Role` properties
| Column | Usage |
| --- | --- |
| `AGR_NAME` | role name (joins to `:Role`) |
| `GENERATED` | `'X'` = profile generated → `r.profileGenerated` (true if **all** profiles of the role) |
| `PSTATE` | profile status (raw, uninterpreted) → `r.profileState` (distinct list) |

> ⚠️ **The table is named `AGR_1016`, not `AGR_1016B`.** The `GENERATED`/`PSTATE` columns are in
> `AGR_1016`. An earlier version read `agr_1016b.csv` → the file was missing, `r.profileGenerated`
> stayed `NULL` for all roles (and consistency check **D4** was thus ineffective). Please extract
> `AGR_1016`.

Lossless/concept-independent: records whether a role's generated profiles are present/active. In
concepts with non-generated/outdated roles, their AGR_1251 authorizations are not (fully) active
at runtime — the **finding** for this (affected roles) belongs in the analysis (phase 3, AE-10);
here only the raw fact. A role can have several profiles (`COUNTER`>1, split above 150 objects) →
aggregation per role. See `load/22_role_profile_status.cypher`.

:::{admonition} ⚠️ PSTATE meaning not officially documented
:class: warning
`PSTATE` is deliberately stored **raw**. Value observed so far: `'A'` = **active** (currently
generated version) — a commonly used SAP convention, but **not** consistently publicly documented
(analogous to `PWDINITIAL`, see USR02). The role detail page shows this interpretation only for
`'A'` (with a notice icon); other codes appear raw. Verify against your own system before
production use, should further codes appear.
:::

### 03 — AGR_AGRS (Role Hierarchy) → `CONTAINS`
| Column | Usage |
| --- | --- |
| `AGR_NAME` | collective role (composite) |
| `CHILD_AGR` | contained single role |

### 04 — AGR_USERS (User-Role Assignment) → `ASSIGNED_TO`
| Column | Usage |
| --- | --- |
| `UNAME` | user ID |
| `AGR_NAME` | role |
| `FROM_DAT` | valid-from of the assignment (`validFrom`, `date`) |
| `TO_DAT` | valid-to of the assignment (`validTo`, `date`; `99991231`→`9999-12-31`) |

### 05 — AGR_PROF (Role → Profile) → `HAS_PROFILE`
| Column | Usage |
| --- | --- |
| `AGR_NAME` | role |
| `PROFILE` | the role's generated authorization profile |

`AGR_PROF` (columns `AGR_NAME`, `PROFILE`) suffices for `HAS_PROFILE` — `AGR_1016B` is **not**
additionally needed.

### 06 — UST04 (User → Profile Directly) → `HAS_PROFILE`
| Column | Usage |
| --- | --- |
| `BNAME` | user ID |
| `PROFILE` | directly assigned profile (e.g., `SAP_ALL`) |

### 07 — USR11 (Profile Texts) → `:Profile` properties
| Column | Usage |
| --- | --- |
| `PROFN` | profile name (business `id`) |
| `PTEXT` | profile text |
| `LANGU` | language (filter, e.g., `D`/`E`) |

Profile nodes are created from the referencing sources (AGR_PROF, UST04) and are enriched here
with the text.

### 08 — AGR_1251 (Authorization Data) → `:Authorization`, `HAS_AUTH`, `FOR_OBJECT`
| Column | Usage |
| --- | --- |
| `AGR_NAME` | role (carrier of the authorization) |
| `OBJECT` | authorization object (→ `:AuthObject`, e.g., `S_TCODE`) |
| `AUTH` | auth instance name (grouping key) |
| `FIELD` | authorization field (e.g., `ACTVT`, `BUKRS`, `TCD`) |
| `LOW` | value/from-value |
| `HIGH` | to-value (for ranges) |
| `DELETED` | indicator — rows with `X` are filtered out |

**Grouping (AE-03):** one `:Authorization` node per (`AGR_NAME`, `OBJECT`, `AUTH`) within a
`dataset`. Field values as properties on the node: per field `f_<FIELD>` as a list; ranges as
`"LOW..HIGH"`. `*` is preserved (AE-06).

### 09 — TSTC (Transaction Catalog) → `:Transaction`
| Column | Usage |
| --- | --- |
| `TCODE` | transaction code (business `id`) |
| `PGMNA` | program name (optional) |

### 10 — USOBT_C (SU24: Suggested Values) → `CHECKS` + `PROPOSES`
| Column | Usage |
| --- | --- |
| `NAME` | transaction code |
| `OBJECT` | authorization object (SU24 suggestion) |
| `FIELD` | authorization field (suggested value) |
| `LOW` | suggested from-value (can be empty — then only the field itself is relevant, without a default) |
| `HIGH` | suggested to-value (usually empty, except for genuine ranges) |

The edge `(:Transaction)-[:CHECKS]->(:AuthObject)` is built from the unique (`NAME`, `OBJECT`)
pairs (`load/10_su24_checks.cypher`). Additionally (since 2026-09-08,
`load/11_su24_proposals.cypher`) a `(:Transaction)-[:PROPOSES {field, low, high}]->(:AuthObject)`
edge per (`NAME`,`OBJECT`,`FIELD`) row — the basis for the USOBT-based query builder
([ROADMAP-V2.md](https://github.com/neoprehn/iam/blob/main/ROADMAP-V2.md#phase-1--admin-editor-v2-und-regelpflege)). `FIELD`/`LOW`/`HIGH`
are **already included in the extraction scope so far** (confirmed on 2026-09-08 against a real
dataset, fields consistently populated) — no additional SAP-side extraction needed, just unused until
now. `LOW`/`HIGH` can contain SAP parameter-ID placeholders (`$EKORG`, `$WERKS`, … instead of a
concrete value) — this marks an org-level field, analogous to the already-known org fields of the
can-do analysis.

The distinction "check active/suppressed" (`USOBX_C.OKFLAG`) is still missing — if needed, this
can be refined later via the optional `USOBX_C` (verify the column name/meaning against a real
extract sample before use; no extract available yet).

### 25 — T000 (Client Master Data) → `:Dataset` properties
| Column | Usage |
| --- | --- |
| `MANDT` | client number → `d.mandant` |
| `MTEXT` | company name/client label → `d.companyName` |
| `ORT01` | location → `d.city` |
| `MWAER` | currency → `d.currency` |
| `LOGSYS` | logical system → `d.logicalSystem` |

⚠️ T000 lists **all** clients known in the system, not just the extracted one — a real extract had
6 rows instead of the one originally assumed. Which row belongs to the extract is not stated
explicitly anywhere; `load/25_dataset_meta.cypher` therefore determines it via `USR02.MANDT`
(SE16 extractions always run in exactly one client context, so every USR02 row carries the same
value) and writes only the matching T000 row onto the already-existing `:Dataset` node (runs after
`00_dataset.cypher`). Basis for the company/client/time-slice grouping on the start page
([ROADMAP-V2.md](https://github.com/neoprehn/iam/blob/main/ROADMAP-V2.md#phase-3--vergleich-interview-ergebnisse-und-erweiterte-exporte)).
The remaining columns (`ADRNR`, `CC*` system-changeability indicators, `CHANGEUSER`/`CHANGEDATE`)
are documented within the extraction scope, but (so far) unused, with no recognizable benefit for
can-do.

## Validation (AE: Import Validation)

After the import, counters per node/edge type are checked against the source row counts of the
CSVs (script `load/99_validate.cypher`, end of phase 2). Spot checks against SAP (individual
users/roles) secure the business traceability (DoD).

## What Is (Still) NOT Modeled Here

- **Profile own values** (manually maintained profiles via `UST12`/`USR12`, profile contents
  `UST10S`): the role-based path via `AGR_1251` is covered; pure profile-auth values outside of
  roles can be added in a follow-up step if needed.
- **`DERIVED_FROM` / derived roles**: no confirmed source in the extracted tables (`PARENT_AGR` =
  collective role). Can be retrofitted once the derivation template is available.
- **Check indicator** (`USOBX_C.OKFLAG`): not extracted; `CHECKS` is based on the USOBT_C
  suggestion objects. Refining "active/suppressed" is possible later.
- **Fiori/OData layer** (S/4): deliberately deferred (see [Data Model](datamodel.md)).
- **Org-level pivot** (`AGR_1252`, `OrgValue` nodes): optional, only if needed.
