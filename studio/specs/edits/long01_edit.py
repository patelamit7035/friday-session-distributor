ID = "long01-meta-ads-claude-system"
SOURCES = [
 ('long01_4168.json',4168,4250), ('reel01_04_words.json',4250,4309.5), ('jsonl',4309.5,4330.5),
 ('reel01_04_words.json',4330.5,4361.5), ('jsonl',4361.5,4381.9), ('reel01_04_words.json',4381.9,4388),
 ('long01_4388.json',4388,4401.7), ('jsonl',4401.7,4404.3), ('reel01_04_words.json',4404.3,4465),
 ('long01_4486.json',4486,4521.5), ('long01_g4521.json',4521.5,4534.4), ('long01_4486.json',4534.4,4552),
 ('long01_5122.json',5122,5165.5), ('long01_g5165.json',5165.5,5170.3), ('long01_5122.json',5170.3,5192),
 ('long01_8368.json',8368,8387.5), ('long01_g8387.json',8387.5,8400), ('long01_10675.json',10675,10712)]
SPANS = [
 (4172.40, 4178.38), (4181.20, 4182.80), (4183.30, 4188.35), (4191.00, 4192.60),   # cold open
 (4188.45, 4190.80), (4193.00, 4197.62),                              # ch1 rest
 (4226.50, 4237.10), (4238.30, 4250.50),                              # instruction
 (4295.60, 4307.30), (4309.80, 4330.42),                              # aapka kaam vs claude
 (4330.70, 4363.40),                                                  # video fatigue loop
 (4367.20, 4399.90),                                                  # set once + report
 (4424.30, 4435.15), (4436.05, 4439.50), (4445.95, 4459.20),          # winners + 3 din
 (4401.73, 4419.00), (4500.85, 4519.60), (4519.80, 4547.62),          # angle + mobile
 (5129.00, 5136.40), (5139.00, 5141.32), (5145.35, 5154.40), (5161.00, 5184.00),  # audience
 (8375.45, 8400.0),                                                   # low budget
 (10692.30, 10694.05), (10699.95, 10707.05),                          # closer
]
CUTS = [(4380.30, 4381.90), (4307.35, 4308.4), (4431.70, 4432.0), (4446.50, 4447.25), (4454.25, 4455.95),
        (4507.25, 4508.20), (5177.90, 5179.30), (8381.60, 8382.90), (10700.15, 10700.30), (10701.05, 10701.22),
        (10704.05, 10704.22), (4348.25, 4348.40)]
FIX = {'laast':'last','add':'ad','chalaana':'chalana','aajaaega':'aa jayega','karenga':'karega','hamne':'humne',
 'cheeze':'cheezein','joona':'chunna','oriyens':'audience','paach':'paanch','veek':'week','staart':'start','vyoo':'view',
 'atometikli':'automatically','kriet':'create','kriyet':'create','neks':'next','kanti':'continuously','kyoo':'queue',
 'aptimaaj':'optimize','kud':'khud','beechega':'bhejega','Q':'queue','jagoti':'zarurat','jalaana':'chalana','bodi':'bol',
 'dooga':'doonga','-kya':'kya','cloud':'Claude','meta':'Meta','-add':'ads','sum':'se','scrapping':'scraping',
 'Scrapping':'scraping','taap':'type','ODS':'audience','bahuti':'bahut','chaahega':'chahiye','ophar':'offer',
 'ritarn':'return','pharak':'farak','chalaae':'chalaye','klori':'Claude','tin':'teen','jaada':'zyada','chaahte':'chahte',
 'alaava':'alawa','apka':'aapka','rahe':'rahe'}
WORDFIX = {4228.80:'set', 4247.18:'but', 4297.36:None, 4322.52:'raha', 4322.58:'hai,', 4346.30:'karega,',
 4348.76:'rahega,', 4355.40:'raha,', 4315.42:'lookalike', 4315.62:None, 4385.60:None, 4398.06:'cheez',
 4504.46:'par', 4533.50:None, 4540.32:'abhi', 5162.52:'apni', 5163.04:'business', 5170.30:'ke', 5176.84:'lookalike',
 5177.06:None, 8376.36:'10-15', 8376.66:None, 8377.04:'hazaar', 8385.50:'add', 8382.92:'But', 4431.74:None,
 4455.40:None, 4361.34:'toh', 4394.68:'unke', 4313.38:'chunna', 4235.26:'kaisa'}
