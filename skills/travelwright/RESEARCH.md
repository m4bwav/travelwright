# Research: travelwright

Primary sources first. Each entry: ID, date checked, claim, source, magnitude. Recheck volatile claims per [evergreen.json](evergreen.json). Used by [SKILL.md](SKILL.md) and [references/road-trip.md](references/road-trip.md). Changes are in [CHANGELOG.md](CHANGELOG.md), lessons in [LEARNINGS.md](LEARNINGS.md) and their [archive](LEARNINGS-ARCHIVE.md), test runs in [TESTS.md](TESTS.md).

## Search plan

Subject (what a traveller may carry and must show):
tsa.gov (liquids, identification, ConfirmID, medical marijuana), the DEA's rulings on marijuana and the hemp limit, Japan's Narcotics Control Department, the emirates' medicine permit. For trips abroad: gov.uk for the ETA, travel-europe.europa.eu for ETIAS and EES.

Practice (children in cars, rides, hotels):
the state table of the Insurance Institute for Highway Safety (iihs.org, "seat belt law table"), Uber's car-seat page and FAQ, NYC 311 on taxis and for-hire vehicles, 16 CFR part 464 on hotel fees.

Tooling (mail and maps):
airline, hotel and ride confirmation layouts that `tw.py extract` misreads, the Google Maps directions page, FlightStats.

Testing (does the plan hold up):
lines of a finished checklist that turned out wrong on the trip, new cases for the evals.


## R-20261222-1: second refresh (2026-12-22)

