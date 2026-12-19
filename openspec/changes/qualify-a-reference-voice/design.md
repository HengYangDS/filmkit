## Context

Decision 8 of the draft `let-narration-converge` asks for a reference voice to be qualified on the film's own thoughts before the film narrates with it. The procedure exists, by hand: `build/evidence/let-narration-converge/voice-v3/` in the films session (`run.sh`, `report.md`, 18 November 2026) copied a film, replaced its cast's reference, emptied its retakes, narrated the English edition once and ran `select`, `fit` and the engine's judgment. Its findings, with the films' released English reference against another on the same supply: 33 of 46 first takes under 18.0 dB against none; 43 of 46 first takes passing every other line with the other reference; its speech 4.3 % longer. The draft's measurements put the gain of choosing among six takes of each thought for length at about 3 points (4.1 % to 0.9 %), against whole decibels of clarity for a reference.

On 22 November 2026 the owner's ear rejected two voices that the clarity number (cepstral peak prominence, `soundtrack.clarity`) had ranked first, once in each language, and asked for pitch and pace beside clarity whenever a voice is put to the ear (the films session's notes of that day). The draft's proposal names decision 3 (the selection over the whole edition) before decision 8 as the next slice; the plan of 18 December 2026 orders C1 (decision 8) first.

The engine at `80b19e9a`: `filmkit.narration.narrate` narrates an edition from its cast; `selection.select` selects its recordings; `filmkit.soundtrack.fit` counts the runtime under the script's pause policy (`asked`); `filmkit.narration.judge` judges every thought by every line the film holds for a take and names a thought for the ear (`judgment.ear`); the `reference` edit binds a recording from the record of its voice (`references.bind`), releasing every retake when the digest, the transcript or the treatment changes.

Before the new module, `tool-survey` (19 December 2026) listed the deployed Skills, the Skills library and the installed tools; none narrates an edition with this engine's steps and lines, so the module composes those steps (decision 2) and adds no tool.

The verb carries `filmkit.graph.cli` past the repository's 500 effective lines a file. The narration's verbs and the delivery's move unchanged into `filmkit.graph.verbs`, one module for each owner; the command's surface, `filmkit.graph.cli:main`, stays.

## Goals / Non-Goals

**Goals:**

- One command says what an edition's lines would say of a candidate reference, from the engine's own steps, before any edition is narrated from it.
- A reference enters a cast only with its qualification, and the cast keeps what it gave.

**Non-Goals:**

- Choosing a voice. The record gives the ear its measures; the owner decides.
- A new threshold, or a line the film does not declare.
- The selection over the whole edition (draft decision 3), and any fit by choosing takes.

## Decisions

1. **The qualification narrates every thought of the edition once.**
   - **Rests on:** the draft's measurements of first takes were of whole editions; the speech's seconds and the assembly's count are an edition's, so a panel of some thoughts leaves them uncounted.
   - **Considered:** (a) a declared panel of thoughts, cheaper but without the edition's seconds; (b) every thought, at the seeds the cast states, with no retake.
   - **Chosen because:** (b) reads every thought's clarity and the edition's pace, and needs no declaration. It costs one narration of the edition: about 197 s for 520 s of speech in the 18 November measurement.
   - **Applies to:** `filmkit qualify`, heavy work under the host's admission.
   - **Reopened when:** a film's edition is too long to narrate whole before a choice of voice.
2. **It runs the engine's own steps as one child process in a copy outside the film.**
   - **Rests on:** narration, selection, fit and judgment read the film's root and write below it; the engine holds the film's root and declaration process-wide (`repository.ROOT`, `film.FILM`), and replacing them inside a process is the defect class fixed on 19 December (`close-scan-open-items`, decision 3).
   - **Considered:** (a) narrating in the film into other places, which would change where every step reads and writes; (b) switching the root in-process; (c) a copy of the film's sources in a temporary folder outside it, with the film's tool cache linked into it, and one child process with `FILMKIT_ROOT` naming the copy.
   - **Chosen because:** (c) runs the same code the film's build runs and writes nothing of the film but the record. The child binds the candidate into the copy's cast with `references.bind`, which validates the record and its derivation as the edit does and releases every retake, then narrates every thought (`narrate.narrate`, which a copy needs since the copy's plan holds no record of a check), judges (`judge.judged`) and asks the assembly's count as the convergence asks it (`fitting.read`). The copy leaves out the film's `build/` and every `.git/`, `.venv/` and `node_modules/`, as the films' own ignore files do. The child's lines go to standard error, so that the command prints its one line.
   - **Applies to:** `filmkit.narration.qualification`.
   - **Reopened when:** a step writes into the tool cache something the film's own build would not.
3. **A reference qualifies where no first take reads under a clarity line the film declares.**
   - **Rests on:** the draft's Non-Goals: a search over seeds for what a seed cannot give is not done, and clarity that the reference lacks is the reference's to give. Its decision 1: the other lines are settled by candidates. Its decision 8 rests on the share of first takes under the clarity line. An edition lasts as long as its narration (`fitting`): no count falls short of a runtime, and a count is refused only by a take's own fault, such as a pause over its limit, which another seed settles.
   - **Considered:** (a) every line on every first take, which would refuse a reference for one abrupt ending a second seed settles; (b) a share of first takes accepted, a new threshold; (c) the clarity line and the count of the narration, which the first draft of this Change chose before its review found that the count can refuse only for a take's fault; (d) the clarity line alone, read on every first take whatever its other lines say, since a take that also ends abruptly is under the line all the same.
   - **Chosen because:** (d) uses only a line the film already declares and the one thing a seed cannot give. The share of first takes accepted, each line that refused one, each take's clarity, the seconds of the first takes and the count are stated beside the verdict. The verdict refuses only by a line the film declares, which the owner sets: the films declare no line for a single thought (`ethos-film`'s D-79), so none of their references is refused by it.
   - **Applies to:** the record's `verdict`, `reasons` and `under_the_line` (`judgment.under_its_line`, which `judgment.for_the_ear` also reads).
   - **Reopened when:** a film declares a runtime it must meet, or a line for a reference.
