"""One catalyst tagger for every loop that labels news (news lab, news tracker, the live daily review).

Ported from research/daily_review/common.py (5 Dec 2026), keeping its tag names, so its weekly report
and the news tracker group news the same way. The first match wins, in the order of TAGS. Crawler labels
that name the catalyst map straight to a tag. Labels that only say "it moved" become "price-only" and
are ignored. Anything else is "filing/other news".

Fixes over the original (its own notes):
- "contract/deal" no longer matches a bare "award" (it caught employee inducement awards and industry
  prizes). Inducement grants are tagged "filing/other news".
- Notices of an upcoming results date or conference call are no longer "earnings": they are
  "filing/other news", because nothing was announced yet.
- Direction is a separate field (up, down or ""), so a price-target cut and an upgrade share the
  "analyst" tag but not the direction. The same applies to guidance raised or cut.
- Two kinds of item are not catalysts and get their own tags, which best_tag drops like "price-only" (IGNORED):
  "law-firm alert" = a law firm's press release looking for clients (investor alerts, deadline reminders,
  "investigates ... on behalf of investors", merger "is the price fair" notices). They follow a move, whatever
  label the crawler gave them. "feed alert" = the crawler's own halt and resume notices. A company's own legal
  news (a suit filed, a settlement) stays "legal".
"""
from __future__ import annotations

import re

TAGS = [
    ("offering", r"offering|priced|pricing of|registered direct|private placement|at-the-market|\batm\b|"
                 r"convertible|shelf|prospectus|424b|unregistered share|warrant (exercise|inducement)|dilut"),
    ("m&a", r"acqui|merger|to be acquired|buyout|takeover|tender offer|definitive agreement|go(ing)?[- ]private|"
            r"strategic alternatives|special committee|business combination"),
    ("fda/clinical", r"\bfda\b|phase [1-3i]|\btrial\b|clinical|approv|pdufa|topline|readout|breakthrough designation|"
                     r"orphan drug|\bnda\b|\bbla\b"),
    ("earnings", r"results|earnings|quarter|\bq[1-4]\b|revenue|\beps\b|fiscal (year|20)"),
    ("guidance", r"guidance|outlook|forecast|raises|reaffirm|preliminary"),
    ("reverse split", r"reverse (stock )?split|1-for-\d|charter change"),
    ("contract/deal", r"contract|agreement|partner|collaborat|\border\b|awarded|contract award|"
                      r"selected|integrat|deploy|supply|licens|purchase order|joint venture|mou\b"),
    ("analyst", r"upgrade|downgrade|price target|initiat|outperform|overweight|underweight|\brating\b|coverage"),
    ("crypto/treasury", r"bitcoin|crypto|ethereum|\bbtc\b|\beth\b|solana|treasury (strategy|reserve)|token|blockchain"),
    ("ai/tech theme", r"\bai\b|artificial intelligence|data cent|\bgpu\b|quantum|robot|nuclear|drone"),
    ("buyback/dividend", r"buyback|repurchase|dividend|special distribution"),
    ("legal", r"lawsuit|class action|investigat|investor alert|shareholder alert|securities fraud|\blaw firm\b|"
              r"rosen|pomerantz|levi & korsinsky|bragar"),
    ("listing/compliance", r"deficiency|delist|minimum bid|regain(ed|s)? compliance|listing notice|nasdaq notif"),
    ("insider/stake", r"insider buy|13d|stake|activist|form 4"),
]
CRAWLER_LABEL = {
    "offering": "offering", "unregistered share sale": "offering", "earnings": "earnings",
    "clinical-trial": "fda/clinical", "clinical trial": "fda/clinical", "merger-acquisition": "m&a",
    "merger acquisition": "m&a", "charter change (reverse split?)": "reverse split",
    "insider buy": "insider/stake", "13D stake": "insider/stake", "13d stake": "insider/stake", "legal": "legal",
    "listing notice": "listing/compliance", "dividend": "buyback/dividend", "buyback": "buyback/dividend",
    "8-K 1.01": "contract/deal", "8-K 2.02": "earnings", "8-K 3.01": "listing/compliance", "8-K 3.02": "offering",
    "8-k 1.01": "contract/deal", "8-k 2.02": "earnings", "8-k 3.01": "listing/compliance", "8-k 3.02": "offering",
}
# Crawler labels that say "it moved" or "a filing exists" but not why (fall through to the title).
WEAK = {"mover 10%", "mover 25%", "mover 50%", "mover 100%", "volatility pause", "other halt", "news halt",
        "sec-8k", "sec-6k", "other news", "news", "insider sell", "8-K 5.07", "8-K 9.01", "earnings-date",
        "investor-event", "recognition"}
