---
schema_version: '0.1'
id: CS-SYS-9003
slug: ai-coding-tools-and-experienced-developers-a-2025-randomized-trial
title: 'AI coding tools and experienced developers: a 2025 randomized trial'
type: study
domain: CS
subdomain: SYS
status: working
summary: The research group METR ran a randomized trial with 16 experienced open-source developers, 246
  real tasks and the AI tools of early 2025. Tasks took 19 percent longer when AI tools were allowed,
  although the developers believed the tools had made them faster. A follow-up published in February 2026
  points the other way, and METR calls that newer data unreliable.
claims:
  - id: c1
    statement: Sixteen developers with moderate AI experience completed 246 tasks in mature projects on
      which they had five years of prior experience on average.
    credibility: 3
    evidence:
      - source: src-e0859c3d41
        excerpt: 16 developers with moderate AI experience complete 246 tasks in mature projects on which
          they have an average of 5 years of prior experience.
        where: Abstract
  - id: c2
    statement: 'Each task was assigned at random to allow or disallow AI tools: 136 were done with AI
      allowed and 110 without.'
    credibility: 3
    evidence:
      - source: src-e0859c3d41
        excerpt: Each task is randomly assigned to allow or disallow usage of early-2025 AI tools.
        where: Abstract
      - source: src-e0859c3d41
        excerpt: Developers complete 136 issues with AI-allowed and 110 issues with AI-disallowed.
        where: Section 3
  - id: c3
    statement: Tasks took 19 percent longer when AI was allowed, with a confidence interval from 2 to
      39 percent longer.
    credibility: 3
    evidence:
      - source: src-e0859c3d41
        excerpt: we find that allowing AI actually increases completion time by 19%
        where: Abstract
      - source: src-e47ecbbcc0
        excerpt: Our early 2025 study found the use of AI causes tasks to take 19% longer, with a confidence
          interval between +2% and +39%.
        where: Main text
  - id: c4
    statement: The developers forecast that AI would cut their time by 24 percent, and after the study
      they estimated that it had cut it by 20 percent.
    credibility: 3
    evidence:
      - source: src-e0859c3d41
        excerpt: developers forecast that allowing AI will reduce completion time by 24%. After completing
          the study, developers estimate that allowing AI reduced completion time by 20%.
        where: Abstract
  - id: c5
    statement: The authors say their results do not imply that current AI systems are of no use in many
      realistic settings.
    credibility: 3
    evidence:
      - source: src-e0859c3d41
        excerpt: these results do not imply that current AI systems are not useful in many realistic,
          economically relevant settings.
        where: Section 1, Introduction
  - id: c6
    statement: METR's February 2026 follow-up estimates a change in task time of -18 percent (interval
      -38 to +9) for the developers from the first study who took part again, and -4 percent (interval
      -15 to +9) for newly recruited ones.
    credibility: 3
    evidence:
      - source: src-e47ecbbcc0
        excerpt: we now estimate a speedup of -18% with a confidence interval between -38% and +9%. Among
          newly-recruited developers the estimated speedup is -4%, with a confidence interval between
          -15% and +9%.
        where: Main text
  - id: c7
    statement: METR calls the follow-up data an unreliable signal and believes it likely that developers
      gain more speed from AI in early 2026 than its early 2025 estimate showed.
    credibility: 3
    evidence:
      - source: src-e47ecbbcc0
        excerpt: we believe that the data from our new experiment gives us an unreliable signal of the
          current productivity effect of AI tools.
        where: Main text
      - source: src-e47ecbbcc0
        excerpt: we believe it is likely that developers are more sped up from AI tools now — in early
          2026 — compared to our estimates from early 2025.
        where: Main text
  - id: c8
    statement: When AI was allowed, the developers mostly used Cursor Pro with Claude 3.5 or 3.7 Sonnet,
      tools of the February to June 2025 period.
    credibility: 3
    evidence:
      - source: src-e0859c3d41
        excerpt: When AI tools are allowed, developers primarily use Cursor Pro, a popular code editor,
          and Claude 3.5/3.7 Sonnet.
        where: Abstract
      - source: src-e0859c3d41
        excerpt: AI tools at the February–June 2025 frontier
        where: Abstract
hypotheses:
  - id: h1
    statement: How fast developers feel with AI is a poor guide to how fast they are, so studies that
      only ask them will overstate the gain.
    basis:
      - c3
      - c4
    would_change_if: A trial with newer tools found that developers' own estimates match the measured
      times.
open_questions:
  - Has either report been through peer review? This was not looked up.
  - Would the result hold for beginners, or for code the developer has never seen?
links: []
study:
  design: randomized-controlled-trial
  population: 16 experienced open-source developers; 246 tasks in projects they knew well, randomized
    by task
  sample_size: 246
  intervention: AI tools allowed, mostly Cursor Pro with Claude 3.5 or 3.7 Sonnet
  comparator: AI tools not allowed
  duration: null
  outcomes:
    - name: Time to complete a task
      effect: 19 percent longer with AI allowed
      interval: +2 to +39 percent
      p_value: null
      direction: harm
      claim: c3
  registration: null
  peer_review: preprint
  retracted: not-checked
  limitations:
    - Only 16 developers, all experienced and all on projects they knew well
    - Tools from early 2025; later tools may differ
    - Posted as a preprint; no peer-reviewed version was looked for