4. **The record states the narration's pitch beside its clarity.**
   - **Rests on:** the owner's ear of 22 November 2026, which ranked two voices against the clarity number, and the films session's rule since then that a voice put to the ear carries its pitch and pace.
   - **Considered:** the clarity alone; clarity, pitch and the speech's seconds.
   - **Chosen because:** the seconds of the first takes are the pace the edition gets, and the pitch is what the ear compares. The pitch is measured as the review measures a chapter's (`measurement.pitch_summary` over `pitch_starts` windows: the median F0 and the span between its 10th and 90th percentiles in semitones), so that the two readings compare. Neither decides the verdict.
   - **Applies to:** the record's `pitch` and `speech_seconds`.
   - **Reopened when:** the owner asks for another measure.
5. **The `reference` edit binds only a qualified recording, and writes its summary into the cast.**
   - **Rests on:** the binding is where a reference enters a film; a cast is the one tracked carrier of its reference.
   - **Considered:** (a) the qualification as local evidence only; (b) the whole record tracked beside the cast; (c) the edit refusing a recording without a qualifying record of its SHA-256 for the edition, and writing the record's summary (the recording's SHA-256, the engine version, the counts, the clarity's lowest and median, the speech's and the runtime's seconds, the pitch and the record's SHA-256) into the cast as `reference_qualification`.
   - **Chosen because:** (c) keeps the order (qualify, hear, bind) in the engine and keeps in the film the facts a clean clone needs, without a second tracked file. The summary is written only by the engine from the record.
   - **Applies to:** `script_edits._edition`, `qualification.bound`, `declared_sources.cast_loaded` (the key is read as the cast's binding of its reference, so the source check is stale when it changes).
   - **Reopened when:** a film binds a reference that the engine cannot narrate, such as a recording from another model.
6. **The check holds a cast's qualification to its reference, and names an edition without one.**
   - **Rests on:** the films' references were chosen by the owner's ear before this release; refusing them would stop every film's check until each edition is narrated again.
   - **Considered:** (a) refusing a cast with no qualification; (b) refusing only a qualification of another recording than the cast's, and naming an edition with none as not judged in the passing line.
   - **Chosen because:** (b) holds every qualification that stands, keeps the gap visible in every pass, and needs no film to narrate before it adopts this release.
   - **Applies to:** `references.check`, `check.asked` (`not_read`).
   - **Reopened when:** every edition of the films holds a qualification; a cast without one is then refused.
7. **Decision 8 of the draft comes before its decision 3.**
   - **Rests on:** the selection's open question was measured on a voice the owner has since rejected (22 November); a selection fitted to a reference that does not qualify fits the wrong voice.
   - **Considered:** the draft's own order; the plan's order.
   - **Chosen because:** the qualification moves the largest cause of repeated narration, the reference, to the cheapest point, and the selection then works on a qualified reference.
   - **Applies to:** the draft's Next action, updated by this Change.
   - **Reopened when:** not applicable.

## Risks / Trade-offs

- A qualification narrates a whole edition: minutes of the speech model per candidate. → It is heavy work in a host ticket, run once for each candidate the owner may hear.
- The copy uses the film's tool cache. → It is linked, not copied; the narration writes its takes below the copy's own `build/`.
- A reference qualified on one engine version may narrate otherwise on a later one. → The summary states the engine version; the check does not refuse a qualification of an earlier version.
- The verdict reads no pitch and no length. → The ear decides; the record gives it the measures.
- A first take's clarity varies by seed, so a reference may fail on one take that another seed would clear. → The draft's evidence is that a reference the owner chose clears the line on every first take; a film that finds otherwise lowers or withdraws its line, which is its own to set.

## Migration Plan

A film that binds a new reference runs `filmkit qualify --edition CODE --record FILE --recording FILE` in a host ticket, hears the candidate, then binds it with the `reference` edit as before. A film that binds no reference changes nothing; its check names each edition without a qualification as not judged.

## Review

The independent review of 19 December 2026 found that the count could not refuse a narration for its length, so that the verdict's second condition refused a reference only for a take's fault; that a take under the line escaped the verdict when another line also refused it; that a film with no clarity floor crashed the record; that the child read the count with fewer of its owner's refusals than `fitting.read` holds; that the copy left out its folders only at the root; that the child's lines reached the command's standard output; and that the tool cache's place and the pitch's window were kept beside their owners. Decisions 2 to 4 and the code now answer each, with a test of each branch; `child` itself is tested by the real qualification of task 4.2.

## Open Questions

- Whether the qualification should also run the convergence's first round, so that the share settled by candidates is known before a voice is chosen. Not measured.