OTHER, NONE, PRICE_ONLY = "filing/other news", "no news", "price-only"
LAW_AD, FEED_ALERT = "law-firm alert", "feed alert"
IGNORED = {PRICE_ONLY, LAW_AD, FEED_ALERT}   # never a catalyst: dropped by best_tag and by every count
RANK = [t for t, _ in TAGS] + [OTHER, NONE]

_RX = [(t, re.compile(rx, re.I)) for t, rx in TAGS]
_NOT_NEWS = re.compile(r"inducement (grant|award)s?|"
                       r"(to|will) (report|announce|release|host|present)\b.{0,60}(results|earnings|call|webcast|conference)|"
                       r"(conference call|webcast) (date|schedule|to discuss)|schedules? .{0,40}(call|webcast|release)|"
                       r"date (of|for) .{0,30}(results|earnings|release)", re.I)
_LAW_AD = re.compile(
    r"\brosen\b|pomerantz|levi & korsinsky|bragar|faruqi|kaplan fox|hagens berman|bronstein,? gewirtz|berger montague|"
    r"robbins (llp|geller)|kaskela|\\bademi\\b|suewallst|block & leviton|\\bsbs law\\b|johnson fistel|halper sadeh|glancy|schall law|frank r\. cruz|"
    r"\blaw (firms?|offices?|group)\b|shareholder rights firm|class action (firm|notice)|lead plaintiff|"
    r"secure counsel|opportunity to lead|investors should contact|"
    r"(investor|shareholder|stockholder|equity)s? (alert|notice|deadline|action reminder|investigation)\b|"
    r"deadline (alert|approaching|reminder)|investigation notice|"
    r"(encourages?|reminds?|notif(y|ies)|alerts?|urges?|advises?) .{0,80}(investors|shareholders|stockholders)|"
    r"(investors|shareholders|stockholders) (with|who) .{0,40}loss|"
    r"investigat\w+ .{0,80}(on behalf of|potential (securities )?claims|fair\b)|"
    r"\b(llp|llc|pc)\b.{0,30}(investigat|announces (class action|investigation))", re.I)
_FEED = re.compile(r"\b(halted|resumes trading) \d{1,2}:\d{2}", re.I)
_UP = re.compile(r"upgrade|raises?|lifts?|boosts?|increases?|outperform|overweight|\bbuy\b|beats?|record|tops", re.I)
_DOWN = re.compile(r"downgrade|cuts?|lowers?|trims?|reduces?|withdraws?|underperform|underweight|\bsell\b|misses|"
                   r"below|suspends?|halts?", re.I)


def tag_title(title: str | None, label: str | None = None) -> str:
    """The catalyst tag for one headline (and the crawler's label, if it has one)."""
    label = (label or "").strip()
    title = title or ""
    if label.startswith("mover") or label in ("volatility pause", "other halt"):
        return PRICE_ONLY
    if label.lower().endswith(" halt") or _FEED.search(title):
        return FEED_ALERT
    if _LAW_AD.search(title):
        return LAW_AD
    if label in CRAWLER_LABEL or label.lower() in CRAWLER_LABEL:
        return CRAWLER_LABEL.get(label) or CRAWLER_LABEL[label.lower()]
    if _NOT_NEWS.search(title):
        return OTHER
    for t, rx in _RX:
        if rx.search(title):
            return t
    return OTHER


def direction(title: str | None) -> str:
    """"up", "down" or "" (unclear), from the words of the headline. Used to split analyst and guidance news."""
    up, down = bool(_UP.search(title or "")), bool(_DOWN.search(title or ""))
    return "up" if up and not down else "down" if down and not up else ""


def best_tag(tags) -> str:
    """One tag per stock-day: the highest-ranked tag among its headlines, else "no news"."""
    tags = [t for t in tags if t and t not in IGNORED]
    if not tags:
        return NONE
    return min(tags, key=lambda t: RANK.index(t) if t in RANK else len(RANK))
