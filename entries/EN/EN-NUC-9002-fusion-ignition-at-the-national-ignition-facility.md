---
schema_version: '0.1'
id: EN-NUC-9002
slug: fusion-ignition-at-the-national-ignition-facility
title: Fusion ignition at the National Ignition Facility
type: topic
domain: EN
subdomain: NUC
status: working
summary: 'On December 5, 2022, the National Ignition Facility in California got more fusion energy out
  of a small target than its lasers put into it: about 3.1 megajoules from 2.05. Some later shots went
  higher, up to 8.6 megajoules in April 2025. None of this counts the far larger amount of energy the
  facility itself uses.'
claims:
  - id: c1
    statement: On December 5, 2022, an experiment at the National Ignition Facility reached a target gain
      of 1.5.
    credibility: 2
    evidence:
      - source: src-a349e005dd
        excerpt: On December 5, 2022, an indirect drive fusion implosion on the National Ignition Facility
          (NIF) achieved a target gain G_{target} of 1.5.
        where: Abstract
  - id: c2
    statement: In that experiment 2.05 megajoules of laser light produced 3.1 megajoules of fusion energy
      according to the paper, and 3.15 megajoules according to the laboratory's website.
    credibility: 2
    evidence:
      - source: src-a349e005dd
        excerpt: 2.05 MJ of 351 nm laser light produced 3.1 MJ of total fusion yield
        where: Abstract
      - source: src-2329b38e25
        excerpt: producing 3.15 megajoules (MJ) of fusion energy output from 2.05 MJ of laser energy delivered
          to the target.
        where: Main text
  - id: c3
    statement: The team describes the result as the first laboratory demonstration of a target gain above
      1, which they call scientific breakeven.
    credibility: 2
    evidence:
      - source: src-a349e005dd
        excerpt: This is the first laboratory demonstration of exceeding "scientific breakeven" (or G_{target}>1)
        where: Abstract
  - id: c4
    statement: The facility typically uses about 100 times more energy than its lasers deliver to the
      target, so a target gain above 1 is not a net energy gain in practice.
    credibility: 2
    evidence:
      - source: src-fc1ea07a23
        excerpt: because the energy consumed by the NIF laser facility is typically 100 times larger
        where: Main text
      - source: src-fc1ea07a23
        excerpt: does not imply net energy gain from a practical fusion energy perspective
        where: Main text
  - id: c5
    statement: On April 7, 2025, the facility set a new record of 8.6 ± 0.45 megajoules from 2.08 megajoules
      of laser energy, a target gain of 4.13.
    credibility: 2
    evidence:
      - source: src-2329b38e25
        excerpt: NIF achieved a yield of 8.6 MJ with a measurement uncertainty of +/- 0.45 MJ. NIF’s lasers
          delivered 2.08 MJ of energy to the target in a 456-terawatt peak power pulse, producing a target
          gain of 4.13.
        where: Entry for April 7, 2025
  - id: c6
    statement: The laboratory reports that ignition was reached for the 12th time on October 18, 2026,
      with a yield of 2.2 ± 0.1 megajoules.
    credibility: 2
    evidence:
      - source: src-2329b38e25
        excerpt: 'October 18, 2026: For the 12th time, an experiment at NIF achieved ignition. The yield
          was measured at 2.2 MJ, with a measurement uncertainty of +/- 0.1 MJ'
        where: Entry for October 18, 2026
hypotheses: []
open_questions:
  - Is 8.6 megajoules still the record?
  - How much energy did the whole facility use for the December 2022 shot? The sources give only a typical
    ratio.
links: []
version: 1
last_verified: null
provenance:
  collector:
    provider: claude
    model: claude-code-session
    prompt: collector@v1
    run: rehearsal-2026-12-26-draft-2
    ran_on: local
  created_at: '2026-12-26T00:58:22Z'
  task: sample 2, made outside GitHub
