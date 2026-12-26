---
schema_version: '0.1'
id: PH-NUC-9001
slug: explosive-yield-of-the-trinity-nuclear-test-1945
title: Explosive yield of the Trinity nuclear test, 1945
type: topic
domain: PH
subdomain: NUC
status: working
summary: Trinity, on July 16, 1945, was the first nuclear explosion. The U.S. Department of Energy's history
  gives its yield as 21 kilotons of TNT. A 2021 paper that analysed debris from the test arrived at 24.8
  ± 2 kilotons. Both figures are given here, because the newer one is a single assessment and the older
  one is still on the government's page.
claims:
  - id: c1
    statement: The Trinity test, fired on July 16, 1945, was the first nuclear explosion.
    credibility: 2
    evidence:
      - source: src-61f07e8739
        excerpt: The world had never seen a nuclear explosion before, and estimates varied widely on how
          much energy would be released.
        where: Main text
      - source: src-61f07e8739
        excerpt: At precisely 5:30 a.m. on Monday, July 16, 1945, the nuclear age began.
        where: Main text
      - source: src-4b440390b3
        excerpt: The Trinity nuclear test was fired on July 16, 1945.
        where: Section I, Introduction
  - id: c2
    statement: The Department of Energy's history of the Manhattan Project gives the yield as 21 kilotons,
      or 21,000 tons, of TNT.
    credibility: 2
    evidence:
      - source: src-61f07e8739
        excerpt: The actual result as it was finally calculated -- 21,000 tons (21 kilotons) -- was more
          than twice what Fermi had estimated with this experiment
        where: Main text
  - id: c3
    statement: A paper published in 2021 put the yield at 24.8 ± 2 kilotons of TNT and called that substantially
      higher than the Department of Energy's 21.
    credibility: 2
    evidence:
      - source: src-6eda5234f8
        excerpt: The resulting data were assessed using advanced simulation tools to afford a final yield
          determination of 24.8 ± 2 kt TNT equivalent, substantially higher than the previous U.S. Department
          of Energy released value of 21 kt.
        where: Abstract
  - id: c4
    statement: The 2021 assessment dissolved and analysed thirteen samples of trinitite and assessed the
      data with simulation tools.
    credibility: 2
    evidence:
      - source: src-6eda5234f8
        excerpt: Thirteen trinitite samples were dissolved and analyzed using a combination of traditional
          decay counting methods and the mass spectrometry techniques. The resulting data were assessed
          using advanced simulation tools
        where: Abstract
  - id: c5
    statement: The 2021 team's manuscript says its range overlaps the Department of Energy's 21 kilotons
      once that figure is given an uncertainty of 10 percent, a value the team assigned itself.
    credibility: 3
    evidence:
      - source: src-4b440390b3
        excerpt: This new assessment's uncertainty overlaps with the previous DOE value of 21 ± 2 kt,
          where we assigned a conservative 10% relative uncertainty on its value of 21 kt.
        where: Section IV, Conclusion
  - id: c6
    statement: The manuscript says that official Department of Energy publications cite no source for
      their yield, and that internal communications suggest it was the work of Charles I. Browne in 1963.
    credibility: 3
    evidence:
      - source: src-4b440390b3
        excerpt: The source of the accepted DOE yield is not cited in the official DOE publications. However,
          recently discovered internal communications suggest that the updated yield was the work of Charles
          I. Browne, leader of the Radiochemistry Group in 1963.
        where: Section IV, Conclusion
  - id: c7
    statement: A 2016 study measured molybdenum isotopes in five samples of glassy debris from the test,
      and such measurements were used for new estimates of its yield.
    credibility: 2
    evidence:
      - source: src-259c5d1811
        excerpt: The isotopic composition of molybdenum in five samples of glassy debris from the 1945
          Trinity nuclear test has been measured.
        where: Abstract
      - source: src-259c5d1811
        excerpt: these measurements of extinct fission products allow for new estimates of the efficiency
          and yield of the historic Trinity test.
        where: Abstract
  - id: c8
    statement: The 2021 manuscript reports that the yield from the 2016 study was in good agreement with
      the official Department of Energy yield.
    credibility: 3
    evidence:
      - source: src-4b440390b3
        excerpt: the corresponding yield (Equation 4) was compared to the official DOE Trinity yield.
          Good agreement was observed, and is updated below.
        where: Section III, Extinct Radionuclides
hypotheses:
  - id: h1
    statement: Reference works will move from 21 kilotons to a figure near 25 kilotons over the next few
      years.
    basis:
      - c2
      - c3
      - c8
    would_change_if: The Department of Energy repeats 21 kilotons with evidence for it, or another study
      of the debris agrees with 21, as the manuscript says the 2016 one did.
open_questions:
  - What figure did the 2016 study give? Its abstract has none, and the full paper was not read for this
    entry.
  - Has the Department of Energy taken up the 2021 figure anywhere?
links: []
version: 1
last_verified: null
provenance:
  collector:
    provider: claude
    model: claude-code-session
    prompt: collector@v1
    run: rehearsal-2026-12-26-draft-3
    ran_on: local
  created_at: '2026-12-26T01:03:43Z'
  task: sample 1, made outside GitHub