- Cannabis: since 2026-04-28 marijuana in FDA-approved products and marijuana covered by a state medical licence is Schedule III. All other marijuana, adult-use shops included, stays in Schedule I. On 2026-12-18 the DEA's judge recommended leaving it there; the Administrator decides after a waiting period of at least 25 days. The April order is about licence holders and does not mention travel or state lines. TSA's page (updated 2026-04-27) no longer says that marijuana is illegal under federal law. It says that officers do not search for drugs and refer illegal substances to a law enforcement officer. Source: [Federal Register 2026-08176](https://govinfo.gov/content/pkg/FR-2026-04-28/html/2026-08176.htm), [TSA](https://www.tsa.gov/travel/security-screening/whatcanibring/items/medical-marijuana), [National Law Review](https://natlawreview.com/article/not-so-fast-dea-judge-recommends-against-broader-marijuana-rescheduling-now-watch). Magnitude: 0.5.
- Hemp: the exception in R-20261120-1 is out of date. Since 2026-12-11 a finished hemp product may hold at most 0.4 mg of THC and similar cannabinoids per container, and hemp is measured by total THC. Products with cannabinoids that the plant cannot make lost the exception on 2026-11-12. That covers most hemp THC gummies and drinks and many full-spectrum CBD oils, also those bought legally before. The DEA says that it treats them like other Schedule I substances. At least ten states say that they will not enforce the limit, Florida says that it will, and a lawsuit is open. Prescribed Epidiolex is not affected. Source: [OFW Law on the two dates](https://ofwlaw.com/federal-hemp-ban/), [CNBC 2026-12-11](https://www.cnbc.com/2026/12/11/federal-hemp-thc-limits-take-effect.html), [Stateline 2026-12-22](https://stateline.org/2026/12/22/confusion-reigns-as-some-states-try-to-protect-hemp-following-federal-ban/). Magnitude: 0.8 (the old advice would pack a controlled substance).
- Uber Car Seat: seven areas now, New York, Los Angeles, San Francisco, Miami, Atlanta, Washington DC and Orlando. Reserve ahead, $10 on top of the fare, one Nuna RAVA for a child of 5 to 65 lb and at most 49 inches. Orlando and Washington DC use an IMMI GO seat instead: check its limits in the app. The parent straps the child in and answers for the fit. Source: [Uber](https://www.uber.com/us/en/ride/car-seat/), [Uber's FAQ](https://www.uber.com/us/en/blog/car-seat-faq/). Magnitude: 0.5 (was two cities).
- New York taxis and app rides: the city says that a child restraint is not required in a taxi or a for-hire vehicle, app-based trips included, and that the driver must let you install your own. This settles the open question in R-20261120-2. The statute exempts taxis and liveries for passengers under 8; bill S9800 to end that sat in committee in 2026. Source: [NYC 311](https://portal.311.nyc.gov/article/?kanumber=KA-03372), [VTL 1229-c](https://newyork.public.law/laws/n.y._vehicle_and_traffic_law_section_1229-c), [S9800](https://www.nysenate.gov/legislation/bills/2025/S9800). Magnitude: 0.3.
- State car-seat law on one page: the table of the Insurance Institute for Highway Safety lists age, height and weight, the fine and the rear-seat rule for every state (December 2026). New York is unchanged: a child restraint until the 8th birthday. Source: [IIHS](https://www.iihs.org/research-areas/seat-belts/seat-belt-law-table). Magnitude: 0.3 (new source rule).
- California from 2027-01-01: a child of 8 to 15 counts as buckled up only when the belt passes a five-step fit test (back against the seat, knees over the edge, shoulder belt on chest and shoulder, lap belt on the thighs, can sit so for the whole trip). A child who fails needs a booster. Under 8 and below 4 ft 9 in a restraint stays required. Source: IIHS table, footnote 3, and [LCW](https://www.lcwlegal.com/news/ab-435-updates-passenger-seatbelt-restraint-requirements/) on AB 435. Magnitude: 0.4.
- Identification: unchanged. ConfirmID is $45, valid for 10 days, paid on pay.gov before the checkpoint, not refundable, and may still fail. TSA takes an accepted ID up to two years after it expired. Children under 18 need none on domestic flights. Source: [TSA identification](https://www.tsa.gov/travel/security-screening/identification), [ConfirmID](https://www.tsa.gov/tsaconfirm-id). Magnitude: 0.1.
- Liquids: unchanged in the US, 3.4 oz containers in one quart bag. Some airports abroad allow containers up to 2 litres (Heathrow, Gatwick and Edinburgh among them). A bag packed that way fails at a transfer or on the way home. Source: [TSA](https://www.tsa.gov/travel/security-screening/liquids-aerosols-gels-rule), [Which?](https://www.which.co.uk/news/article/100ml-rule-at-uk-airports-security-new-scanners-avLDH4E9xSVg). Magnitude: 0.1.
- Entry permits: the UK wants an electronic travel authorisation (ETA) from each traveller, babies included, at 20 pounds. ETIAS for Europe is not in operation and takes no applications; a site that sells one is a fraud. The Entry/Exit System has replaced passport stamps since 2026-04-10. Source: [gov.uk](https://www.gov.uk/guidance/apply-for-an-electronic-travel-authorisation-eta), [ETIAS](https://home-affairs.ec.europa.eu/policies/schengen/smart-borders/european-travel-information-authorisation-system_en), [EES](https://home-affairs.ec.europa.eu/policies/schengen/smart-borders/entry-exit-system_en). Magnitude: 0.4 (new documents per traveller).
- Japan: unchanged. Amphetamine medicines cannot be brought in even for treatment, lisdexamfetamine needs a permit in advance, and the Tokyo office takes no last-minute applications. Source: [Narcotics Control Department](https://www.ncd.mhlw.go.jp/en/application2.html). Magnitude: 0.1.
- Hotel prices in the US: a price for lodging must be the total with every mandatory fee, shown more prominently than any other price. Taxes may be left out until checkout. A site that leads with a price without its resort fee breaks the rule. Source: [16 CFR part 464](https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-464). Magnitude: 0.3.
- Not re-checked: the emirates (the medicine page moved, and the new agency's site shows no import page without a sign-in), weather, the rental arithmetic, the Google Maps page (due 2027-03-12).

## R-20261120-1: seed (2026-11-20)

Seeded from the planning session that started this plugin and from general knowledge; entries marked *unverified* need a primary-source check on the first refresh.

### Car seats
- Car-seat rules are state law and depend on the child's age (and often height or weight) **at the time of travel**, not at booking. Example: New York requires a child restraint until the 8th birthday (NY VTL 1229-c; checked in session 2026-11-20 via NY DMV/GTSC pages). Other states differ (several to age 8, some to 9, some by height 4'9"). *Recheck per state at use.*
- Rideshare: Uber and Lyft drivers are not required to supply seats; Uber Car Seat exists only in some cities (NYC, LA). *Superseded by R-20261120-2.*
- NYC taxis are exempt from the car-seat law; rideshare treatment varies. *Verified in R-20261120-2.*

### TSA
- Liquids: 3.4 oz (100 ml) containers in one quart bag per traveller; medically needed liquids, formula and breast milk allowed in larger amounts, declared at screening. Source: tsa.gov "What Can I Bring?". *Recheck yearly.*
- Children under 18 travelling with an adult need no ID on domestic flights. Adults need a REAL ID-compliant ID since 2025-05-07. Source: tsa.gov/real-id.
- Medicines: allowed in pills or solid form in unlimited amounts if screened; original labelled bottles are advised and some states require them. Source: tsa.gov medications page.

### Cannabis and controlled medicines
- Cannabis stays illegal under federal law, and TSA refers finds to local police; legal state to legal state is still federal ground at the airport. Hemp-derived and FDA-approved (Epidiolex) products are the exception. Source: tsa.gov "Medical marijuana". *Superseded by R-20261222-1.*
- Schedule II stimulants (common ADHD medicines) travel fine domestically in original bottles; abroad, check the destination country's rules (Japan, UAE are strict). *Japan and UAE verified in R-20261120-2 / R-20261120-3.*

### Rideshare against rental, heuristics
- Count rides a day × days × typical fare (check the app for the real pair) plus the airport legs at surge times; add tips (about 15–20%).
- Rental: days × base rate + taxes and airport fees (often 20–35% on top) + parking at the stay and destinations + car-seat rental ($10–15 a day each, capped) or bring your own (airlines check car seats free).
- Rental usually wins with 3+ rides a day for a family of 4+ outside a dense city; rideshare wins in cities where parking is hard. Show the arithmetic every time.

### Weather
- Daily forecast detail is reliable to about 7 days out; NWS point forecasts go 7 days (weather.gov). Past that, give the monthly normals as typical and say so.

## R-20261120-2: first refresh (2026-11-20)

- Uber Car Seat (NYC, LA): seat is now a Nuna RAVA convertible, rear- or forward-facing, about 5-65 lb; UberX fare plus a surcharge (about $10 in NYC); parent installs and is responsible for fit. Old "forward-facing only, age 2+" guidance is outdated; Uber pages still disagree on minimums, so check uber.com/info/nyc-car-seat at use. Source: uber.com/info/nyc-car-seat, uber.com/us/en/blog/car-seat-faq. Magnitude: medium (rear-facing infants now possible).
- NYC taxis and liveries: child under 8 may ride without a restraint (state VTL exemption; NYC 311 KA-03372: not required, driver must let you install your own). Seat belts still apply from age 8. Whether Uber/Lyft share the exemption is unclear; bill S890 (2023) to remove the exemption had not passed. Source: portal.311.nyc.gov KA-03372, nyc.gov TLC passenger FAQ, nysenate.gov S890. Magnitude: small (confirms seed).
- Japan: amphetamine (Adderall, Dexedrine) cannot be imported even with a prescription (Stimulants Control Act); lisdexamfetamine (Vyvanse) and some others need advance permission from the Narcotics Control Department. Source: mhlw.go.jp personal-use medicines page, ncd.mhlw.go.jp application guidance. Magnitude: medium (plan must flag "do not carry" for amphetamines to Japan, not just "check").

## R-20261120-3: UAE controlled medicines (2026-11-20)

- UAE: controlled and semi-controlled medicines need approval. Visitors may apply for electronic approval before travel (optional for visitors) or, without it, must declare the medicine on arrival with the prescription and a medical report. Transit passengers who stay in the port need no approval. The official list (200+ medicines) marks which need a permit and which are prohibited; check the named medicine there. The personal-import permit service reportedly moved from MOHAP to the Emirates Drug Establishment on 2025-12-29; check which agency hosts it at use. Source: mohap.gov.ae "Issue of Permit to Import Medicines for Personal Use", u.ae drugs-and-controlled-medicines page, uae-embassy.org medication page, Khaleej Times on the agency move. Magnitude: small (confirms "strict"; adds the declare-on-arrival route). Superseded by R-20261120-5 for amphetamines. Earlier note: per-medicine status of amphetamine salts on the list (2026-11-20 retry: the MOHAP list PDF reset the connection and u.ae returned 404; secondary sources only say ADHD stimulants are controlled, some amphetamine products reportedly prohibited, none name which). Until checked, the plan says: look the generic name up on the list and get e-approval before flying; do not rely on declaring at arrival.

## R-20261120-4: documents, fees and scope (2026-11-20)

- REAL ID: enforced since 2025-05-07. Since 2026-02-01 an adult (18+) with no REAL ID or other accepted ID (passport) pays a $45 TSA ConfirmID fee (pay.gov or at the airport, covers 10 days, non-refundable, verification can still fail). Children under 18 travelling domestically with an adult need no ID and pay no fee. Source: tsa.gov/real-id and ConfirmID announcement as reported by ABC7 Chicago and NBC Chicago (Jan 2026), Washington Times (2025-12-01). Magnitude: medium (new per-adult cost line).
- Passports: every traveller abroad needs one, children included. A US passport issued under 16 is valid 5 years; applications under 16 need both parents (or consent form DS-3053) in person on DS-11. Many countries want 6 months of validity left; check the destination page on travel.state.gov. Source: travel.state.gov minors page. Magnitude: small.
- Scope ruling: points, miles and award booking stay out (the skill is not for booking or price shopping). Fees that change the plan are in: ConfirmID, bag fees and car-seat or rental extras inside the rideshare against rental arithmetic (Rule 3). Major US airlines check car seats and strollers free; confirm on the airline's page at use.

## R-20261120-5: UAE amphetamine medicines on the official list (2026-11-20)

- The UAE list of controlled narcotics, psychotropics and CD drugs for travellers (MOFA annex to the travellers guidelines, alphabetical, 25 pages; mofa.gov.ae/-/media/ANNEX TO TRAVELLERS GUIDELINES PDF2, file dated 2019-04-08) lists amfetamine, dexamfetamine, levamfetamine and lisdexamfetamine (and other common ADHD stimulants) as Psychotropic Schedule II: allowed, quantity for the stay or at most one month's use, whichever is less, with the prescription and an attested medical report. Not prohibited (the list marks Schedule I psychotropics and Schedule IV narcotics as Prohibited). The MOHAP copy (DownloadPDF.ashx?id=29858) still resets the connection from here; the MOFA copy downloaded with curl. Magnitude: small (plan adds the one-month cap and the attested report; e-approval advice stays because the file is from 2019 and the agency moved).

## R-20261212-1: overnight stops on a drive (2026-12-12)

From one planning session (seven hotels in four states, one winter holiday night); read on the hotels' own sites unless marked. Small sample: treat the ranges as examples, not rules.

- Drive times: Google Maps directions pages (`google.com/maps/dir/<A>/<B>`) show a typical-traffic time and miles per route. Three distance-calculator sites gave different figures for the same pair; one was about 10 percent high. Source: google.com/maps, checked in session. Magnitude: medium (new source rule).
- Rate against total: on three hotels of one chain the total with taxes and fees was 7 to 12 percent over the headline nightly rate; on an independent city hotel taxes and fees added about 30 percent. Mandatory resort or destination fees ran $20 to $64 a night at three hotels, and a fourth listed $30 on some rates. Source: each hotel's rate details page, 2026-12-12. Magnitude: medium (quote the total, not the rate).
- Parking: free self-parking at two resorts; $28 to $54 a night for valet or self-parking at three city hotels. Source: hotel pages, 2026-12-12.
- Rooms: two-queen and two-double rooms listed a maximum occupancy of 4. Run-of-house rates named "1 King or 2 Queen" do not guarantee the beds. Flexible rates cancelled free until 2 to 3 days before arrival. Source: rate pages, 2026-12-12.
- Check-in age: 21 at a casino resort. Source: its page on the chain's site, 2026-12-12. *Recheck per hotel at use.*
- Pools: of six hotels checked in full, two had outdoor pools only and four had indoor pools (two inside a spa or athletic club; two closed at 7 PM on some or all days; one spa page set a minimum age of 16 while the same resort's policies let children in with an adult). A seventh resort's water playground was unheated and open March to October only (its FAQ). No page read gave holiday pool hours. Source: hotel pages, 2026-12-12. Magnitude: medium (pool type, hours and children's access are checks of their own).
- Outdoor swimming cut-off: `tw.py stops` rules out an outdoor-only pool under an expected high of 75 F. *Unverified heuristic*, set from a user correction (L-012), not from a source; `needs.outdoor_pool_ok` overrides it.
- Time zones: US zone lines run roughly north to south, so an eastbound drive loses an hour at each one crossed and a westbound one gains it. Offsets by date: time.gov or timeanddate.com. *General knowledge, not rechecked.*
- Holiday events: a destination-marketing listing carried this year's show dates and times; the only source for restaurant holiday hours was a news article from the year before. Source: checked in session. Magnitude: small (check the year).
