<div align="center">

# coursesmith

**Turn any subject into a complete course, built from sources you can check.**

Every fact traces back to the exact sentence it came from.

![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/license-MIT-16a34a)
![Sources: Wikipedia + vetted](https://img.shields.io/badge/sources-Wikipedia%20%2B%20vetted-7c3aed)
![No services needed](https://img.shields.io/badge/runs-locally-ea580c)

</div>

---

## What it does

Give coursesmith a subject. It can be a whole field like soil science, a mid-sized topic like plate tectonics, or a
narrow question like *how do full-range, flat-response speakers work?*

coursesmith then does the work a good teacher would do before a class:

1. **Finds** the pages a course on that subject needs.
2. **Pulls out** their facts and merges the ones that overlap.
3. **Orders** them so each idea builds on the last, from foundations to advanced.
4. **Writes** them up as clear prose, with figures and optional questions.
5. **Splits** the whole thing into short lessons you can read one a day.

```mermaid
flowchart LR
    classDef src fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef eng fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef out fill:#dcfce7,stroke:#16a34a,color:#14532d

    W["📚 Wikipedia"]:::src --> CS
    V["📄 Vetted sources<br/>RFCs · repos · docs · papers · PDFs"]:::src --> CS
    CS["⚙️ coursesmith<br/>find · extract · order · write"]:::eng --> C["🎓 Your course<br/>every fact cited"]:::out
    C --> EPUB["📖 EPUBs"]:::out
    C --> JSON["🧩 course.json"]:::out
    JSON --> APP["Web app"]:::out
    JSON --> CARDS["Flashcards"]:::out
    JSON --> DAILY["Daily e-reader lessons"]:::out
```

What you build on top is up to you. EPUB export is built in, and `course.json` holds everything else you need.

## The one rule

> [!IMPORTANT]
> **Every fact comes from a cited source sentence. Nothing comes from a model's general knowledge.**
>
> Wikipedia is the default source. You can add others, but only ones you approve. Language models help find pages,
> judge scope, order ideas and write prose. They work only from the cited facts they're handed.

Here's what that rule looks like in practice. Each layer of the course points back to the one below it, all the way
down to a sentence on a specific page at a specific revision.

```mermaid
flowchart LR
    classDef src fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef eng fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef out fill:#dcfce7,stroke:#16a34a,color:#14532d

    S["Source sentence<br/>page · revision · id"]:::src -->|cited by| F["Fact"]:::eng
    F -->|grouped into| E["Entry<br/>prose from its facts only"]:::eng
    E -->|bundled into| U["Unit<br/>one short lesson"]:::out
```

## See it in action

Four finished courses live in their own repo,
[coursesmith-courses](https://github.com/ggroshans/coursesmith-courses). This repo holds only the engine.

| Course | Order | Size |
|---|---|---|
| **Soil science** | foundations → advanced | 2,629 entries in 584 units |
| **Nature economy** | foundations → advanced | 3,932 entries in 874 units |
| **Earth history** | chronological | 1,672 entries in 365 units |
| **System design** | foundations → advanced | 1,127 entries in 322 units |

Each one ships `output/course.json` (the whole course), `output/course.md` and `output/curriculum.md`.

<details>
<summary><b>A sample entry from the soil science course</b></summary>

> **Half solid, half empty: what a soil is made of**
>
> Half of a typical soil is not solid at all. About 50% of its volume is solids, 45% mineral grains and 5% material
> from living things, alive or dead. The other 50% is pores, half filled with water and half with gas. Soil
> composition describes these proportions. In the short term the mineral and organic shares stay constant, while
> water and gas trade places. A rise in one is balanced by a fall in the other. …

Each sentence of that prose rests on facts, and each fact cites the source sentences behind it.

</details>

---

## Quick start

### 1. Install

```sh
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -e .
.venv/bin/python -m unittest discover -s tests -t .
```

You need Python 3.9 or newer. Nothing else: no database, no servers. The page cache and the sentence index are
plain local files under `cache/`.

### 2. Tell Wikipedia who you are

Wikimedia asks crawlers to leave a way to contact them. Set `COURSESMITH_CONTACT` to an email address or URL, or
write it to `cache/contact.txt`. `crawl` won't run without one.

The crawler is polite by design. It makes at most one request every two seconds, asks for no more than 50 titles
at a time and backs off when told to (`retry-after`). A small subject crawls in minutes. A large one takes a few
hours.

### 3. Pick a workspace

A course is a folder, `subjects/<slug>/`, that lives inside a **workspace**. The engine reads and writes only the
workspace. Its page cache (`cache/`) and EPUBs (`build/`) stay in the engine checkout and aren't committed.

```sh
coursesmith --workspace ~/my-courses init my-subject --title "..."
# or set it once:
export COURSESMITH_WORKSPACE=~/my-courses
```

A workspace can be a plain folder or a git repo of your own. If you don't set one, it's the engine checkout itself.

### 4. Start a subject

```sh
coursesmith init frfr-speakers --title "How FRFR speakers work" \
    --seed "Full-range speaker" --seed "Loudspeaker" --category Loudspeakers
```

This creates `subjects/frfr-speakers/subject.yaml`, with every setting explained in a comment. Edit it, then work
through the pipeline below. Run `coursesmith status` anytime to see where each subject stands.

---

## How a course gets built

Building a course takes five phases. Three kinds of workers share the job, and the colors below show who does what.

🟦 **The engine** runs a command &nbsp;·&nbsp; 🟪 **An agent** runs a judgment pass &nbsp;·&nbsp; 🟧 **You** review a
checkpoint &nbsp;·&nbsp; 🟩 **Output**

```mermaid
flowchart TB
    classDef eng fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef agent fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef you fill:#ffedd5,stroke:#ea580c,color:#7c2d12
    classDef out fill:#dcfce7,stroke:#16a34a,color:#14532d

    subgraph P1["① Map the subject"]
        direction LR
        frame["Frame<br/>parts & chapters"]:::eng --> fy{{"Edit frame.yaml"}}:::you
        fy --> crawl["Crawl<br/>fetch pages"]:::eng
        crawl --> judge["Judge<br/>in scope or out?"]:::agent
        judge --> plan["Planner<br/>full syllabus"]:::agent
        plan --> sy{{"Add missing branches"}}:::you
    end

    subgraph P2["② Gather the facts"]
        direction LR
        extract["Extract<br/>sentences"]:::eng --> grph["Graph<br/>concepts & links"]:::eng
        grph --> cov{{"Choose gap-fill crawls"}}:::you
        cov --> dossier["Dossiers<br/>facts per concept"]:::eng
    end

    subgraph P3["③ Build the entries"]
        direction LR
        cons["Consolidate<br/>facts → entries"]:::agent --> dup{{"Resolve duplicates"}}:::you
        dup --> gap["Gap-fill<br/>find what's missing"]:::agent
        gap --> sel["Select"]:::eng
    end

    subgraph P4["④ Shape the course"]
        direction LR
        order["Order<br/>prerequisites first"]:::agent --> lock{{"Read curriculum, lock it"}}:::you
        lock --> verify["Verify<br/>check conflicts"]:::agent
        verify --> write["Write<br/>prose & figures"]:::agent
        write --> look{{"Look at every figure"}}:::you
    end

    subgraph P5["⑤ Publish"]
        direction LR
        units["Units<br/>+ questions"]:::eng --> exp["course.json"]:::out
        units --> epub["EPUBs"]:::out
    end

    P1 --> P2 --> P3 --> P4 --> P5
```

### Every stage, step by step

Every command takes the form `coursesmith <command> <subject> [args]`. Run `coursesmith <command> -h` for help with
any one of them.

| Stage | Commands | 🟧 Your part |
|---|---|---|
| **Frame** | `frame build` | **Edit** `frame.yaml` (parts, chapters, seeds). Label `scope/calibration.csv`, then run `scope tune`. |
| **Crawl** | `crawl [--depth N]`, then `crawl --hubs` | |
| **Judge** | `scope judge-packets`, judge passes, `scope judge-merge`, `crawl --judged` | Spot-check `scope/judge.json`. |
| **Syllabus** | `frame plan-packet`, planner pass, `frame resolve`, `crawl --judged`, `dossier --phrases` | **Add** new branches to `frame.yaml`. Read `reports/syllabus.md`. |
| **Extract** | `extract` | |
| **Graph** | `graph build [--pageviews]` | |
| **Coverage** | `report coverage` | **Decide** which gaps to crawl for. |
| **Dossiers** | `dossier` | |
| **Consolidate** | consolidation passes, then `finalize` | Resolve `reports/duplicates.md`. |
| **Gap-fill** | `report gaps [--probe]`; `frame add`, `crawl`, `extract`, `graph build`, `dossier --new`, passes, `finalize --merge`, `finalize` | **Choose** the pages. Accept the gaps you can't fill under `gaps: accepted:`. |
| **Select** | `select` | |
| **Order** | `order packet`, ordering pass, `order build` | **Read** `output/curriculum.md`, then run `order lock`. |
| **Verify** | `crawl --context`, `verify`, verification pass | Read every genuine conflict. |
| **Explain** (optional) | `explain packet`, scout pass, `explain resolve` | **Read** `reports/explain.md`; fix wrong page matches. |
| **Write** | `write skeleton`, writing passes (prose and figures), `write render`, `write check` | Spot-read the prose. |
| **Figures** | `figures` draws `figures.json`: Mermaid flowcharts, cycles, layers, scales, bar charts, trees, tables | Look at every one. |
| **Units** | `units build`. For courses with questions: `write questions`, a question pass, `write render`, then `units build` again (units copy their questions only when built). | |
| **Images** | `images` (only when `edition.images: true`) | |
| **Output** | `export`; `publish build` and `publish check` for EPUBs | |

> [!TIP]
> **Changed some entries?** Re-run this chain:
> `finalize` → (`report gaps` → gap-fill → `finalize`) → `select` → `order build` → `verify` → `write skeleton` →
> `write render` → `units build` → (question pass → `write render` → `units build`) → `export` / `publish build`.
>
> Entry ids never change after `order lock`.

**Lookup commands** help you (or an agent) dig into the sources:

| Command | Shows you |
|---|---|
| `sections`, `page` | A page's sentences, with their ids |
| `search` | Every sentence in the subject that contains a phrase |
| `sent` | Sentences by id |
| `ctx` | The sentences around a phrase |

---

## Passes: where agents do the judgment work

Some steps need judgment, not just computation. Is this page in scope? Which idea has to come first? Do these two
sources really disagree? coursesmith hands those steps to an agent as a **pass**.

The engine never trusts a pass blindly. It checks every answer before accepting it.

```mermaid
sequenceDiagram
    autonumber
    participant E as ⚙️ Engine
    participant A as 🤖 Agent
    participant G as 📘 guides/

    E->>A: Writes a packet (work/.../*.md)
    G->>A: The matching guide: what to read, write, and check
    A->>A: Reads cited sentences, makes the calls
    A-->>E: Answer as JSON
    E->>E: Merges and validates
    alt Breaks a rule or cites a missing sentence
        E--xA: Rejected
    else Passes every check
        E->>E: Accepted into the course
    end
```

Any capable coding agent can run a pass. Point it at the repo, the guide and its packet. Passes over separate
packets can run in parallel, one agent per packet. Give each parallel pass its own scratch folder
(`subjects/<slug>/work/tmp/<pass>/`).

The safety net is strict. `finalize`, `order build`, `write check` and `publish check` reject anything that
breaks the rules, and every fact must cite sentence ids that actually exist.

| Guide | Reads | Writes |
|---|---|---|
| `SOURCES_GUIDE.md` | `work/sources/packet.md` | `work/sources/found.yaml` |
| `JUDGE_GUIDE.md` | `work/scope/judge-packet-NN.md` | `scope/judge/batch-NN.json` |
| `PLANNER_GUIDE.md` | `work/scope/plan-packet.md` | `scope/syllabus.json` |
| `CONSOLIDATION_GUIDE.md` | `work/dossiers/<chapter>/chunk_NN.md` | `entries/draft/<chapter>.partNN.jsonl` |
| `GAPFILL_GUIDE.md` | `reports/gaps.md`, `reports/coverage.md`, gaps files | `frame.yaml` seeds, more draft entries |
| `ORDERING_GUIDE.md` | `work/order/packet*.md` | `work/order/prereqs.NN.json` |
| `VERIFICATION_GUIDE.md` | `verify/worklist.md` | `verify/reviews.json` |
| `EXPLAIN_GUIDE.md` | `work/explain/packet-NNN.md` | `work/explain/assumes.NNN.json` |
| `WRITING_GUIDE.md` | `work/write/packet-<part>.md`, `questions-packet*.md` | `work/write/fill.<part>.NN.json` |

---

## Beyond Wikipedia

Wikipedia is the default and needs no setup. A subject can also draw on other **vetted** sources: GitHub
repositories, IETF RFCs, official docs sites, PDFs, papers and other MediaWiki sites.

*Vetted* means two things. A person approved the list, and the license was read from the source itself. The crawl
never wanders outside that list.

```sh
coursesmith init system-design --title "System design interview questions" --questions
coursesmith sources discover system-design   # find candidates → scope/sources.candidates.yaml
coursesmith sources packet system-design     # optional: a brief for a web-search session
coursesmith sources merge system-design      #           ...then fold its found.yaml back in
# accept candidates by copying them under `sources:` in subject.yaml, then:
coursesmith sources check system-design --fix-refs   # reads each LICENSE, pins commits, checks allowlists
```

### Courses made from your own files

Set `sources_only: true` in subject.yaml and Wikipedia is not used at all: nothing is fetched from it, and only the
sources you list exist. Point a `local` source at a folder (or one file) of Markdown, text, HTML or PDF and every
file becomes a page of the course. Links between files work as relative paths and `[[wikilinks]]`.

```yaml
sources_only: true
sources:
  - name: field-notes
    adapter: local
    path: ~/notes/field-notes        # include/exclude globs, and selector/drop for HTML files, are optional
    tier: primary
```

Files are keyed `local>field-notes/path/to/file.md` and are all seeded. A file's version is the hash of its bytes.
The default license is "all rights reserved", which suits `distribution: personal` (the default) and makes
`publish check` refuse a public edition unless you declare something else.

### Docs repositories written for Microsoft Learn

Microsoft's documentation (the .NET docs, for one) lives in GitHub repositories as Markdown with DocFX extensions.
Add `markup: docfx` to the source and the engine strips what would read as stray text: code and include lines, zone and
tab markers, `<xref:...>` links (kept as the type or member name) and callout tags (kept as "Note:", "Warning:").
Sections named *See also* and *Next steps*, which are only lists of links, are dropped. Code samples are not course text; the prose around them is.

### Naming pages from other sources

A page from another source has a **key**. Wikipedia pages keep their bare titles, so nothing built earlier changes.

| Source | Key example |
|---|---|
| Wikipedia | `Soil` |
| IETF RFC | `rfc>9110` |
| GitHub | `gh>owner/repo/path.md` |
| Docs site | `doc>host/path` |
| Paper | `paper>10.1145/...` |
| Local file | `local>source-name/path/to/file.md` |

List keys under `seeds:` or in `frame.yaml`, just like any Wikipedia page.

### When sources disagree

Each source has a **trust tier**. When two sources disagree, the higher tier's value becomes the fact, and the
other is recorded as a conflict.

```mermaid
flowchart LR
    classDef t1 fill:#1e3a8a,stroke:#1e3a8a,color:#ffffff
    classDef t2 fill:#2563eb,stroke:#2563eb,color:#ffffff
    classDef t3 fill:#60a5fa,stroke:#2563eb,color:#0b1b3f
    classDef t4 fill:#bfdbfe,stroke:#2563eb,color:#0b1b3f
    classDef t5 fill:#dbeafe,stroke:#2563eb,color:#0b1b3f
    classDef t6 fill:#eff6ff,stroke:#2563eb,color:#0b1b3f

    O["official"]:::t1 --> S["standard"]:::t2 --> P["primary"]:::t3 --> R["reference"]:::t4 --> C["curated"]:::t5 --> M["commentary"]:::t6
```
<p align="center"><sub>Most trusted on the left, least on the right.</sub></p>

### Licenses stay visible

Every entry's tag line, every EPUB's "Sources and license" page and `course.json` name the pages, versions and
licenses used.

- **`distribution: personal`** (the default) allows sources with NonCommercial or NoDerivatives licenses and says so.
- **`distribution: public`** makes `publish check` refuse them.

### Courses made of questions

Set `course_type: questions` and flag parts or single chapters with `question: true`. Now each flagged chapter is one interview-style
question. A **Worked example** entry answers it in longer paragraphs and comes last in its chapter. Before it come
the concepts a good answer relies on.

A question chapter doesn't have to close the course. Put it right after the last concept chapter its answer relies
on, and the questions climb with the course: system design has 26, each placed straight after the chapter that
teaches what it needs.

Capacity math like "about 4 writes a second" is declared as a derived number. The checks recompute it, so it can
never sneak past the sourced-numbers rule. Architecture diagrams use `flow` figures with database cylinders and
tier boxes. Everything else, from the daily units to `course.json`, works the same way.

---

## Code listings: keep a source's code blocks

By default a course is prose only. A docs source that teaches through code can keep it. On a `github` source with
`markup: docfx`, add `code: {drop: [vb], max_lines: 80}`: fenced blocks, `:::code` blocks and `[!code-csharp[..](..)]`
references (the snippet files are read from the pinned commit, with their `id` regions and line ranges) are stored beside
the sentences, each with an id and the sentence it follows. A subject-level `code: {per_entry: 3, max_lines: 40}` turns
on placing them. The writer packet lists the listings an entry may use (those that follow a sentence it cites, or sit in
a section it cites), and the writer puts `{{code:<id>}}` on a paragraph of its own. The code is inserted verbatim by
`write render`, the EPUB and `export` (`entries[].listings`); a writer never retypes it. `write check` fails an id the
entry may not place, a repeat, or a token inside a paragraph. Code adds no facts: numbers in prose still need a fact.
See `coursesmith/listings.py`.

`html` and `local` sources keep code the same way: add `code: {max_lines: 80}` to the source and every `<pre>` block or
fenced block becomes a listing (its language comes from the `language-xxx` class or the fence), with the same
subject-level `code:` setting to place them. Handy for request and response samples in API docs.

`coursesmith frame from-map <subject>` builds `frame.yaml` for a one-source docs course from `scope/frame_map.yaml`:
parts and chapters in reading order, each listing glob patterns; a page goes to the first chapter that matches.

## Explain mode: teach what the entries assume

Documentation and reference material assume a lot: that you know what a thread is, what HTTP does, why anyone
would want dependency injection. Explain mode is an optional layer that finds those assumptions and teaches them
in place, in the same course format. It is off unless `subject.yaml` has an `explain:` block.

```yaml
explain:
  audience: "a developer who knows another language but is new to .NET"   # who is reading
  focus: ""        # optional: what they most want from the course
  background: 3    # background pages the scout may name per entry
  blurbs: 1        # boxed mini-lessons per entry, at most
  terms: 3         # one-line definitions of assumed words per entry, at most
```

```mermaid
flowchart LR
    classDef eng fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef agent fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef you fill:#ffedd5,stroke:#ea580c,color:#7c2d12
    classDef out fill:#dcfce7,stroke:#16a34a,color:#14532d

    pk["explain packet"]:::eng --> sc["Scout<br/>what does each entry assume?"]:::agent
    sc --> rs["explain resolve<br/>find and fetch Wikipedia pages"]:::eng
    rs --> rp{{"Read reports/explain.md"}}:::you
    rp --> wr["Writers add terms & blurbs<br/>citing those sentences"]:::agent
    wr --> ck["write check<br/>same rules as the text"]:::eng --> out["Terms and blurbs in<br/>EPUBs, course.md, course.json"]:::out
```

Run it after `verify` and before `write skeleton`. The result is the same course as without it, with two additions
under an entry's text: **terms** (a one-line definition of a word the entry assumes) and **blurbs** (a short boxed
lesson on a concept worth stopping for). The writers also see your `audience`, so the prose is pitched at that reader.

> [!IMPORTANT]
> **The one rule still holds.** A term or blurb may only use sentences it cites, from the entry's own facts or from
> the background pages the scout named. `write check` and `publish check` fail a citation from anywhere else, and a
> number that none of the cited sentences contains. Where the background is thin, there are fewer blurbs.

| | |
|---|---|
| **Where background comes from** | Wikipedia, resolved by search, with disambiguation pages skipped. A topic that is already a course entry is linked with `{{ref:id}}` instead of explained twice. |
| **What you review** | `reports/explain.md` lists every phrase and the page it became. Fix a wrong match in `work/explain/pages.json`. |
| **What it costs** | One Wikipedia search and one page fetch per new phrase (shared by every subject; the usual one request every two seconds), plus one scout answer per 60 entries. |
| **What it adds to the output** | `entries[].explain` in `course.json` (absent when there is nothing to show), boxed blurbs and definitions in the EPUBs, and the background pages in the sources and license list. |

---

## Subjects of every size

coursesmith scales from a whole field down to a single question. What changes is how you point it at the subject.

| | 🌍 A whole field | 🗺️ A medium topic | 🔍 A niche topic or question |
|---|---|---|---|
| **Example** | Soil science | Plate tectonics | How FRFR speakers work |
| **Main lever** | `hubs` in `subject.yaml` | A few seeds + 1–2 category roots | Two or three seed articles |
| **Frame** | Sketch parts with hints; `frame build` places every hub page | `frame build` with no parts; chapters come from categories | Leave `hubs` empty |
| **Then** | Judge sorts borderline pages; planner lays out the full syllabus | Planner proposes the branches | Lower `scope.threshold` to 3–4; try `crawl --depth 3` |

**For a whole field,** `hubs` means the subject's navbox, index page, Vital Articles sections and WikiProject.
Concepts with no article of their own get assembled from sentences scattered across many pages
(`dossier --phrases`). [`docs/DISCOVERY_DESIGN.md`](docs/DISCOVERY_DESIGN.md) explains how this works and what it
measured on soil science.

**For a niche topic,** lean on the planner and judge passes. They find pages from neighboring fields that the topic
depends on. A question about speakers needs acoustics and electronics pages that never mention speakers in their
titles.

> [!NOTE]
> Some floors are tuned for large subjects and may need lowering for very small ones: `SEED_MIN` and the three-page
> category cluster in `coursesmith/frame/build.py`, `MIN_PHRASE_SENTENCES` in `coursesmith/frame/syllabus.py`, and
> `MIN_LINKS` in `coursesmith/crawl/judge.py`. Units adapt on their own. A course of 7 entries gets two units.

---

## What you get

| Output | Made by | What's inside |
|---|---|---|
| **`output/course.json`** | `coursesmith export` | The outline. Every entry in order with its prose, facts and citations. Units, glossary and questions. The full text of every cited sentence, with its page and revision. |
| **EPUBs** | `coursesmith publish build` | The whole course as one book (content only, grouped by part and chapter, with one sources and license page at the end), in `build/epubs/<slug>/`. `--units` also builds one EPUB per unit. |
| **Subject files** | every stage | Each one is documented in [`SCHEMA.md`](SCHEMA.md). |

[`docs/OUTPUT.md`](docs/OUTPUT.md) describes the `course.json` format and includes recipes for a web app,
flashcards and search.

### Keeping a course fresh

Sources change. Here's how a course keeps up:

1. **Re-crawl.** New revisions are stored beside the old ones.
2. **Run `extract`, then `finalize`.** It lists every entry whose cited sentences changed or vanished.
3. **Re-run passes for only those entries.** Everything else stays put.

This works because a sentence id is a hash of its page title and text. Unchanged sentences keep their ids. If the
page cleaner itself gets a fix, `reclean` re-cleans cached pages and carries every citation over to the new ids.

---

## Under the hood

<details>
<summary><b>Repository layout</b></summary>

```
coursesmith/    the `coursesmith` command
  sources/        source adapters (wikipedia, github, html, rfc, pdf, paper), registry, keys, licenses, discover, check
  text/           DOM, Markdown, PDF and bracketed-reference text for every source
  crawl/          API client, page store, cleaning, citations, scope, judge, crawl
  extract/        sentence splitting, the sentence index, mentions, dates
  frame/          hub readers, frame builder, syllabus planner and resolver, coverage
  graph/          concept graph, importance, difficulty, RefD prerequisites
  consolidate/    dossiers, finalize
  order/          selection, pedagogical and chronological ordering
  verify/         OpenAlex/Crossref lookups, authorities, reviews
  write/          writer packets, render, checks
  publish/        units, EPUB, covers, images, checks, export
  port/           reclean
guides/         briefs for the passes
sources/        registry.yaml: domains and repos vetted once, with the license read and when
docs/           design (DESIGN.md), discovery (DISCOVERY_DESIGN.md), output format (OUTPUT.md)
tests/          unit tests
cache/          gitignored: shared page cache keyed by page key and version, sentence index, images
build/          gitignored: EPUBs
```

</details>

**Further reading**

- [`docs/DESIGN.md`](docs/DESIGN.md): the entry schema, verification, ordering and voice
- [`docs/DISCOVERY_DESIGN.md`](docs/DISCOVERY_DESIGN.md): how coursesmith finds what a subject needs
- [`docs/OUTPUT.md`](docs/OUTPUT.md): the `course.json` format and what to build with it
- [`SCHEMA.md`](SCHEMA.md): every file in a subject folder

<details>
<summary><b>Renamed from wikicourse</b></summary>

The package and command were called `wikicourse` before version 0.2.

- `COURSESMITH_ROOT`, `COURSESMITH_WORKSPACE`, `COURSESMITH_CONTACT` and `COURSESMITH_MIN_INTERVAL` replace the
  `WIKICOURSE_*` variables. The old names still work as a fallback.
- The `course.json` format id stays `wikicourse-course`, because readers match on it.
- If you rename the repo folder, update the `course` path in the xteink-daily config. It points at
  `<workspace>/subjects/<slug>/output/course.json`.

</details>

## License

The code is MIT licensed (see [`LICENSE`](LICENSE)).

Course content is a different matter. That covers everything in a workspace's `subjects/` folder and everything the
engine exports. It comes from Wikipedia (CC BY-SA 4.0) and, when a subject lists them, other sources under their own
licenses. Each piece is attributed through the cited revisions and versions. See [`NOTICE.md`](NOTICE.md) for
details.