verification:
  checker:
    provider: claude
    model: claude-code-separate-session
    prompt: verifier@v1
    run: rehearsal-2026-12-26-check-3
    ran_on: local
  checked_at: '2026-12-26T01:05:50Z'
  round: 3
  result: pass
  content_hash: 42dcdb31ab964626be8a1bdf61d217816f4196f9366cee7242506c0624765872
  claims:
    - id: c1
      verdict: pass
      quote: The world had never seen a nuclear explosion before, and estimates varied widely on how much
        energy would be released.
      reason: The page says no nuclear explosion had been seen before Trinity, and separately that "At
        precisely 5:30 a.m. on Monday, July 16, 1945, the nuclear age began." The Los Alamos manuscript
        confirms the date. Los Alamos is a Department of Energy laboratory, so the two sources are not
        separate work. (The checker opened this page itself; the script could not read it.)
      fix: null
    - id: c2
      verdict: pass
      quote: The actual result as it was finally calculated -- 21,000 tons (21 kilotons) -- was more than
        twice what Fermi had estimated
      reason: The page gives both forms of the figure. The TNT unit comes from the sentence on Fermi's
        estimate ("10,000 tons of TNT") that this one is compared with. The page gives no uncertainty,
        and the claim doesn't invent one. (The checker opened this page itself; the script could not read
        it.)
      fix: null
    - id: c3
      verdict: pass
      quote: of 24.8 ± 2 kt TNT equivalent, substantially higher than the previous U.S. Department of
        Energy released value of 21 kt.
      reason: The abstract on the publisher's page has the number, the uncertainty, the unit and the words
        "substantially higher". The page gives the publication date as December 1, 2021. (The checker
        opened this page itself; the script could not read it.)
      fix: null
    - id: c4
      verdict: pass
      quote: Thirteen trinitite samples were dissolved and analyzed using a combination of traditional
        decay counting methods
      reason: The sample count and the dissolving and analysis match. The next sentence of the abstract
        says the data "were assessed using advanced simulation tools". (The checker opened this page itself;
        the script could not read it.)
      fix: null
    - id: c5
      verdict: pass
      quote: This new assessment's uncertainty overlaps with the previous DOE value of 21 ± 2 kt, where
        we assigned a conservative 10% relative uncertainty on its value of 21 kt.
      reason: 'The manuscript says this directly, and the claim makes clear that the 10 percent is the
        team''s own choice. The ranges do overlap: 22.8 to 26.8 against 19 to 23. (The checker opened
        this page itself; the script could not read it.)'
      fix: null
    - id: c6
      verdict: pass
      quote: The source of the accepted DOE yield is not cited in the official DOE publications. However,
        recently discovered internal communications suggest that the updated yield was the work of Charles
        I. Browne, leader of the Radiochemistry Group in 1963.
      reason: Both halves are in the manuscript, and the claim keeps its cautious word "suggest". The
        year fits the reference list, which dates Browne's memorandum to 1963. (The checker opened this
        page itself; the script could not read it.)
      fix: null
    - id: c7
      verdict: pass
      quote: Together with a determination of the amount of plutonium in the debris, these measurements
        of extinct fission products allow for new estimates of the efficiency and yield of the historic
        Trinity test.
      reason: The abstract also says molybdenum was measured "in five samples of glassy debris". It says
        the measurements "allow for" new estimates; the paper's title ("Determination of the yield") and
        the 2021 manuscript show that a yield was in fact worked out. The draft's excerpt leaves out that
        a plutonium measurement was needed too, but the claim doesn't say molybdenum was enough by itself.
        (The checker opened this page itself; the script could not read it.)
      fix: null
    - id: c8
      verdict: pass
      quote: As a validation of the hypothesis, the plutonium efficiency was calculated using Equation
        3 and the corresponding yield (Equation 4) was compared to the official DOE Trinity yield. Good
        agreement was observed, and is updated below.
      reason: The passage is about the July 2016 paper by Hanson and others, and the claim credits the
        statement to the manuscript, as it should. The two papers share authors, so this is the team describing
        its own earlier work. (The checker opened this page itself; the script could not read it.)
      fix: null
  summary: 'All eight claims match their sources, and all four sources opened; for the two journal papers
    only the abstracts were read. Nothing in the entry''s text goes beyond its claims, and the prediction
    is kept apart as a hypothesis. Steve may want to look at one thing the entry leaves out: the manuscript
    says Browne''s 1963 figure is probably less certain than the 10 percent the authors gave it, and that
    the 2016 study was mainly testing a chemistry idea, so its agreement with 21 kilotons is weaker evidence
    than it may look.'
disputes: []
---

## Two figures for one explosion

The first nuclear explosion, a test called Trinity, was fired on July 16, 1945 (c1). How large it was is still being refined.

The Department of Energy's own history says 21 kilotons, meaning the energy of 21,000 tons of the explosive TNT (c2). A 2021 paper says 24.8 ± 2 kilotons and calls that substantially higher (c3).

## Where the figures come from

The 2021 team dissolved thirteen samples of trinitite, which is debris from the explosion, and assessed what they measured with simulations (c4).

The older figure is harder to trace. The 2021 team's manuscript says that the official publications don't cite a source for it. Internal memos suggest that it goes back to a reassessment by Charles Browne in 1963 (c6).

## How sure is the newer one?

The two ranges overlap once the older figure is given an uncertainty of 10 percent, which the 2021 authors chose themselves (c5).

An earlier study, from 2016, measured molybdenum in five samples of the debris and used it for new estimates of the yield (c7). According to the 2021 manuscript, that study agreed well with the official figure (c8).
