# spec.py: the animated sections of the OpenAI funding video, one beat per spoken phrase.
# The "l" lines ARE the voiceover script for the animated parts. build.py turns this into
# input/script.txt, then times the shots to the voiceover and writes story/shots.json.
#
# Beat keys: l (spoken line), k (shot kind), "then" (optional params for a second shot that starts
# partway through a long line), plus the kind's own params. See scenes/shots/templates.js.

FT = 'Source: FT, via CoinDesk (1 Dec 2026)'
INFO = 'Source: The Information'
BBG = 'Source: Bloomberg'
BBGD = 'Source: Bloomberg, via The Decoder'
CO = 'Source: company announcement, as reported'
NAS = 'Source: Nasdaq, Morningstar'


def H(x, pose='stand', e='neutral', f=1, **kw): return dict(w='HOST', x=x, pose=pose, e=e, f=f, **kw)
def INV(x, pose='stand', e='neutral', f=1, **kw): return dict(w='INVESTOR', x=x, pose=pose, e=e, f=f, **kw)
def BNK(x, pose='stand', e='neutral', f=1, **kw): return dict(w='BANKER', x=x, pose=pose, e=e, f=f, **kw)
def WALK(x0, x1, **kw): return dict(w='EXTRA', x=x0, walk=[x0, x1], **kw)
def b(l, k, **kw): return dict(l=l, k=k, **kw)


