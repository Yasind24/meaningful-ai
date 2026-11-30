# Domain-Specific Failure Lenses

Use the relevant lens to sharpen failure mode identification.

## 🏢 Business Strategy
- Is the moat real or assumed? (network effects, switching costs, IP)
- What happens when a well-resourced incumbent copies this?
- Is the TAM real, or is it the "1% of a huge market" fallacy?
- Does unit economics work at scale, or only at current scale?
- What's the dependency on a single channel, partner, or customer?

Common failures: premature scaling, channel concentration, competitive response underestimation, timing misjudgment.

## 🚀 Product / SaaS
- Is the pain point a vitamin or a painkiller?
- Who loses if this product succeeds?
- What does retention actually look like vs. assumed?
- Is differentiation real from the user's perspective, or only the builder's?
- What's the acquisition channel after the launch spike?

Common failures: feature-market mismatch, churn that looks like retention, wrong ICP, monetization timing.

## 🤖 AI / Agentic Systems
- What happens at the failure boundary — when the agent is wrong?
- Is there a silent human-in-the-loop assumption?
- What's the latency/cost curve at production scale vs. demo scale?
- Does the eval measure what matters in production?
- Who owns the data, and what are the compliance implications?

Common failures: demo-to-production gap, eval goodhart, hallucination in high-stakes paths, vendor lock-in.

## 🔄 Organizational / Change Management
- Who has to change their behavior for this to work?
- What's the political cost, and who absorbs it?
- Does the timeline account for the org's actual change velocity?
- What's the fallback if adoption hits 30% of target?

Common failures: adoption theater, sponsor departure, competing priorities, incentive misalignment.

## 💰 Investment / Financial
- What's the payback period under pessimistic assumptions?
- What's the sensitivity to the single most uncertain input variable?
- What are the second-order costs (maintenance, integration, training)?

Common failures: optimism bias in projections, hidden switching costs, underestimated time-to-value.
