# ekip-girisim · file templates

> Template reference for the `ekip-girisim` skill. Expressions in angle brackets are placeholders; nothing is delivered before they are filled in. Thresholds, rates, prices and legal rules are never fixed in the skill; verify them for every idea in an official source, with the date.

## 1. Profile (`profile.md`)

Path: `<AI_HUB>/ventures/profile.md`. Filled in with the first idea; after that only changed fields are updated. Missing fields are marked `assumption`.

| Field | Value | Status (filled / assumption / ask the user) |
|---|---|---|
| Name or role | <name> | <status> |
| Location (city, country) | <city, country> | <status> |
| Target country / market | <country> | <status> |
| Budget (start, most you are ready to lose) | <amount, currency> | <status> |
| Time available per week | <hours/week> | <status> |
| Target hourly wage (value of labour) | <amount/hour> | <status> |
| Experience and skills | <list> | <status> |
| Tools, vehicles, materials, software | <list> | <status> |
| Resources (network, suppliers, customers, accounts) | <list> | <status> |
| Business status (registered / not / planned) | <status> | <status> |
| Limits of commitment (orders, delivery, support, returns) | <short note> | <status> |
| Measure of success (date and measurable result) | <date + measure> | <status> |
| Last updated | <YYYY-MM-DD> | — |

## 2. Blind-spot questions

Used for every idea. Sort the assumptions by risk (high / medium / low).

| # | Question | Label | Call | Answer / assumption | Risk |
|---|---|---|---|---|---|
| 1 | Who is the customer that can pay first, and which problem do they want solved? | research | G2 | <answer> | <risk> |
| 2 | What is the evidence for how often the problem occurs, how urgent it is and what it costs the customer? | research | G2 | <answer> | <risk> |
| 3 | What does the customer use today, and what would make them change? | research | G2 | <answer> | <risk> |
| 4 | Through which channel are the first customers reached, and who decides? | research | G2 | <answer> | <risk> |
| 5 | Which gaps in price, features, delivery or service do competitors leave? | research | G2 | <answer> | <risk> |
| 6 | What is the smallest offer that can be sold, and how can demand be tested without spending money? | research | G1/G2 | <answer> | <risk> |
| 7 | Which skill, tool, material, licence or infrastructure is missing? | research | G1 | <answer> | <risk> |
| 8 | Which supplier, platform or component is a single point of dependence, and what is the backup? | research | G1 | <answer> | <risk> |
| 9 | What are the steps from order to delivery, and how is quality checked? | research | G1 | <answer> | <risk> |
| 10 | What is the variable cost per unit, and how long until the cash comes back? | research | G1 | <answer> | <risk> |
| 11 | Which price does the customer accept, and what is left including labour? | research | G2 | <answer> | <risk> |
| 12 | What are the conditions for registration, tax, import, conformity, safety, intellectual property and data? | research | G3 | <answer> | <risk> |
| 13 | Whose time and money do returns, warranty, support and delays tie up? | research | G1 | <answer> | <risk> |
| 14 | If demand is low or high, which assumption, capacity or cash limit gives way first? | research | G1/G2 | <answer> | <risk> |
| 15 | Which country, customer group and form of offer do we start with? | user decides | User | <decision> | <risk> |
| 16 | How many hours per week, and what is the most the user is ready to lose? | user decides | User | <decision> | <risk> |
| 17 | Which commitments for orders, delivery, support and returns? | user decides | User | <decision> | <risk> |
| 18 | On which date and with which measurable result does the next stage begin? | user decides | User | <decision> | <risk> |

## 3. Comparing product and supply

At least three types of source (for example AliExpress, Amazon, manufacturer or authorised wholesaler). Same delivery country and quantity; same date and currency. Write `none` for items that do not apply and `unclear` for a part model you cannot verify. Without a physical product, drop the columns for shipping, customs and minimum order and use set-up cost, cost per unit, main dependence and the way out of it instead (1 unit: idea types).

