# Literature-Review Methodology (IS-flavored, generalizes to management/CS)

Reusable decision rules and templates for review-based theses. Adapt names to the
discipline; the structure carries.

## 1. Review-type decision (Paré et al. 2015 typology)

- **Scoping review** — map an emerging, heterogeneous field; breadth over appraisal;
  flexible inclusion; integrates qualitative + quantitative + practice-oriented work.
  Choose when: field is young, key work appears outside the discipline's core outlets,
  constructs are still forming.
- **Systematic review** — targeted analysis of effects/relationships between defined
  constructs; quality appraisal matters.
- **Hybrid is legitimate:** "scoping review with elements of systematic analysis" =
  scoping breadth + a structured coding of specific mechanisms/relations borrowed from
  the systematic tradition. Name the borrowing explicitly in the methods chapter.
- Other Paré types (descriptive, narrative, umbrella, realist, critical, theoretical)
  — mention only to justify the choice.

## 2. The method stack (name each role explicitly)

| Role | Standard |
|---|---|
| Review-type typology | Paré et al. 2015 |
| Scoping method | Arksey & O'Malley 2005 + Peters et al. 2021 (JBI refinements) |
| Reporting/quality gates | **PRISMA-ScR** (Tricco et al. 2018) for scoping — *not* PRISMA 2009/Liberati (that's for systematic reviews/meta-analyses; citing it for a scoping review is a classic error) |
| Search documentation | vom Brocke et al. 2009 (document databases, strings, variants, hit counts, dates) |
| Synthesis/structuring | Webster & Watson 2002 (concept matrix; concept-centric not author-centric; backward/forward search) |
| SE-only alternative | Kitchenham — drop unless the thesis is software engineering |

## 3. Research-question design

- One umbrella RQ + 2–3 sub-RQs (e.g., RQ1 phenomena/risks, RQ2 mechanisms/solutions,
  RQ3 challenges/gaps). Everything else the student wants to know becomes **cross-cutting
  coding dimensions** or discussion fodder — protects scope.
- Modality must match the method: a literature review answers "what does the literature
  propose/report", not "what should organizations do". Replace "should/must" with
  "is proposed", "can … address".
- Supervisor-approved RQs are constraints: fix typos, leave semantics, note concerns
  separately.
- Scope statements: make explicit what is *out* (e.g., purely national/supranational
  regulation without organizational perspective) and keep the wording hedged if the
  student wants exploratory freedom ("dimensions that *may* structure the analysis").

## 4. Coding scheme / concept matrix template

Present as a table: Dimension | Values/examples | Feeds into (RQ#). Typical dimensions
for a governance/management review (adapt): risk types & criticality; affected
stakeholders; antecedents/drivers; mechanism type (**structural / procedural /
relational** — originates from De Haes & Van Grembergen 2009 in IT governance); object
of governance (e.g., data / model / system); organizational locus (who owns it);
interaction with regulation; industry; lifecycle phase (e.g., pre-/during-/
post-development, cf. NIST-style lifecycles); reported outcomes; reported challenges;
research type/cluster (empirical–conceptual–design; enables "maps the field" claims).

## 5. Search strategy

- **Block design:** Block A = phenomenon terms + word family; Block B = domain terms
  (synonym set); optional Block C = context restrictor (e.g., organization*). Combine
  with AND between blocks, OR within.
- **Noise control:** bare high-frequency terms (e.g., "risk", "compliance") explode
  false positives (papers about *using* the phenomenon for X rather than governing the
  phenomenon). Keep them out of the main string; run them as **documented pilot
  variants** with hit counts (vom Brocke) so the choice is defensible.
- **Field combinations:** test title/abstract/keyword scopes per database; document
  which was chosen and why.
- **Databases:** justify positively (multidisciplinary coverage: Scopus, Web of Science;
  disciplinary core: e.g., AIS eLibrary for IS incl. major conferences). Google Scholar:
  not a primary source (noise, no reproducible export) but legitimate for backward/
  forward citation chasing.
- **Time window:** justify substantively (field inflection points, regulation dates,
  coverage of prior reviews) and pair with backward search (Webster & Watson) so seminal
  older work still enters.
- **Inclusion/exclusion:** peer-review/publication status, outlet discipline (with a
  declared case-by-case rule for a scoping review), language, thematic fit including
  named false-positive patterns, and a grey-literature policy. A DOI is useful evidence
  of publication identity, not a universal quality threshold; a persistent official
  proceedings record can be sufficient when the protocol permits it. Keep standards or
  regulations as context sources where relevant even if editorials/posters are excluded.
- Sample sizes of comparable published reviews (often 25–60 core papers) are useful to
  calibrate supervisor expectations for a thesis.

### 5.1 Parallel structured extraction

Parallel extraction is an optional throughput mechanism for a sufficiently large,
already identified candidate set. Use it only when the environment provides suitable
agent isolation and the current task authorizes that review phase.

- Choose batch size and concurrency from document length, available context and runtime
  limits. Fixed values such as five papers or three agents are implementation defaults,
  not methodological rules.
- Give every extractor the same codebook version, field definitions and supplied source
  material. Keep the lead reviewer responsible for merging, validation and decisions.
- Require structured output with at least: `record_id`, stable identifier if available,
  `title`, `evidence_level` (`metadata`, `abstract`, or `full_text`), `source_pointer`,
  extracted fields, supporting text locations or spans, explicit `not_reported` values,
  and unresolved issues. Preserve the input records and extraction provenance.
- Do not infer findings, methods or limitations from a title. With abstract-only input,
  extract only what the abstract explicitly supports and mark everything else
  `not_reported`; full-text claims require full-text evidence and locators.
- Before partitioning the full set, have extractors process a common calibration sample.
  Compare interpretations and thresholds, settle disagreements against the codebook,
  then retain a shared or duplicate spot-check sample. The lead reviewer adjudicates
  conflicts and records corrections.
- Keep extraction, screening and coding as separate states. An extractor may surface
  evidence relevant to inclusion but must not silently change the inclusion decision.
- Store query provenance separately from content codes. A field such as
  `search_branch_provenance` may use `G_only`, `R_only`, `both`, or `unknown` only when
  separate query membership or a documented reproducible reconstruction establishes it.
  Search vocabulary does not determine which research question or concept a paper
  actually addresses.

Validate the merged structure, record counts, identifiers, missing batches and evidence
levels before using the output for screening, coding or synthesis. Agent agreement is a
diagnostic; it is not evidence that both interpretations are correct.

### 5.2 Relevance, quality and visibility are separate

Topical fit determines topical relevance; overall eligibility additionally follows the
declared time, language, publication-form and other protocol criteria. Methodological quality,
where the review appraises it, requires declared design-appropriate criteria. Citation
counts, outlet rankings and index coverage measure visibility or prestige and are
age- and coverage-dependent; they establish neither topical fit nor study quality.

If visibility signals prioritize reading or theoretical sampling, state that limited
purpose and compare like publication years. Missing ratings mean "not covered by this
list", not low quality. Exclude a source as unreliable only on case-specific integrity
evidence, not because it is open access, unfamiliar, lightly cited or lacks a DOI.
Operational age normalization, rating vintages and core-ranking rules belong in the
database-run skill and the project's versioned selection policy.

## 6. Canonical definitional sources (cite originals, not only textbooks)

- AI (business/IS): Kaplan & Haenlein 2019, Business Horizons 62(1), 15–25,
  10.1016/j.bushor.2018.08.004 (also the root of many IS definitions, e.g. Mikalef &
  Gupta). Alternative: Russell & Norvig 2021 (4th ed.).
- Machine learning: Jordan & Mitchell 2015, Science 349(6245), 255–260,
  10.1126/science.aaa8415. Alternative: Mitchell 1997.
- Deep learning: LeCun, Bengio & Hinton 2015, Nature 521(7553), 436–444,
  10.1038/nature14539. Alternative: Goodfellow et al. 2016 (free online).
- Risk & risk management: ISO 31000:2018 ("effect of uncertainty on objectives";
  coordinated activities to direct and control; treatment options avoid / mitigate /
  transfer-share / accept). Domain frameworks (e.g., NIST AI RMF) layer on top —
  paraphrase their definitions unless the exact wording was verified.
- Local-language textbooks: acceptable as secondary co-citations; offer the student the
  option to drop them (also removes edition-verification chores).

## 7. Placeholder-filling patterns that worked

- "[Beispiele einfügen]" for incidents/cases → 3–5 verified, dated, high-recognition
  real cases with primary or reputable secondary sources; one clause each.
- "[Quelle]" behind a statistic → find a current named survey (publisher, year, n,
  URL); adjust the number to the source. If none exists, soften the claim.
- "[Definition X]" → canonical source (§6), quoted only if wording verified, else
  paraphrased with attribution + note to restore quote after PDF check.