ADD = [[8387.92, 8388.40, 'agar']]
EMPH = {'claude':'accent','best':'good','result':'good','band':'bad','publish':'accent','optimize':'accent','instruction':'accent',
 'important':'accent','website':'accent','pixel':'accent','lookalike':'accent','interest':'accent','review':'accent',
 'off':'bad','on':'good','conversion':'bad','queue':'accent','report':'accent','winners':'good','angle':'accent',
 'mobile':'accent','scraping':'accent','category':'accent','budget':'accent','return':'good','offer':'accent','oto':'accent',
 'week':'accent','teen':'accent','din':'accent','problem':'bad','targeted':'good','automatically':'accent','system':'accent'}
SL = {"content": [0, 250, 1470, 650]}
WB1 = [180, 350, 720, 300]
WB2 = [175, 360, 700, 310]
WB3 = [200, 340, 760, 300]
def B(t, end, typ, **k):
    d = {"t": t, "end": end, "type": typ}; d.update(k); return d
G = "graphic"
SPEC = {
 "sourceLayout": SL,
 "style": {"faceCenter": [0.5, 0.42]},
 "hook": {"text": "2 mahine se ek bhi ad nahi banaya", "highlight": ["ad nahi banaya"], "highlightColor": "bad",
          "duration": 3.0, "position": "top", "size": 104},
 "hookMontage": {"ranges": [[4353.54, 4356.55], [4449.50, 4451.65], [4535.28, 4538.10]], "afterT": 4192.4,
                 "label": "IS VIDEO MEIN", "title": "Aapka kaam vs Claude ka kaam", "layout": "face"},
 "lowerThird": {"t": 4193.2, "name": "Amit Patel", "title": "One-Person System | Meta Ads + AI", "duration": 5},
 "chapters": [
   {"t": 4238.30, "title": "Sabse important: aapka instruction", "duration": 1.9},
   {"t": 4295.60, "title": "Aapka kaam vs Claude ka kaam", "duration": 1.9},
   {"t": 4330.70, "title": "Video kyun thak jaata hai", "duration": 1.9},
   {"t": 4367.20, "title": "Ek baar set karo, daily report lo", "duration": 1.9},
   {"t": 4424.30, "title": "Winner + 3 din ka rule", "duration": 1.9},
   {"t": 4401.73, "title": "Mera kaam: sirf ANGLE batana", "duration": 1.9},
   {"t": 4519.80, "title": "Mobile se bol ke ad", "duration": 1.9},
   {"t": 5129.00, "title": "Audience kahan se laaye", "duration": 1.9},
   {"t": 8375.45, "title": "Kam budget? Ek hi ad", "duration": 1.9},
 ],
 "layouts": [
   {"t": 4172.40, "layout": "face"},
   {"t": 4312.60, "layout": "split", "rect": WB1},
   {"t": 4319.20, "layout": "face"},
   {"t": 4353.50, "layout": "split", "rect": WB2},
   {"t": 4356.70, "layout": "face"},
   {"t": 4379.20, "layout": "split", "rect": WB3},
   {"t": 4386.55, "layout": "face"},
 ],
 "beats": [
   B(4176.54, 4178.30, "icon", icon="CalendarX", label="2 mahine", sub="ek bhi ad create nahi kiya", color="bad"),
   B(4181.26, 4182.80, "keyword", text="Video bhi nahi banaya", color="bad"),
   B(4183.35, 4188.30, "flow", layout=G, title="Ab Claude khud karta hai", items=[
       {"text": "Banata", "icon": "Sparkles", "t": 4184.50}, {"text": "Publish", "icon": "Send", "t": 4185.52},
       {"text": "Band", "icon": "PowerOff", "t": 4186.56, "color": "bad"}, {"text": "Optimize", "icon": "TrendingUp", "t": 4187.34, "color": "good"}]),
   B(4191.00, 4192.60, "keyword", layout=G, text="Best result", icon="Trophy", color="good"),
   B(4188.50, 4189.80, "face", zoom=1.22),
   B(4193.06, 4194.90, "icon", icon="TrendingUp", label="Pehle se better", sub="result", color="good"),
   B(4195.06, 4197.60, "icon", icon="Target", label="Targeted audience", color="accent"),
   B(4226.54, 4229.30, "keyword", layout=G, text="Aapko kuch nahi karna", sub="ek baar set karo", color="accent"),
   B(4229.84, 4231.60, "icon", icon="Bot", label="Claude khud karega"),
   B(4232.00, 4233.20, "face", zoom=1.25),
   B(4233.32, 4237.00, "list", layout=G, title="Daily report", items=[
       {"text": "Kya chal raha hai", "t": 4234.64}, {"text": "Kaisa chal raha hai", "t": 4235.26}, {"text": "Sahi ya galat", "t": 4235.96}]),
   B(4239.20, 4240.10, "face", zoom=1.25),
   B(4241.12, 4246.70, "flow", layout=G, title="Aapke instruction ke base pe", items=[
       {"text": "Ad chalayega", "icon": "Megaphone", "t": 4242.62}, {"text": "Videos", "icon": "Video", "t": 4243.26},
       {"text": "Images", "icon": "Image", "t": 4244.22}]),
   B(4247.56, 4250.50, "keyword", layout=G, text="Instruction sabse important", icon="MessageSquareText", color="accent"),
   B(4297.40, 4307.30, "list", layout=G, title="Aapka kaam (sirf ek baar)", items=[
       {"text": "Website", "icon": "Globe", "t": 4297.70}, {"text": "Landing page", "icon": "LayoutTemplate", "t": 4298.84},
       {"text": "Thank you page", "icon": "PartyPopper", "t": 4301.38}, {"text": "Pixel", "icon": "Code", "t": 4303.92}]),
   B(4309.84, 4312.50, "icon", icon="Megaphone", label="Ad chalana", sub="ab Claude ka kaam"),
   B(4312.72, 4319.10, "chips", mode="compact", items=[
       {"text": "Interest", "t": 4312.72}, {"text": "Lookalike", "t": 4315.42}, {"text": "Custom", "t": 4316.88}]),
   B(4319.30, 4327.80, "list", layout=G, title="Claude ka kaam", items=[
       {"text": "Videos banana", "icon": "Clapperboard", "t": 4319.74}, {"text": "Kaunsa video chal raha: review", "icon": "Eye", "t": 4321.32},
       {"text": "Flop video OFF", "icon": "PowerOff", "t": 4325.54, "color": "bad"}, {"text": "Winner video ON", "icon": "Power", "t": 4329.00}]),
   B(4327.90, 4330.40, "keyword", layout=G, text="Ye sab Claude", icon="Bot", color="good"),
   B(4331.08, 4333.00, "icon", icon="Clapperboard", label="4-5 videos", sub="aapne bana ke diye"),
   B(4334.14, 4338.10, "stat", layout=G, value="10 din", label="mein video thak jaata hai", sub="ek week ya 10 din", icon="CalendarClock", color="bad"),
   B(4338.34, 4344.40, "flow", layout=G, title="Video fatigue", items=[
       {"text": "Zyada log dekh chuke", "icon": "Users", "t": 4338.60}, {"text": "Views band", "icon": "EyeOff", "t": 4341.42, "color": "bad"},
       {"text": "Conversion nahi", "icon": "TrendingDown", "t": 4343.62, "color": "bad"}]),
   B(4344.52, 4347.20, "icon", icon="RefreshCw", label="Automatically", sub="naya video create", color="good"),
   B(4348.92, 4353.40, "keyword", layout=G, text="Har ad set mein 3 videos", icon="Layers", color="accent"),
   B(4355.86, 4356.60, "warning", text="Flop video OFF", icon="VideoOff"),
   B(4356.78, 4361.00, "flow", layout=G, title="Loop chalta rehta hai", items=[
       {"text": "Flop OFF", "icon": "VideoOff", "t": 4356.78, "color": "bad"}, {"text": "Naya video", "icon": "Sparkles", "t": 4357.88, "color": "good"},
       {"text": "Queue full", "icon": "ListVideo", "t": 4360.36}]),
   B(4361.56, 4363.40, "keyword", text="Poora system", color="accent"),
   B(4368.50, 4373.40, "chips", layout=G, title="Bas ek baar set karo", items=[
       {"text": "Pixel", "icon": "Code", "t": 4369.00}, {"text": "Landing page", "icon": "LayoutTemplate", "t": 4369.96},
       {"text": "Thank you page", "icon": "PartyPopper", "t": 4370.90}]),
   B(4374.00, 4375.20, "keyword", text="Dekhna hi nahi", color="good"),
   B(4375.46, 4378.60, "icon", layout=G, icon="Bot", label="Optimize: khud", sub="sab kuch Claude karega", color="accent"),
   B(4382.32, 4386.40, "chips", mode="compact", items=[{"text": "Morning", "icon": "Sun", "t": 4382.32}, {"text": "Evening", "icon": "Moon", "t": 4383.96}]),
   B(4386.64, 4399.40, "list", layout=G, title="Daily report mein", items=[
       {"text": "Kitne ads chale", "icon": "ChartColumn", "t": 4389.28}, {"text": "Kitne ads working", "icon": "Activity", "t": 4391.34},
       {"text": "Kitne videos queue mein", "icon": "ListVideo", "t": 4393.24}, {"text": "Sab batata rahega", "icon": "Bell", "t": 4397.62}]),
   B(4424.32, 4428.20, "icon", icon="Activity", label="Status", sub="kahan, kitna chala"),
   B(4428.46, 4431.60, "icon", icon="Clapperboard", label="Kis video pe kitna spend"),
   B(4432.64, 4435.15, "keyword", layout=G, text="Winners", icon="Trophy", color="good"),
   B(4436.08, 4439.50, "icon", icon="Target", label="Target lead cost", sub="pehle se set"),
   B(4446.00, 4448.40, "warning", text="Target se upar?"),
   B(4449.52, 4452.70, "stat", layout=G, value="3 din", label="wait karega", sub="1 din mein decision nahi", icon="CalendarClock", color="accent"),
   B(4453.46, 4459.20, "flow", layout=G, title="3 din ka rule", items=[
       {"text": "3 din wait", "icon": "CalendarClock", "t": 4453.46}, {"text": "Cost kam nahi hui?", "icon": "TrendingDown", "t": 4456.10, "color": "bad"},
       {"text": "Ad OFF", "icon": "PowerOff", "t": 4458.42, "color": "bad"}]),
   B(4402.06, 4404.80, "icon", icon="CircleCheck", label="Already best chal raha", color="good"),
   B(4404.88, 4408.40, "keyword", text="Dekhne ki zarurat nahi", color="accent"),
   B(4409.12, 4412.50, "keyword", layout=G, text="Sirf ANGLE", sub="mera kaam", icon="Compass", color="accent"),
   B(4416.92, 4417.90, "face", zoom=1.25),
   B(4412.60, 4416.90, "quote", layout=G, text="Next jitni bhi ads chalengi, is angle se chalni chahiye", items=[{"text": "angle"}, {"text": "ads"}]),
   B(4501.48, 4505.20, "icon", icon="MessageSquareText", label="Instruction", sub="is angle pe chalao"),
   B(4505.46, 4511.00, "chips", layout=G, title="Aap kya bechte ho?", items=[
       {"text": "Product", "icon": "Package", "t": 4506.60}, {"text": "Service", "icon": "Briefcase", "t": 4508.80}, {"text": "Kuch bhi", "icon": "Sparkles", "t": 4509.88}]),
   B(4511.42, 4514.60, "keyword", text="Angle chahiye", color="accent"),
   B(4515.18, 4519.60, "list", layout=G, title="Angle kya hai?", items=[
       {"text": "Kaunsi problem solve karte ho", "icon": "Puzzle", "t": 4515.18}, {"text": "Kya service hai", "icon": "Briefcase", "t": 4517.26},
       {"text": "Kya kaam karte ho", "icon": "Hammer", "t": 4518.34}]),
   B(4522.02, 4523.70, "icon", icon="Smartphone", label="Mobile se sab kuch"),
   B(4524.68, 4526.80, "icon", icon="Lightbulb", label="Bahar ho, idea aaya", color="accent"),
   B(4526.92, 4529.40, "keyword", text="Ye product sell karte hain", color="good"),
   B(4529.92, 4531.70, "icon", layout=G, icon="Mic", label="Bas bol do", sub="mobile pe", color="accent"),
   B(4531.86, 4532.70, "face", zoom=1.25),
   B(4532.72, 4534.95, "keyword", text="Features pata hone chahiye", color="accent"),
   B(4535.28, 4540.10, "flow", layout=G, title="Bol ke ad", items=[
       {"text": "Aap bolo", "icon": "Mic", "t": 4535.76}, {"text": "Claude banata", "icon": "Bot", "t": 4538.98},
       {"text": "Ad ready", "icon": "Rocket", "t": 4539.66, "color": "good"}]),
   B(4542.50, 4545.20, "chips", mode="compact", items=[{"text": "Laptop", "icon": "Laptop", "t": 4542.50}, {"text": "Mobile", "icon": "Smartphone", "t": 4543.90}]),
   B(4545.54, 4547.62, "keyword", layout=G, text="Bas Claude chahiye", icon="Bot", color="accent"),
   B(5129.06, 5132.40, "icon", icon="Users", label="Lead ke liye audience"),
   B(5132.60, 5136.40, "icon", layout=G, icon="Megaphone", label="Method 1: Meta ads", sub="Meta ki targeting", color="accent"),
   B(5139.02, 5141.32, "icon", layout=G, icon="Database", label="Method 2: Scraping", color="accent"),
   B(5145.40, 5148.50, "icon", icon="Tags", label="Apni category", color="accent"),
   B(5148.90, 5154.40, "keyword", layout=G, text="Kaun aapka product khareedta hai?", color="accent"),
   B(5161.02, 5164.80, "icon", icon="Store", label="Business listings"),
   B(5164.90, 5171.70, "flow", layout=G, title="Audience ka raasta", items=[
       {"text": "Google My Business", "icon": "MapPin", "t": 5164.90}, {"text": "List nikalo", "icon": "Download", "t": 5167.22},
       {"text": "Custom audience", "icon": "Users", "t": 5169.44}, {"text": "Ad chalao", "icon": "Megaphone", "t": 5170.94}]),
   B(5172.08, 5173.90, "warning", text="Audience bahut kam"),
   B(5174.30, 5177.90, "icon", layout=G, icon="Copy", label="Better: Lookalike", sub="usi list se", color="good"),
   B(5179.72, 5184.00, "icon", icon="ThumbsUp", label="Achha kaam karega", color="good"),
   B(8375.48, 8377.80, "keyword", layout=G, text="10-15 hazaar budget?", icon="Wallet", color="accent"),
   B(8377.92, 8381.50, "compare", layout=G, left={"title": "2 ads", "items": [{"text": "Budget kam padega", "t": 8378.72}]},
       right={"title": "1 ad", "items": [{"text": "Ek hi chalao", "t": 8377.92}]}),
   B(8382.92, 8387.80, "flow", layout=G, title="Checkout pe add karo", items=[
       {"text": "Bump offer", "icon": "CirclePlus", "t": 8383.24}, {"text": "OTO", "icon": "Gift", "t": 8384.26},
       {"text": "Paisa wapas", "icon": "IndianRupee", "t": 8386.40, "color": "good"}]),
   B(8388.50, 8391.25, "icon", icon="Handshake", label="Closing ho ya na ho"),
   B(8391.32, 8393.05, "keyword", text="Farak nahi padega", color="good"),
   B(8393.14, 8395.40, "icon", icon="Wallet", label="Paisa return aata rahega", color="good"),
   B(8397.28, 8400.00, "keyword", layout=G, text="Ad ka paisa wapas", icon="RotateCcw", color="good"),
   B(10692.32, 10694.05, "keyword", layout=G, text="Mere liye sabse best", color="good"),
   B(10700.32, 10701.90, "icon", icon="RefreshCw", label="Meta mein change?"),
   B(10702.56, 10705.20, "keyword", text="Mujhe pata bhi nahi chalega", color="accent"),
   B(10705.38, 10707.05, "keyword", layout=G, text="Claude chala raha hai", icon="Bot", color="accent"),
 ],
 "endScreen": {"title": "Poora system live dekho", "text": "Free webinar ka link description mein", "duration": 8},
 "thumbnail": {"t": 4396.0, "title": "Ads AI chalata hai", "highlight": ["AI"], "subtitle": "Claude + Meta Ads", "icon": "Bot"},
}