version: 1
last_verified: null
provenance:
  collector:
    provider: claude
    model: claude-code-session
    prompt: collector@v1
    run: rehearsal-2026-12-26-draft-2
    ran_on: local
  created_at: '2026-12-26T00:58:23Z'
  task: sample 3, made outside GitHub
verification:
  checker:
    provider: claude
    model: claude-code-separate-session
    prompt: verifier@v1
    run: rehearsal-2026-12-26-check-2
    ran_on: local
  checked_at: '2026-12-26T01:03:42Z'
  round: 2
  result: pass
  content_hash: f1f32a09cac2511b2d60a07fe1f22678fab10886f6962770000be6b7b88570e8
  claims:
    - id: c1
      verdict: pass
      quote: 16 developers with moderate AI experience complete 246 tasks in mature projects on which
        they have an average of 5 years of prior experience.
      reason: The abstract says this in full.
      fix: null
    - id: c2
      verdict: pass
      quote: Developers complete 136 issues with AI-allowed and 110 issues with AI-disallowed.
      reason: 'The two counts add up to 246. The abstract gives the random assignment: ''Each task is
        randomly assigned to allow or disallow usage of early-2025 AI tools.'''
      fix: null
    - id: c3
      verdict: pass
      quote: Our early 2025 study found the use of AI causes tasks to take 19% longer, with a confidence
        interval between +2% and +39%.
      reason: METR's 2026 post gives the figure with its interval, and the paper's abstract gives the
        same 19 percent. Both come from the same group and the same trial, so 3. (The checker opened this
        page itself; the script could not read it.)
      fix: null
    - id: c4
      verdict: pass
      quote: Before tasks are randomized, developers forecast that allowing AI will reduce completion
        time by 24%. After study participation, developers estimate that allowing AI reduced completion
        time by 20%.
      reason: Both numbers and their order in time match.
      fix: null
    - id: c5
      verdict: pass
      quote: these results do not imply that current AI systems are not useful in many realistic, economically
        relevant settings.
      reason: The claim says the same thing in other words and leaves out only 'economically relevant',
        which doesn't change the point.
      fix: null
    - id: c6
      verdict: pass
      quote: For the subset of the original developers who participated in the later study, we now estimate
        a speedup of -18% with a confidence interval between -38% and +9%. Among newly-recruited developers
        the estimated speedup is -4%, with a confidence interval between -15% and +9%.
      reason: All six numbers and both groups match. The post calls these a speedup, so the claim's reading
        of a minus sign as less time is right. (The checker opened this page itself; the script could
        not read it.)
      fix: null
    - id: c7
      verdict: pass
      quote: we believe that the data from our new experiment gives us an unreliable signal of the current
        productivity effect of AI tools.
      reason: 'The second half is there too: ''we believe it is likely that developers are more sped up
        from AI tools now — in early 2026 — compared to our estimates from early 2025.'' METR bases that
        belief on conversations with participants, and the claim keeps it as a belief. (The checker opened
        this page itself; the script could not read it.)'
      fix: null
    - id: c8
      verdict: pass
      quote: use AI tools considered state-of-the-art during February–June 2025 (primarily Cursor Pro
        with Claude 3.5/3.7 Sonnet)
      reason: The introduction says this in one phrase, and the abstract agrees.
      fix: null
  summary: 'All eight claims match the paper and METR''s February 2026 post, and the text and study fields
    stay within them. Everything comes from one group, unreviewed, on 16 developers, so 3 is the right
    grade. Steve may want one more line on why METR distrusts the newer data: it says that developers
    who won''t work without AI stayed out, which likely makes the measured speedup too small.'
disputes: []
---

## The question

Do AI tools make experienced programmers faster on code they know well? METR, a research group, tested it with a randomized trial. It was posted as a preprint, so treat it as not yet peer reviewed.

## What they did

Sixteen developers did 246 tasks in projects they had worked on for five years on average (c1). Each task was assigned at random: AI allowed for 136 of them, not allowed for 110 (c2). When AI was allowed, they mostly used the code editor Cursor Pro with Claude 3.5 or 3.7 Sonnet (c8).

## What they found

With AI allowed, tasks took 19 percent longer. The likely range runs from 2 to 39 percent longer (c3). The developers had expected to be 24 percent faster, and afterwards they still thought they had been 20 percent faster (c4).

## How far this reaches

The authors say the result does not mean that AI tools are of no use in other settings (c5). In February 2026, METR published a follow-up. It estimates an 18 percent speedup for those developers from the first study who took part again, and 4 percent for new ones, and both ranges include no effect at all (c6). METR calls the new data an unreliable signal and thinks that developers in early 2026 probably gain more from AI than the first study found (c7).