SECTIONS = [
 dict(id='money_gap', title='The money gap', music=('mystery', 0.35), beats=[
  b("Let's start with the numbers, because that's how my brain works.", 'scene', set='office', chart='up', cast=[H(0.42, [[0, 'stand'], [1.2, 'explain']], 'smile')]),
  b("OpenAI expects about 35 billion dollars of revenue this year.", 'stat', val=35, pre='$', suf='B', label='EXPECTED REVENUE · 2026', color='good', at=['35', 'thirty'], src=FT, br='none'),
  b("That's a real business. Man, that's a lot of money.", 'face', w='HOST', set='office', expr='smirk', expr2='awe'),
  b("But the same reporting says it expects to burn around 45 billion dollars in cash this year.", 'bars', head='2026 · REPORTED / EXPECTED', max=50, br='none', src=INFO,
    rows=[dict(label='REVENUE', val=35, text='~$35B', color='good', t=0.3), dict(label='CASH BURN', val=45, text='~$45B', color='red', at=['45', 'forty'])],
    note='Reported or expected figures. Not audited.',
    then=dict(k='face', w='INVESTOR', set='office', expr='worried')),
  b("So it spends more than it earns, and it plans to keep doing that.", 'flow', br='none',
    nodes=[dict(l='INVESTORS', ic='person', c='good'), dict(l='OPENAI', ic='tower', c='gold'), dict(l='CHIPS & DATA CENTRES', ic='chip', c='red')],
    edges=[dict(a=0, b=1, label='CASH IN', c='good'), dict(a=1, b=2, label='CASH OUT', c='red')]),
  b("Now, look. Losing money isn't a crime.", 'face', w='HOST', set='street', expr='neutral', expr2='smile', mood='night'),
  b("Lots of great companies lose money early.", 'scene', set='street', mood='dusk', cam='left', cast=[WALK(0.1, 0.55), WALK(0.9, 0.5), INV(0.72, 'stand', 'thinking', -1)]),
  b("Well, if you think about it, that's the whole venture-capital model.", 'flow', br='none',
    nodes=[dict(l='FUNDING', ic='money', c='good'), dict(l='LOSSES', ic='chart', c='red'), dict(l='SCALE', ic='tower', c='gold'), dict(l='PROFIT?', ic='question', c='blue')]),
  b("Here's how I'd explain it.", 'scene', set='office', chart='up', cam='left', cast=[H(0.4, [[0, 'stand'], [0.5, 'explain']], 'smile')]),
  b("Imagine a YouTube channel where every million views costs more to produce than it earns in RPM.", 'bars', head='HYPOTHETICAL YOUTUBE CHANNEL', max=10, br='none',
    rows=[dict(label='COST TO PRODUCE 1M VIEWS', val=9, color='red', text='', t=0.5), dict(label='RPM EARNED PER 1M VIEWS', val=6, color='good', text='', at=['RPM', 'earns'])],
    stamp=dict(str='HYPOTHETICAL', color='gold', y=0.88, size=64, at=0.8)),
  b("That channel only survives if someone keeps wiring it cash.", 'flow', br='none', stamp=dict(str='HYPOTHETICAL', color='gold', y=0.88, size=64, at=0.5),
    nodes=[dict(l='BACKER', ic='money', c='good'), dict(l='THE CHANNEL', ic='chart', c='gold')], edges=[dict(a=0, b=1, label='CASH, AGAIN', c='good')]),
  b("And the question is: how long will they keep doing it?", 'face', w='INVESTOR', set='office', expr='worried', expr2='confused'),
  b("So that's the real question, not is the tech good?", 'card', str='IS THE TECH GOOD?', strike=True, strikeAt=['not'], color='cream', bg='street', mood='night'),
  b("The tech is good. I use it daily.", 'scene', set='office', chart='up', cam='right', cast=[H(0.45, [[0, 'stand'], [0.8, 'think']], 'smile')]),
  b("The question is: who pays for the gap, and for how long?", 'card', str='WHO PAYS FOR THE GAP?', sub='AND FOR HOW LONG?', color='gold', bg='street', mood='dusk'),
 ]),
 dict(id='raise', title='The raise and the haircut', music=('calm', 0.35), beats=[
  b("OpenAI closed a huge round earlier this year: 122 billion dollars at an 852 billion dollar valuation.", 'stat2', head='ROUND CLOSED 31 MAR 2026', br='none', src=CO,
    a=dict(val=122, pre='$', suf='B', label='RAISED', color='good', at=['122']), b=dict(val=852, pre='$', suf='B', label='VALUATION', color='gold', at=['852'])),
  b("Now it's reportedly trying to raise up to 20 billion at a 1.25 trillion dollar valuation.", 'stat2', head='REPORTEDLY SEEKING NOW', br='none', src=FT,
    a=dict(val=20, pre='UP TO $', suf='B', label='RAISE', color='gold'), b=dict(val=1.25, dec=2, pre='$', suf='T', label='VALUATION', color='gold')),
  b("That sounds bigger, but the earlier plan was reportedly 30 billion at a valuation of at least 1.4 trillion.", 'bars', head='RAISE TARGET', max=30, br='none', src=FT,
    rows=[dict(label='SEPTEMBER PLAN · AT $1.4T+ VALUATION', val=30, text='$30B', color='blue', t=0.4), dict(label='NOW · AT $1.25T VALUATION', val=20, text='UP TO $20B', color='gold', t=3.0)],
    then=dict(k='face', w='HOST', set='bank', expr='thinking')),
  b("So the target got cut.", 'bars', head='RAISE TARGET', max=30, br='none', src=FT, stamp=dict(str='TARGET CUT', color='red', y=0.86, size=80, at=0.8),
    rows=[dict(label='SEPTEMBER PLAN', val=30, text='$30B', color='blue', t=0.1, strike=True, strikeAt=[0.9]), dict(label='NOW', val=20, text='UP TO $20B', color='gold', t=0.3)]),
  b("The same reporting quotes one adviser who said not one of their wealthy clients wanted in on this round.", 'scene', set='bank', door=0.25, cam='left',
    cast=[BNK(0.62, 'shrug', 'neutral', -1), WALK(0.5, 0.15), WALK(0.4, 0.05), WALK(0.3, -0.05)], callout=dict(at=[0.62, 0.34], to=[0.74, 0.22], str='ONE ADVISER (FT)')),
  b("One adviser. That's an anecdote, not data.", 'card', str='ANECDOTE, NOT DATA', color='gold', bg='void'),
  b("But it's the kind of thing I notice.", 'face', w='HOST', set='office', expr='thinking'),
  b("Why would anyone invest in this?", 'face', w='INVESTOR', set='street', expr='confused', mood='night'),
  b("Honestly, plenty of people still would.", 'scene', set='street', mood='golden', cam='right', cast=[WALK(0.05, 0.5), WALK(0.2, 0.6), WALK(0.0, 0.4), INV(0.25, 'stand', 'smile', 1)]),
  b("Revenue is growing.", 'scene', set='office', chart='up', cast=[H(0.4, 'point', 'smile')]),
  b("OpenAI tells investors it expects about 105 billion dollars in 2027.", 'bars', head='REVENUE', max=105, br='none', src=FT,
    rows=[dict(label='2026 · EXPECTED', val=35, text='~$35B', color='good', t=0.3), dict(label='2027 · FORECAST', val=105, text='~$105B', color='gold', outline=True, at=['105'])]),
  b("But that's a forecast.", 'card', str='A FORECAST', sub='NOT A RESULT', color='gold', bg='void'),
  b("And a forecast is a story the company tells.", 'face', w='HOST', set='street', expr='smirk', mood='dusk'),
 ]),
 dict(id='target', title='The missed target', music=('tension', 0.4), beats=[
  b("Here's one that stood out.", 'scene', set='office', chart='flat', cast=[H(0.42, [[0, 'stand'], [0.6, 'point']], 'thinking')]),
  b("Bloomberg reported OpenAI ended November at about 50 billion dollars in annualized revenue,", 'stat', val=50, pre='$', suf='B', label='ANNUALIZED REVENUE · END OF NOV', color='gold', at=['50', 'fifty'], br='none', src='Source: Bloomberg, via secondary reports'),
  b("roughly 20 percent below an internal target for the fourth quarter.", 'gauge', pct=0.8, label='VS INTERNAL Q4 TARGET', gapText='-20%', at=['20', 'twenty'], br='none', src='Source: Bloomberg, via secondary reports'),
  b("Annualized means: take a recent month, multiply by twelve.", 'formula', br='none', sub='A RUN RATE',
    parts=[dict(s='1 RECENT MONTH', box=True), dict(s='×'), dict(s='12'), dict(s='='), dict(s='ANNUALIZED', c='gold', box=True)]),
  b("It's a run rate, not money in the bank.", 'card', str=['A RUN RATE', 'NOT CASH IN THE BANK'], color='gold', bg='void'),
  b("Careful with those, bro.", 'face', w='HOST', set='office', expr='smirk'),
  b("So even on the company's own measure, it reportedly fell short of the plan.", 'scene', set='office', chart='down', cast=[INV(0.42, 'crossArms', 'worried', 1)], stamp=dict(str='REPORTEDLY SHORT OF PLAN', color='red', y=0.3, size=70), src='Source: Bloomberg, via secondary reports'),
  b("Man, I don't know about that.", 'face', w='HOST', set='street', expr='confused', mood='night'),
  b("And remember: the people lending and investing priced things based on the plan.", 'flow', br='none',
    nodes=[dict(l='THE PLAN', ic='chart', c='gold'), dict(l='THE PRICE', ic='money', c='gold'), dict(l='INVESTORS & LENDERS', ic='bank', c='blue')]),
 ]),
 dict(id='lenders', title='When the banks get picky', music=('dark', 0.45), beats=[
  b("So what are the banks actually doing?", 'scene', set='bank', door=0.3, cast=[BNK(0.34, [[0, 'stand'], [0.8, 'shrug']], 'neutral', 1), H(0.7, 'stand', 'thinking', -1)]),
  b("Let me be careful here, because some of the claims going around aren't accurate.", 'face', w='HOST', set='bank', expr='worried'),
  b("Fact one.", 'card', str='FACT 1', color='gold', bg='bank'),
  b("SoftBank, one of OpenAI's big backers, reportedly tried to borrow against its OpenAI stake.", 'flow', br='none', src=BBG,
    nodes=[dict(l='SOFTBANK', ic='fund', c='gold'), dict(l='OPENAI STAKE', ic='tower', c='blue'), dict(l='LENDERS', ic='bank', c='blue')],
    edges=[dict(a=0, b=1, label='HOLDS', c='blue'), dict(a=1, b=2, label='BORROW AGAINST', c='gold')]),
  b("Bloomberg reported that loan was cut from 10 billion to as little as 6 billion because creditors balked at the valuation.", 'bars', head='SOFTBANK LOAN', max=10, br='none', src=BBGD,
    rows=[dict(label='LOAN SOUGHT', val=10, text='$10B', color='blue', t=0.3, strike=True, strikeAt=['6', 'six']), dict(label='LOAN NOW (AS LITTLE AS)', val=6, text='~$6B', color='red', at=['6', 'six'])]),
  b("Later reporting said talks to raise at least 6 billion stalled.", 'reports', head='LATER REPORTING', br='none', stamp=dict(str='STALLED', color='red', y=0.84, size=80, at=1.4),
    cards=[dict(tag='BLOOMBERG', head='Talks to raise $6B+ against OpenAI stake stalled', sub='The reporting says the reason is unclear', c='red', t=0.4)]),
  b("Fact two.", 'card', str='FACT 2', color='gold', bg='bank'),
  b("The Information reported OpenAI couldn't close about 18 billion dollars of financing tied to its Broadcom custom chip partnership.", 'flow', br='none', src=INFO,
    nodes=[dict(l='OPENAI', ic='tower', c='gold'), dict(l='CUSTOM CHIPS (BROADCOM)', ic='chip', c='blue')], edges=[dict(a=0, b=1, label='~$18B FINANCING', c='red', brk=True)],
    then=dict(k='face', w='HOST', set='bank', expr='neutral')),
  b("And a correction, because you might have seen this one.", 'card', str='A CORRECTION', color='gold', bg='street', mood='night'),
  b("Bloomberg reported a stalled 3.1 billion dollar loan for Nvidia chips.", 'stat', val=3.1, dec=1, pre='$', suf='B', label='STALLED LOAN · NVIDIA CHIPS', color='red', at=['3.1', 'three'], br='none', src=BBG),
  b("That deal is for a company in Indonesia called Zankore.", 'flow', br='none', src=BBG,
    nodes=[dict(l='LENDING BANKS', ic='bank', c='blue'), dict(l='ZANKORE (INDONESIA)', ic='tower', c='gold')], edges=[dict(a=0, b=1, label='$3.1B CHIP LOAN', c='red', brk=True)]),
  b("It's not OpenAI's loan.", 'card', str=['NOT AN', 'OPENAI LOAN'], color='gold', bg='street', mood='night'),
  b("I'm saying that because it's easy to blur those together, and I don't want to put words in anyone's mouth.", 'face', w='HOST', set='bank', expr='determined', expr2='neutral'),
  b("But look at the pattern.", 'scene', set='bank', doorAnim=True, cam='pull', cast=[H(0.3, [[0, 'stand'], [0.6, 'point']], 'neutral', 1)]),
  b("Lenders seem pickier about AI financing than they were a year ago.", 'reports', head='REPORTED, NOT CONFIRMED', br='none',
    cards=[dict(tag='BLOOMBERG', head='SoftBank loan cut, then stalled', c='red'), dict(tag='THE INFORMATION', head='About $18B chip financing not closed', c='red'), dict(tag='BLOOMBERG', head='$3.1B Zankore loan stalled (not OpenAI)', c='gold')]),
  b("That's a pattern, not a verdict.", 'card', str=['A PATTERN', 'NOT A VERDICT'], color='gold', bg='void'),
  b("Also: some of this comes from people familiar with the matter.", 'card', str='PEOPLE FAMILIAR WITH THE MATTER', sub='UNNAMED SOURCES', color='blue', bg='void'),
  b("So these are reports, not confirmed facts.", 'card', str=['REPORTS', 'NOT CONFIRMED FACTS'], color='gold', bg='void'),
  b("I'm telling you what's been reported, and where it was reported.", 'scene', set='office', chart='flat', cast=[H(0.42, 'explain', 'smile')]),
 ]),
 dict(id='compute', title='The compute bill', music=('mystery', 0.35), beats=[
  b("Now the biggest number of all.", 'scene', set='street', mood='night', cam='pull', cast=[H(0.3, 'stand', 'thinking', 1)]),
  b("OpenAI originally talked about around 1.4 trillion dollars of compute commitments.", 'receipt', head='COMPUTE COMMITMENTS', br='none', src=INFO,
    items=[dict(l='ORIGINALLY TALKED ABOUT', v='~$1.4T', color='red', t=1.0)]),
  b("Reportedly, it's now telling investors it's targeting about 600 billion in total compute spend.", 'receipt', head='COMPUTE COMMITMENTS', br='none', src=INFO,
    items=[dict(l='ORIGINALLY TALKED ABOUT', v='~$1.4T', color='red', t=0.3, strike=True, strikeAt=['600', 'six']), dict(l='NOW TARGETING (REPORTEDLY)', v='~$600B', color='good', at=['600', 'six'])]),
  b("That's a big cut.", 'card', str='A BIG CUT', color='red', bg='void'),
  b("Is it good news or bad news? Both, honestly.", 'face', w='INVESTOR', set='bank', expr='confused', expr2='thinking'),
  b("It's less risk.", 'card', str='LESS RISK', color='good', bg='void'),
  b("It's also an admission that the first plan was too big.", 'card', str=['THE FIRST PLAN', 'WAS TOO BIG?'], color='red', bg='void'),
  b("So this is how I look at it.", 'face', w='HOST', set='street', expr='smile', mood='night'),
  b("When a company walks back a number that size, you don't panic.", 'scene', set='office', chart='flat', cast=[H(0.42, 'relaxed', 'smile')]),
  b("But you do ask what changed.", 'card', str='WHAT CHANGED?', color='gold', bg='street', mood='dusk'),
 ]),
 dict(id='ipo', title='The IPO and your pension', music=('calm', 0.4), beats=[
  b("Now why should a 35-year-old with a decent portfolio care?", 'scene', set='office', chart='up', cast=[INV(0.45, [[0, 'stand'], [0.8, 'think']], 'thinking')]),
  b("OpenAI isn't listed.", 'card', str='NOT LISTED YET', color='gold', bg='void'),
  b("Reportedly, an IPO has been pushed to the first half of 2027.", 'card', str='IPO: FIRST HALF OF 2027', sub='REPORTEDLY PUSHED BACK', color='gold', bg='void', src=FT),
  b("But if it lists, index providers are changing their rules so mega-IPOs can join indexes faster.", 'conv', br='none', at=['lists'], src=NAS,
    then=dict(k='card', str='RULES ARE CHANGING', sub='SO MEGA-IPOS CAN JOIN INDEXES FASTER', color='gold', bg='void')),
  b("Nasdaq has a fast-entry rule for the very largest listings.", 'card', str='NASDAQ-100 FAST ENTRY', sub='FOR THE VERY LARGEST IPOS', color='blue', bg='void', src='Source: Nasdaq'),
  b("CRSP's rules would add some mega-IPOs within days.", 'card', str='CRSP: WITHIN DAYS', sub='FOR SOME MEGA-IPOS', color='blue', bg='void', src=NAS),
  b("Providers also limit the starting weight.", 'conv', br='none', at=[], cap='LIMITED STARTING WEIGHT', src=NAS),
  b("So here's my inference, and I'm flagging it as mine:", 'card', str='MY INFERENCE', sub='NOT A SOURCED FACT', color='gold', bg='bank'),
  b("if you hold broad index funds, which a lot of retirement accounts do, you could end up owning a slice of it.", 'flow', br='none',
    nodes=[dict(l='YOU', ic='person', c='blue'), dict(l='YOUR INDEX FUND', ic='fund', c='gold'), dict(l='A NEW LISTING?', ic='question', c='red')],
    edges=[dict(a=0, b=1, label='HOLD', c='blue'), dict(a=1, b=2, label='COULD OWN', c='gold')]),
  b("Not automatically.", 'card', str='NOT AUTOMATICALLY', color='red', bg='void'),
  b("It depends on the index and where the company lists.", 'card', str=['DEPENDS ON THE INDEX', 'AND WHERE IT LISTS'], color='cream', bg='void'),
  b("I'm not telling you that's good or bad.", 'face', w='HOST', set='office', expr='neutral'),
  b("I'm telling you to check.", 'card', str='CHECK WHAT YOU OWN', color='gold', bg='street', mood='dusk'),
 ]),
]