verification:
  checker:
    provider: claude
    model: claude-code-separate-session
    prompt: verifier@v1
    run: rehearsal-2026-12-26-check-2
    ran_on: local
  checked_at: '2026-12-26T01:03:41Z'
  round: 2
  result: pass
  content_hash: 8f1f90923c4c5d8230754ac1135fea1c1861479e704703794ea04c52884e778b
  claims:
    - id: c1
      verdict: pass
      quote: On December 5, 2022, an indirect drive fusion implosion on the National Ignition Facility
        (NIF) achieved a target gain G_{target} of 1.5.
      reason: Date, place and number match the abstract. (The checker opened this page itself; the script
        could not read it.)
      fix: null
    - id: c2
      verdict: pass
      quote: where 2.05 MJ of 351 nm laser light produced 3.1 MJ of total fusion yield
      reason: The paper's abstract says 3.1. The laboratory's page says 'producing 3.15 megajoules (MJ)
        of fusion energy output from 2.05 MJ of laser energy delivered to the target.' The claim gives
        both and says whose each is. (The checker opened this page itself; the script could not read it.)
      fix: null
    - id: c3
      verdict: pass
      quote: This is the first laboratory demonstration of exceeding "scientific breakeven" (or G_{target}>1)
      reason: The claim credits both the 'first' and the term to the team, as the abstract does. (The
        checker opened this page itself; the script could not read it.)
      fix: null
    - id: c4
      verdict: pass
      quote: does not imply net energy gain from a practical fusion energy perspective," they said, "because
        the energy consumed by the NIF laser facility is typically 100 times larger" than the laser energy
        delivered to the target.
      reason: The full sentence compares the facility's energy use with the laser energy delivered to
        the target, just as the claim does. It keeps 'typically'. The page is quoting the researchers
        themselves. (The checker opened this page itself; the script could not read it.)
      fix: null
    - id: c5
      verdict: pass
      quote: 'April 7, 2025: The eighth ignition experiment set new records for both energy yield and
        target gain. NIF achieved a yield of 8.6 MJ with a measurement uncertainty of +/- 0.45 MJ. NIF’s
        lasers delivered 2.08 MJ of energy to the target in a 456-terawatt peak power pulse, producing
        a target gain of 4.13.'
      reason: Date, yield, uncertainty, laser energy, gain and 'record' all match, and 8.6 divided by
        2.08 is 4.13. It is the laboratory's own report. (The checker opened this page itself; the script
        could not read it.)
      fix: null
    - id: c6
      verdict: pass
      quote: 'October 18, 2026: For the 12th time, an experiment at NIF achieved ignition. The yield was
        measured at 2.2 MJ, with a measurement uncertainty of +/- 0.1 MJ, for a target gain of greater
        than 1.'
      reason: Date, count, yield and uncertainty match, and the claim says that it is the laboratory's
        report. It is the last entry on the page's list. (The checker opened this page itself; the script
        could not read it.)
      fix: null
  summary: 'All six claims match their sources, numbers and uncertainties included, and the text around
    them stays within what they say. The summary''s ''some later shots went higher'' has a claim only
    for April 2025, but the laboratory''s shot list bears it out: several shots passed 3.15 megajoules
    and 8.6 is still the highest listed. The later yields rest on the laboratory''s own page alone, so
    Steve may want to add a published paper for the 8.6 megajoule shot when there is one.'
disputes: []
---

## What happened

The National Ignition Facility aims powerful lasers at a small target to make hydrogen fuse. On December 5, 2022, the target gave back 1.5 times the laser energy that reached it (c1). The lasers delivered 2.05 megajoules, and the shot gave about 3.1 (c2). The team calls it the first laboratory demonstration of a target gain above 1 (c3).

## What "gain" leaves out

Target gain compares the fusion energy with the laser energy that hits the target, and nothing else. The facility typically uses about 100 times more energy than that to fire (c4). So a gain above 1 is a physics result and not a power plant.

## Since then

- **April 7, 2025:** 8.6 ± 0.45 megajoules from 2.08, a gain of 4.13 and the record at the time (c5).
- **October 18, 2026:** the twelfth shot to reach ignition gave 2.2 ± 0.1 megajoules (c6).

The two official accounts differ slightly on the first shot: the paper says 3.1 megajoules and the laboratory's website says 3.15 (c2).
