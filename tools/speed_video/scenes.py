"""Scene list for 'Speed Is a Secret Genius' (8-minute cut).

Each scene: narration text (owner voices it), a visual spec, optional extra sfx.
Timing is derived from word count and scaled to TARGET seconds.
"""

TARGET = 480.0  # 8:00
LEAD_IN = 0.15
WPS = 2.42  # words/sec, a comfortable voiceover pace

S = [
 # ---- HOOK ----
 dict(sec="HOOK", text="Ten days. That's all it took one programmer to build the code running on almost every website you'll visit today.",
      vis=dict(k="counter", val="10", label="DAYS", shape="screen", settled=True), sfx=["slam"], hook=True),
 dict(sec="HOOK", text="The year was 1995. The code was JavaScript. And it's still everywhere, including the page you're watching this on. Not ten years. Not ten months. Ten days.",
      vis=dict(k="typing"), sfx=["keys"], hook=True),
 dict(sec="HOOK", text="In 1943, a small team at Lockheed was asked for a jet fighter. They had a prototype ready in one hundred and forty-three days.",
      vis=dict(k="counter", val="143", label="DAYS", shape="jet"), sfx=["scratch", "flap@0.5"], hook=True),
 dict(sec="HOOK", text="The Empire State Building, the tallest building in the world for almost forty years, went up in about four hundred and ten days.",
      vis=dict(k="counter", val="410", label="DAYS", shape="tower"), sfx=["scratch", "flap@0.5"], hook=True),
 dict(sec="HOOK", text="We look at stories like these and call it genius. But here's what almost nobody tells you.",
      vis=dict(k="big", lines=["WE CALL IT", "GENIUS."]), sfx=["riser@end"], pause=1.2, hook=True),
 dict(sec="HOOK", text="Speed isn't what you get after you become a genius. Speed is how people become one.",
      vis=dict(k="big", lines=["SPEED IS HOW PEOPLE", "BECOME ONE."], accent=1), sfx=["boom"]),
 dict(sec="HOOK", text="Fast people get more attempts. More attempts mean more feedback. And more feedback means they get good while everyone else is still planning. It's compounding, like interest, but for skill.",
      vis=dict(k="loop", labels=["TRY", "FEEDBACK", "LEARN"])),
 dict(sec="HOOK", text="In the next eight minutes, you'll see four true stories where speed beat talent, money and experience, plus three rules for moving fast without wrecking everything. Stay for rule three. It's the one most people get backwards.",
      vis=dict(k="card", num="", title="4 STORIES  /  3 RULES"), sfx=["whoosh"]),
 # ---- POTTERY ----
 dict(sec="THE POTTERY CLASS", text="There's a story in the book Art and Fear. A ceramics teacher split a class into two groups.",
      vis=dict(k="shape", shape="pot", title="THE POTTERY CLASS"), sfx=["whoosh", "scratch"]),
 dict(sec="THE POTTERY CLASS", text="One group would be graded only on quantity: fifty pounds of pots earned an A. The other group was graded on quality. They needed to make just one perfect pot.",
      vis=dict(k="split", win=False)),
 dict(sec="THE POTTERY CLASS", text="At the end of the term, the best pots, every single one, came from the quantity group.",
      vis=dict(k="split", win=True), sfx=["chime@0.3"]),
 dict(sec="THE POTTERY CLASS", text="While the quality group theorized about perfection, the quantity group was making pots, making mistakes, and learning from every one. Every pot was a lesson, and fifty pounds of pots is a lot of lessons.",
      vis=dict(k="loop", labels=["MAKE", "MISTAKE", "LEARN"])),
 dict(sec="THE POTTERY CLASS", text="That's the hidden engine. Speed isn't about rushing. It's about shrinking the loop between trying and learning.",
      vis=dict(k="shrink", a="TRYING", b="LEARNING"), sfx=["boom@0.4"]),
 # ---- STORY 1 ----
 dict(sec="01 WRIGHT BROTHERS", text="Story one. The Wright brothers.", vis=dict(k="card", num="01", title="THE WRIGHT BROTHERS"), sfx=["whoosh"]),
 dict(sec="01 WRIGHT BROTHERS", text="Their rivals had big budgets and built big, expensive machines. When those failed, it took months to try again.",
      vis=dict(k="shape", shape="bigplane", title="BIG BUDGET. SLOW RETRIES."), sfx=["scratch"]),
 dict(sec="01 WRIGHT BROTHERS", text="The Wrights did the opposite. They tested with kites, then cheap gliders on the dunes at Kitty Hawk. Crash, fix, fly again. Hundreds of glides. Each one cost almost nothing, and each one taught them something new about lift, balance and control.",
      vis=dict(k="shape", shape="glider", title="CRASH. FIX. FLY AGAIN.", fly=True), sfx=["scratch", "wind"]),
 dict(sec="01 WRIGHT BROTHERS", text="In December 1903, two bicycle makers from Ohio beat everyone into the sky. Not because they had more. Because they learned faster.",
      vis=dict(k="counter", val="1903", label="DEC 17", shape="glider"), sfx=["flap@0.4"]),
 # ---- STORY 2 ----
 dict(sec="02 SKUNK WORKS", text="Story two. The Skunk Works.", vis=dict(k="card", num="02", title="THE SKUNK WORKS"), sfx=["whoosh"]),
 dict(sec="02 SKUNK WORKS", text="In 1943, Lockheed engineer Kelly Johnson promised the U.S. Army a jet fighter in one hundred and fifty days.",
      vis=dict(k="counter", val="150", label="DAYS PROMISED", shape="jet"), sfx=["flap@0.5"]),
 dict(sec="02 SKUNK WORKS", text="His team worked out of a rented circus tent. Small team. Few approvals. Decisions made on the spot. One of Johnson's famous rules said the number of people connected to a project should be restricted in an almost vicious manner.",
      vis=dict(k="bullets", shape="tent", items=["SMALL TEAM", "FEW APPROVALS", "DECIDE ON THE SPOT"]), sfx=["scratch", "click@0.45", "click@0.6", "click@0.75"]),
 dict(sec="02 SKUNK WORKS", text="They beat their own deadline. The XP-80 was ready in one hundred and forty-three days.",
      vis=dict(k="counter", val="143", frm="150", label="DAYS DELIVERED", shape="jet", fly=True), sfx=["flap@0.4", "jet@0.6"]),
 # ---- STORY 3 ----
 dict(sec="03 EMPIRE STATE", text="Story three. The Empire State Building.", vis=dict(k="card", num="03", title="THE EMPIRE STATE BUILDING"), sfx=["whoosh"]),
 dict(sec="03 EMPIRE STATE", text="At its peak, the steel frame rose about four and a half floors a week. Measure, rivet, move on. No waiting, no ceremony.",
      vis=dict(k="tower", label="4.5 FLOORS / WEEK"), sfx=["clank"]),
 dict(sec="03 EMPIRE STATE", text="The builders ran the site like a factory line. Materials arrived right when they were needed: not weeks early, not days late. The whole tower took roughly four hundred and ten days.",
      vis=dict(k="counter", val="410", label="DAYS", shape="tower"), sfx=["flap@0.7"]),
 # ---- STORY 4 ----
 dict(sec="04 APOLLO 8", text="Story four. Apollo 8.", vis=dict(k="card", num="04", title="APOLLO 8"), sfx=["whoosh"]),
 dict(sec="04 APOLLO 8", text="In August 1968, NASA made a bold call: send humans around the Moon on the very next crewed flight, a mission that wasn't supposed to happen for much longer.",
      vis=dict(k="shape", shape="rocket", title="AUGUST 1968: GO FOR THE MOON"), sfx=["scratch", "rumble"]),
 dict(sec="04 APOLLO 8", text="They had about four months to get ready. On Christmas Eve, three astronauts became the first humans to orbit the Moon, and spoke to one of the largest audiences in history back on Earth.",
      vis=dict(k="moon", label="~4 MONTHS"), sfx=["flap@0.1", "chime@0.75"]),
 dict(sec="04 APOLLO 8", text="See the pattern? None of these teams had more time. Most of them had less. Speed forced them to cut what didn't matter, decide quickly, and learn from reality instead of theory.",
      vis=dict(k="recap", vals=[("1903", "FIRST FLIGHT"), ("143", "DAYS"), ("410", "DAYS"), ("~4", "MONTHS")])),
 # ---- SLOW FEELS SAFE ----
 dict(sec="WHY SLOW FEELS SAFE", text="So why are most of us slow? Because slow feels safe. Planning feels productive. Research feels like progress.",
      vis=dict(k="papers"), calm=True),
 dict(sec="WHY SLOW FEELS SAFE", text="But every week you spend planning is a week you're not learning from the real world. And the real world is the only teacher that grades honestly. Feedback from one real customer is worth more than a hundred hours of guessing.",
      vis=dict(k="big", lines=["THE REAL WORLD", "GRADES HONESTLY."], accent=1), calm=True),
 dict(sec="WHY SLOW FEELS SAFE", text="The same goes for money and careers. Waiting for the perfect idea or the perfect moment is often just fear in a nicer outfit. This isn't financial advice, and moving fast doesn't guarantee results. It just gives you more chances to find out what works.",
      vis=dict(k="big", lines=["FEAR IN A", "NICER OUTFIT."], accent=1, note="NOT FINANCIAL ADVICE. NO RESULTS ARE GUARANTEED."), calm=True),
 # ---- RULES ----
 dict(sec="RULE 1", text="Rule one: know which doors swing both ways. Jeff Bezos split decisions into two kinds. One-way doors can't be undone, so take your time with those.",
      vis=dict(k="card", num="RULE 1", title="TWO-WAY DOORS"), sfx=["whoosh"]),
 dict(sec="RULE 1", text="Two-way doors can be reversed, and most decisions are two-way doors. Make those fast. He's written that most decisions should be made with around seventy percent of the information you wish you had.",
      vis=dict(k="doors"), sfx=["door@0.2"]),
 dict(sec="RULE 2", text="Rule two: make attempts cheap. The Wright brothers didn't test with full airplanes. They used kites.",
      vis=dict(k="card", num="RULE 2", title="MAKE ATTEMPTS CHEAP"), sfx=["whoosh"]),
 dict(sec="RULE 2", text="Before you quit your job, test the idea on weekends. Before you build the product, see if anyone wants it. When attempts are cheap, you can afford a lot of them. Small bets, many times.",
      vis=dict(k="cheap")),
 dict(sec="RULE 3", text="And rule three, the one people get backwards. Speed isn't about working more hours. It's about shortening the time between action and feedback.",
      vis=dict(k="card", num="RULE 3", title="SHRINK THE LOOP"), sfx=["whoosh", "boom@0.8"]),
 dict(sec="RULE 3", text="Someone working four focused hours with a one-day feedback loop will out-learn someone working twelve hours on a project nobody sees for a year. The one with the short loop gets hundreds of chances to adjust. The other gets one.",
      vis=dict(k="shrink", a="1 YEAR", b="1 DAY", timeline=True), sfx=["riser@0.5", "chime@end"]),
 # ---- OUTRO ----
 dict(sec="OUTRO", text="Ten days. One hundred and forty-three days. Four hundred and ten days. None of those were stories about having more time. They were stories about using it differently.",
      vis=dict(k="flipseq", vals=["10", "143", "410"]), sfx=["flap@0.02", "flap@0.12", "flap@0.22"], outro=True),
 dict(sec="OUTRO", text="So here's your challenge. Pick one thing you've been planning for months. Give yourself ten days to ship a rough version. Not perfect. Just real. Write today's date on a sticky note. Day one starts now.",
      vis=dict(k="counter", val="10", label="YOUR 10-DAY CHALLENGE", shape="none"), sfx=["flap@0.3"], outro=True),
 dict(sec="OUTRO", text="If this changed how you think about speed, subscribe. I'll see you in the next one.",
      vis=dict(k="end"), outro=True, pause=2.5),
]


def timeline():
    raw = []
    for s in S:
        w = len(s["text"].split())
        raw.append(w / WPS + 0.55 + s.get("pause", 0.0))
    scale = (TARGET - LEAD_IN) / sum(raw)
    t = 0.0
    out = []
    for i, (s, d) in enumerate(zip(S, raw)):
        d = d * scale
        start = 0.0 if i == 0 else LEAD_IN + t
        dur = d + (LEAD_IN if i == 0 else 0.0)
        out.append(dict(s, i=i, t0=start, dur=dur, vo=start + (LEAD_IN if i == 0 else 0.0)))
        t += d
    return out, scale
