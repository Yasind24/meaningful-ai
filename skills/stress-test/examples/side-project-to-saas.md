# Example run: stress-test

**Prompt**

> /stress-test I want to turn my weekend resume tool into a paid SaaS at $9 a month. Job seekers are desperate, and AI makes it cheap to run.

**Output (abridged)**

🎯 **Core assumption:** that desperate job seekers will pay a subscription. Most job searches last weeks, not years, so the customer churns by design the moment the tool works.

🔴 **Failure modes**
1. **Churn by success** (High): every hired user cancels. Lifetime value is one to three months.
2. **Free substitutes** (High): general chat assistants already write resumes at no extra cost.
3. **Trust gap** (Medium): users paste their career history into an unknown site. One data scare ends it.

🕳️ **Blind spots:** recruiters and career coaches, who buy repeatedly, are not in the plan. Nor is what happens when the free tier of a large assistant adds the same feature.

⚡ **Steelman attack:** "You are selling a one-time job as a subscription to people with the least money, against free tools from companies with the most."

🩺 **Verdict: Fragile.**

Follow-up with `scripts/fix_it.py` switches to repair mode, for example: 🔴 churn by success → 🛠️ price per search, not per month → ✅ test whether 20 users pay $19 once.
