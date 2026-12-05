"""Generates a built-in demo dataset (data/sample_news.csv) so the project runs out of the box.
For real-world accuracy, add Kaggle's Fake.csv and True.csv to /data (see README)."""
import random, csv, os
random.seed(42)

topics = ["the government", "a famous celebrity", "the central bank", "a major tech company", "the health ministry",
          "scientists", "the opposition leader", "a popular actor", "the education board", "a local politician",
          "the election commission", "a leading pharmaceutical firm", "the railway department", "a cricket star"]
places = ["Delhi", "Mumbai", "Pune", "Washington", "London", "Beijing", "Tokyo", "Berlin", "Sydney", "Nairobi", "Toronto", "Paris"]
orgs = ["Reuters", "the Associated Press", "the World Health Organization", "the Ministry of Finance", "the Supreme Court",
        "a university study", "the national statistics office", "city police", "the Election Commission", "an independent audit"]

fake_openers = ["SHOCKING!!!", "BREAKING!!!", "You won't believe this:", "They don't want you to know:", "WAKE UP PEOPLE!",
                "EXPOSED:", "URGENT!!! Share before it gets deleted:", "Unbelievable!", "The mainstream media is hiding this:",
                "100% TRUE:", "Secret revealed:", "BOMBSHELL:"]
fake_bodies = [
 "{t} has been secretly controlling the weather using hidden machines, insiders say, and the media will never tell you.",
 "Doctors HATE this one weird trick that cures every disease overnight, and {t} is trying to ban it!!!",
 "{t} caught in massive cover-up! Anonymous sources claim the whole world is being lied to, share this NOW!",
 "Miracle cure discovered! {t} does not want you to learn about this free secret remedy that melts fat in 3 days.",
 "Leaked documents PROVE {t} is working with aliens to take over {p}. Everyone is shocked and the elites are panicking!!!",
 "Aliens landed in {p} last night and {t} is hiding the truth. Thousands saw it but the news refuses to report.",
 "{t} just destroyed the opposition in an EPIC rant and the crowd went wild. Politicians are terrified of what happens next!!!",
 "A mysterious source says {t} faked everything. It's all a hoax, a lie, a total scam. Do your own research and open your eyes!",
 "Free money from {t}! Click the link and claim your prize before midnight, only 100 people can win. Hurry!!!",
 "Hidden camera reveals {t} laughing about fooling the public. Deep state conspiracy goes all the way to the top in {p}!",
 "This simple home remedy beats vaccines according to a hidden study {t} tried to erase. Wake up sheeple!",
 "Totally unbelievable: {t} is planning to cancel elections forever, a secret memo allegedly shows. Forward to everyone you know!!!",
 "Bill Gates microchip plot confirmed by an anonymous whistleblower, {t} silent as proof spreads online.",
 "5G towers are making people sick and {t} knows it, but they are paid to keep quiet. Share if you care about your family!",
 "{t} DESTROYS critics with one sentence, you will not believe what happened next, the internet is on fire!!!",
]
fake_closers = ["Share this before they delete it!!!", "SHARE SHARE SHARE!", "Wake up before it's too late.",
                "The truth they are hiding from you.", "Like and forward to 10 friends or bad luck will follow.",
                "Mainstream media will never show this.", "", "No one is talking about this!!!"]

real_openers = ["", "", "", "", "Officials said on Tuesday that", "According to a report published on Monday,",
                "In a statement released Wednesday,", "Researchers reported in a peer-reviewed journal that",
                "Speaking at a press conference,", "Data released this week show that"]
real_bodies = [
 "{o} said {t} will review the new policy next quarter, with a decision expected after consultations with stakeholders in {p}.",
 "{t} announced a budget of {n} million for infrastructure projects in {p}, according to {o}.",
 "The unemployment rate fell to {d} percent last month, {o} reported, citing figures from a survey of {n} thousand households.",
 "A study by {o} found that regular exercise was associated with a {d} percent lower risk of heart disease, though authors cautioned that more research is needed.",
 "{t} met with delegates in {p} on Thursday to discuss trade agreements, and a joint statement is expected later this week, {o} said.",
 "Police in {p} arrested two suspects on Friday after an investigation lasting several weeks, {o} confirmed in a statement.",
 "The court adjourned the hearing involving {t} until next month, and lawyers for both sides declined to comment, {o} reported.",
 "{t} reported quarterly earnings of {n} million, up {d} percent from a year earlier, in filings submitted to regulators.",
 "Heavy rain in {p} disrupted transport services on Monday, and {o} said repair crews were working to restore normal operations.",
 "The health ministry confirmed {n} new cases on Sunday, and officials urged residents to follow updated guidance published on the official website.",
 "Lawmakers in {p} voted {n} to {d} on Tuesday to approve the amendment, which will now go to the upper house for further debate.",
 "{o} published its annual report on Wednesday showing that school enrollment rose by {d} percent, with the largest gains in rural districts.",
 "Economists surveyed by {o} expect the central bank to hold interest rates steady at its next meeting, citing inflation of {d} percent.",
 "{t} will open a new research center in {p} next year, creating about {n} hundred jobs, the company said in a statement.",
]
real_closers = ["The report is available on the official website.", "Further details are expected next week.",
                "Representatives did not immediately respond to a request for comment.", "", "",
                "The figures are subject to revision, officials noted."]

def fill(s):
    return s.format(t=random.choice(topics), p=random.choice(places), o=random.choice(orgs),
                    n=random.randint(2, 95), d=round(random.uniform(1.2, 9.8), 1))

rows = []
for _ in range(450):
    txt = f"{random.choice(fake_openers)} {fill(random.choice(fake_bodies))} {random.choice(fake_closers)}".strip()
    if random.random() < .3: txt = txt.upper() if random.random() < .25 else txt
    rows.append((txt, "FAKE"))
for _ in range(450):
    body = fill(random.choice(real_bodies))
    op = random.choice(real_openers)
    if op: body = body[0].lower() + body[1:]
    txt = f"{op} {body} {random.choice(real_closers)}".strip()
    txt = txt[0].upper() + txt[1:]
    rows.append((txt, "REAL"))
random.shuffle(rows)
os.makedirs("data", exist_ok=True)
with open("data/sample_news.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["text", "label"]); w.writerows(rows)
print("Wrote", len(rows), "rows to data/sample_news.csv")