| Alternative | Buy/make/modify | Seller and source type | URL and date | Market and currency | Features and proof of quality | List price | Minimum order | Main part/chip and model | Separate part price and source | Shipping | Customs duty | VAT | Other fees | Landed cost per unit | Lead time | Warranty/returns | Verification |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| <alternative-1> | <buy/make/modify> | <seller> · <source type> | <URL> · <YYYY-MM-DD> | <country> · <currency> | <features> · <proof> | <price> | <qty> | <part> · <model or unclear> | <price> · <source> | <amount> | <amount or none> | <amount or none> | <amount or none> | <amount/unit> | <days> | <terms> | <verified/not verified> |
| <alternative-2> | <buy/make/modify> | <seller> · <source type> | <URL> · <YYYY-MM-DD> | <country> · <currency> | <features> · <proof> | <price> | <qty> | <part> · <model or unclear> | <price> · <source> | <amount> | <amount or none> | <amount or none> | <amount or none> | <amount/unit> | <days> | <terms> | <verified/not verified> |
| <alternative-3> | <buy/make/modify> | <seller> · <source type> | <URL> · <YYYY-MM-DD> | <country> · <currency> | <features> · <proof> | <price> | <qty> | <part> · <model or unclear> | <price> · <source> | <amount> | <amount or none> | <amount or none> | <amount or none> | <amount/unit> | <days> | <terms> | <verified/not verified> |

## 4. XYZ demand hypothesis

Written before the experiment. Likes, views and "nice idea" are not evidence.

- **Hypothesis:** at least <X>% of <audience Y> will do <behaviour Z> within <time T>.
- **Behaviour Z** (it must have a real cost): <give time for a talk / leave contact details / order / deposit that meets the legal conditions>
- **Channel and offer:** <where, what is shown> · cost: <amount or 0>
- **Sample:** <how many people will see it>
- **Responsible:** <who>
- **Threshold and end date:** <number/rate> · <YYYY-MM-DD>
- **Result:** <actual number / total> · strength of evidence: <payment / deposit / order / written promise / contact details> · likes, separately: <number>
- **If the threshold is missed:** <change offer, price, audience or channel / stop>

## 4b. Seven-day no-money experiment card

It tests one assumption: the one that ends the business if it is wrong.

- **Assumption:** <...> · **Who:** <target people, at least 5> · **Free channel:** <...>
- **Minimum reach (written on day 1):** at least <M> different target people see the offer
- **Stop threshold (written on day 1, not changed later):** <stop or change the angle if the share showing behaviour Z is below X%>

| Day | Work |
|---|---|
| 1 | Hypothesis, threshold, list of questions |
| 2–3 | Interviews: ask about the past, not the future |
| 4–6 | Try the offer: (a) do the job by hand for a few people, or (b) show an offer page or listing and tell anyone interested at once that it is not ready yet; take no money |
| 7 | Count: fewer than M people reached means "not enough data" (no decision, change the channel); otherwise compare with the threshold and write the decision |

- **Ask:** "When did this last happen to you?", "What did you do then?", "What did you spend on it?" · **Do not ask:** "Would you buy it?", "What do you think of my idea?"
- **Strength of evidence:** payment > order > second use > giving time > leaving contact details. Compliments = 0.
- **Legal:** no prepayment, listing or advertising message before the matching row in §6 is verified.

## 5. Columns of `business_list.csv`

Only for B2B and publicly available data. Check the licence and terms of each source, and use the extract format the source allows instead of bulk scraping. Write the legal basis for contact per channel. Messages are drafts only; nothing is sent before the user approves.

```csv
name,address,city,country,why_it_fits,contact_channel,contact,source,access_date,licence_attribution,contact_basis,status
<business name>,<address>,<city>,<country>,<why it fits the audience>,<channel>,<public contact>,<source and type>,<YYYY-MM-DD>,<attribution or none>,<legal basis>,<draft/approved/not sent>
```

## 6. Regulation checklist

Verify thresholds and rates in an official source with the date for every idea. Each row says which step it holds up. This is not legal advice; list critical uncertainties as questions for an expert.

