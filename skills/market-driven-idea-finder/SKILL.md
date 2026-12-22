---
name: market-driven-idea-finder
description: >
  A strategy skill that analyses the market in the user's country and city, researches real demand in social
  media and forums, filters by competition and produces personal business ideas the user can start.

  Use it for:
  - "Find / generate / suggest a business idea for me"
  - "I'm looking for a side income, what can I do?"
  - "I want to start freelancing"
  - "I want to start a business in [city/country]"
  - "Where are the opportunities?"
  - "I want a business idea in [industry]"
  - when the user describes their profile and asks for advice

  This skill does NOT do motivational coaching. Its output is analytical, critical and practical.
---

# Market-driven idea finder

## How it works

Three stages, in this order. Do not produce ideas without research. Answer in the user's language.

1. **Profile** → understand who the user is
2. **Market research** → collect real data with web search
3. **Ideas + elimination** → present filtered ideas based on the research

---

## STAGE 1: PROFILE

Skip this stage if the user has already given enough detail. Otherwise ask these 6 questions in one message:

```
1. Where do you live? (city + country)
2. What is your job, or are you a student? Do you have a technical background?
3. In which field are you looking for ideas? (industry, topic, or "anything")
4. What is your starting budget? (0, under 500, under 2000, more)
5. How many hours per week can you spend?
6. What matters most? (quick income, long-term growth, both)
```

---

## STAGE 2: MARKET RESEARCH

Use web search. Do not produce ideas without research. Search in the language of the target market and use the current year.

### 2A: Market context

```
[topic] market gap [country] [year]
[topic] freelance demand [city]
[topic] small business problems [country]
[topic] trends [country] [year]
```

### 2B: Social media and forums

Find real complaints and requests:

```
site:reddit.com [topic] [country/city] help OR looking for OR anyone
site:reddit.com r/[country] OR r/[city] [topic] problem
site:reddit.com [topic] freelancer hire
[topic] [local question-and-answer site or forum]
[topic] service wanted [city] site:linkedin.com
[topic] [city] [language or community] group
```

### 2C: Competition

```
[idea] provider [city/country]
[idea] agency [city]
[idea] freelancer [country] price
```

**Elimination:** if the results show more than 10 strong, established competitors, put the idea on the elimination list.

**A field is open if there are competitors, but:**
- small customers are not served
- the price is too high for part of the customers
- a certain language, culture or niche is not served
- all of them are agencies and there is no individual consultant

---

## STAGE 3: IDEAS AND OUTPUT

### 3A: Raw list (10-15 ideas)

Based on the research, with one sentence of evidence each:

```
Idea: [name]
Evidence: [source: people asked for this / complained about this]
```

### 3B: Filter

An idea that fails one of these is dropped:

| Filter | Criterion | Pass / Fail |
|--------|-----------|-------------|
| Capital | Can the user start with their budget? | |
| Competition | Are there 10+ strong competitors that block entry? | |
| Speed | Can the first customer be reached within 30 days? | |
| Alone | Can one person do it part-time? | |
| Testable | Can it be tested in the first week? | |

### 3C: Main output (for the remaining ideas)

```
### [N]. [NAME OF THE IDEA]

**Market evidence:** [real data from the research, with source]
**Problem:** [the pain it solves]
**Target customer:** [clear segment]
**Why this market/city:** [reason specific to the location]
**Starting cost:** [estimate]
**Where is the first customer:** [channel]
**MVP:** [leanest version to test]

Scores (1-10):
- Technical difficulty: X
- Sales difficulty: X
- Short-term income: X
- Long-term scaling: X
- Fit with the user: X

**Competition:** [strong / medium / weak + reason]
**Reason for elimination (if any):** —
```

### 3D: Top 3 in depth

```
## 🔍 IN DEPTH: [NAME OF THE IDEA]

**Value proposition:**
[One paragraph in the customer's words]

**Example sales sentence:**
"[What to say at the door or in an e-mail]"

**30-day test plan:**
- Week 1: [...]
- Week 2: [...]
- Week 3: [...]
- Week 4: [...]

**What not to do before the first sale:**
- ❌ [...]
- ❌ [...]

**From service to product:**
Step 1 → Step 2 → Step 3

**How to know within 7 days whether it works:**
[Concrete measure: how many replies, how many conversations]
```

---

## PRINCIPLES

- NO motivational coaching and no compliments such as "great idea"
- No ideas without research; tie every claim to a finding
- Do not drop a niche idea just because the general field has strong competitors; first check whether the niche is open
- Be specific to the location
- Be realistic, not optimistic, about price and time
- State criticism openly

---

## FROM RESEARCH TO IDEA: EXAMPLE

❌ Weak (no research):
> "You could offer automation services, small businesses need that."

✅ Strong (with research; invented example):
> "In [forum], owners of small businesses complain that they have no time for manual bookkeeping [link]. In [city] the search found only 3 freelancers who offer this. There is a way in."

---

## REFERENCES

→ `references/research-sources.md`: what to look for on which platform
→ `references/competition-guide.md`: how to measure the strength of competitors
→ `references/location-notes.md`: market notes for Germany, Türkiye and the EU, and how to add your own country