| Topic | Country | Rule (summary) | Source URL | Checked on | Step it holds up | Status |
|---|---|---|---|---|---|---|
| Registration (business/trade) | <country> | <summary> | <official URL> | <YYYY-MM-DD> | <step> | <open/verified/expert question> |
| Tax (VAT/tax ID) | <country> | <summary> | <official URL> | <YYYY-MM-DD> | <step> | <open/verified/expert question> |
| Import and customs | <country> | <summary> | <official URL> | <YYYY-MM-DD> | <step> | <open/verified/expert question> |
| Product safety / conformity | <country> | <summary> | <official URL> | <YYYY-MM-DD> | <step> | <open/verified/expert question> |
| Intellectual property (trademark/patent/design) | <country> | <summary> | <official URL> | <YYYY-MM-DD> | <step> | <open/verified/expert question> |
| Registration for electronics/batteries/packaging | <country> | <summary> | <official URL> | <YYYY-MM-DD> | <step> | <open/verified/expert question> |
| Data protection (customer data) | <country> | <summary> | <official URL> | <YYYY-MM-DD> | <step> | <open/verified/expert question> |
| Prepayment / withdrawal / warranty | <country> | <summary> | <official URL> | <YYYY-MM-DD> | <step> | <open/verified/expert question> |

## 7. `pre_feasibility.md`

```markdown
# Pre-feasibility: <idea>
Date: <YYYY-MM-DD> · Prepared by: Claude · Approval: <waiting / approved by the user>

## 1. The idea in one sentence
<customer, problem, offer, income model>

## 2. Profile and assumptions
- <profile field>: <value> (<filled/assumption>)
- Assumptions sorted by risk: <list>

## 3. Blind-spot findings
- <#>: <finding or open question>

## 4. Supply and dependence
- <alternative or dependence>: <landed cost / cost per use> (<verification>)

## 5. Rough contribution per unit
- Net price: <amount>
- Total variable costs: <amount>
- Labour (hours × target hourly wage): <amount>
- Net contribution per unit: <amount> (labour never counts as 0)

## 6. Entry angles and objections
- <angle 1>: <channel, demand experiment> · strongest objection: <objection> · competitor's answer within 3 months: <note>
- <angle 2>: <...>

## 7. Decision
- Decision: <go on / go on with conditions / go on from this angle / stop>
- Steps waiting for the experiment: <list or none>
- Reason: <demand signal + delivery path + pilot within budget + positive contribution including labour>
- Change and pilot threshold: <...>
- User approval: <waiting / approved>
```

## 8. A step in `roadmap.md`

Write the phases in the form used by `architecture-taskloop-manager`. With a budget of 0: list what is at hand → first offer without cash → legal conditions and returns before any prepayment → set aside tax, delivery and returns from the first income → spend only available net income; do not recommend debt.

```markdown
## Phase <N>: <name>
- Responsible: <role or user>
- Duration: <days/weeks>
- Cost: <amount or 0 · source: at hand / net income>
- Output: <file, offer, experiment result>
- Exit criterion: <measurable criterion and date>
- Waiting for: <legal item or input>
- If it fails: <stop / change the angle / try again, with threshold>
```

## 9. Headings of `report.md`

```markdown
# Report: <idea>
1. Summary and decision
2. Profile and assumptions
3. The idea in one sentence, customer and problem
4. Comparison of product, supply or dependence
5. Market, competitors, substitutes and entry angle
6. Demand experiment and results
7. Architecture and workflow
8. Finance (three scenarios, break-even, cash flow)
9. Regulation and obligations (with the steps they hold up)
10. Marketing and draft sales messages (not sent)
11. Roadmap and thresholds
12. Open objections and risks
13. Contribution of each role, one line each
14. Sources and unverified assumptions
15. User approval
```

## 10. Table in `sources.md`

Every source has a type, date and verification status. Anything that could not be reached or confirmed stays `not verified`.

| # | Source | Type | Topic | URL / file | Accessed | Claim in short | Verification |
|---|---|---|---|---|---|---|---|
| 1 | <name> | <web page / official register / wholesaler offer / OSM / API> | <topic> | <URL or path> | <YYYY-MM-DD> | <claim> | <verified/not verified/unclear> |

### Unverified assumptions
- <assumption> · decision it affects: <decision> · how to verify it: <step>
