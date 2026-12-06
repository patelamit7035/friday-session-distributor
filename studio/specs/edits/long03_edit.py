ID = "long03-claude-ko-employee-kaise-banaye"
R7 = 'spec:reel07-ai-ne-funnel-banaya-galti-maine-pakdi.json'
SOURCES = [
 ('reel03_words.json', 3398, 3416.4), ('reel03_g1.json', 3416.4, 3425.8), ('reel03_words.json', 3425.8, 3438),
 ('reel03_g2.json', 3438, 3455.9), ('reel03_words.json', 3455.9, 3505),
 ('long03_2802.json', 2802, 2837),
 ('long03_3301.json', 3301, 3315.3), ('long03g_3313.json', 3315.3, 3330),
 ('long03_1990.json', 1988, 2005), ('jsonl', 2016, 2019.9), ('long03_1990.json', 2019.9, 2034),
 ('long03_6830.json', 6830, 6854.75), ('long03g_6853.5.json', 6854.75, 6857.6), ('reel10_gap_words.json', 6857.6, 6871),
 ('long03_6713.json', 6713, 6733.0), ('long03g_6732.json', 6733.0, 6744.2), ('long03_6713.json', 6744.2, 6765.5),
 ('long03g_6764.json', 6765.5, 6770.1), ('long03_6713.json', 6770.1, 6785),
 (R7, 3860, 3923), ('reel07b_words.json', 4124, 4136),
 ('long03_6990.json', 6990, 7002.8), ('long03g_7002.5.json', 7002.8, 7007.9), ('long03_6990.json', 7007.9, 7015.5),
 ('long03g_7015.json', 7015.5, 7018.72), ('long03_6990.json', 7046, 7066)]
SPANS = [
 (3416.36, 3418.02), (3424.74, 3427.30),                      # cold open
 (3401.95, 3415.45), (3446.45, 3459.46),                      # ch1 ready prompt
 (3427.45, 3443.10), (2818.70, 2834.40),                      # ch2 do cheezein
 (3459.46, 3479.40), (3304.80, 3315.60), (3492.70, 3497.90),  # ch3 reference
 (1989.95, 2003.60), (2016.80, 2033.20),                      # ch4 developer
 (6837.05, 6870.85),                                          # ch5 bol ke
 (6717.05, 6779.60),                                          # ch6 live demo
 (3864.95, 3906.55), (3913.35, 3922.60),                      # ch7 review
 (4126.45, 4129.95), (4131.30, 4133.30), (4134.95, 4135.60),  # ch8 supervisor
 (6994.85, 7018.70), (7047.10, 7058.25),                      # ch9 one claude
]
CUTS = [(6732.65, 6734.75), (6839.90, 6844.70), (6713.0, 6717.0), (6780.0, 6790.0), (3877.0, 3878.8)]
FIX = {'cloud': 'Claude', 'klod': 'Claude', 'klor': 'Claude', 'pramt': 'prompt', 'promt': 'prompt', 'pront': 'prompt',
 'karenga': 'karega', 'balab': 'matlab', 'barh': 'but', 'sem': 'same', 'devlopar': 'developer', 'riserch': 'research',
 'bez': 'base', 'aaidiya': 'idea', 'ejansi': 'agency', 'onar': 'owner', 'plas': 'plus', 'banaaega': 'banayega',
 'veediyos': 'videos', 'insrakshan': 'instruction', 'diphrens': 'difference', 'kontekst': 'context', 'bes': 'base',
 'parasan': 'person', 'haayar': 'hire', 'saajri': 'salary', 'jagot': 'zarurat', 'beena': 'bina', 'sikhen': 'seekhe', 'vaheen': 'wahi',
 'valued': 'valid', 'aapak': 'aap', 'doonna': 'dena', 'chaahta': 'chahta', 'chaahte': 'chahte', 'jonon': 'dono',
 'saahie': 'chahiye', 'jaae': 'doon', 'hoge': 'bataoge', 'dedega': 'de dega', 'dedo': 'de do', 'dedoge': 'de doge',
 'bolke': 'bol ke', 'bad': 'but', 'deetel': 'detail', 'banaao': 'banao', 'phataale': 'pata ho,', 'paaoonge': 'paoge.',
 'sikhne': 'seekhne', 'sikhe': 'seekhe', '-kya': 'kya', 'hoon,': 'hoon,', 'cheed': 'cheez', 'taaitals': 'titles', 'bonass': 'bonuses', 'vidiyo': 'videos', 'ed': 'add', 'banaaoge': 'banaoge',
 'eje': 'ek', 'edita': 'editor', 'poorn': 'person', 'sazri': 'salary', 'parasand': 'person', 'lik': 'likh', 'humara': 'humara', 'bataoge,': 'bataoge,', 'hamne': 'humne', 'hamein': 'humein', 'Hamne': 'Humne'}
WORDFIX = {6845.06: None, 6837.72: 'kar raha', 3452.94: 'bataya', 3495.48: 'dega,', 3495.70: None, 3308.04: 'utna', 3308.70: None,
 6848.80: 'ho,', 7008.46: 'ads', 3889.71: ['99', 'rupees'], 3438.66: None, 7018.38: 'dena hai.', 2823.88: 'FunnelOS', 2824.06: 'ke',
 2825.86: 'karne', 2826.16: 'hain,', 3414.86: 'alag.', 3435.04: 'FunnelOS', 3435.28: None, 2824.66: ['kya', 'features'], 2825.10: None, 2825.26: None,
 2825.52: None, 2825.68: 'use', 2828.04: 'FunnelOS', 2828.20: 'ke', 2832.20: 'aap',
 1994.56: 'example', 1995.64: 'batata', 2016.86: 'Uske', 2017.98: 'honi', 6850.02: 'likh',
 7011.12: 'funnel', 7011.42: 'bhi', 7014.40: None, 7019.64: 'month.',
 6714.82: 'add', 6763.00: 'chahte', 6763.26: 'ho,', 2808.60: 'doon,', 3426.08: 'GOAL'}
ADD = []
CLAMP_LONG = True
EMPH = {'claude': 'accent', 'prompt': 'bad', 'goal': 'accent', 'features': 'accent', 'feature': 'accent',
 'reference': 'accent', 'context': 'accent', 'competitor': 'accent', 'developer': 'accent', 'research': 'accent',
 'bol': 'accent', 'likh': 'bad', 'course': 'accent', 'publish': 'good', 'live': 'good', 'review': 'accent',
 'galat': 'bad', 'sahi': 'good', 'supervisor': 'accent', 'nahi': 'bad', 'same': 'bad', 'detail': 'accent',
 'thumbnail': 'accent', 'bonus': 'accent', 'salary': 'bad', 'instruction': 'accent', 'funnelos': 'accent'}
SL = {"content": [0, 250, 1470, 650]}
def B(t, end, typ, **k):
    d = {"t": t, "end": end, "type": typ}; d.update(k); return d
G = "graphic"
SPEC = {
 "sourceLayout": SL,
 "style": {"faceCenter": [0.5, 0.42]},
 "hook": {"text": "Prompt ki zarurat hi nahi", "highlight": ["nahi"], "highlightColor": "bad",
          "duration": 3.0, "position": "top", "size": 110},
 "hookMontage": {"ranges": [[3878.85, 3880.35], [6775.05, 6779.60], [4131.30, 4133.30]], "afterT": 3427.2,
                 "label": "IS VIDEO MEIN", "title": "AI se kaam karwane ka sahi tareeka", "layout": "face"},
 "lowerThird": {"t": 3402.2, "name": "Amit Patel", "title": "One-Person System | Claude + FunnelOS", "duration": 5},
 "chapters": [
   {"t": 3401.95, "title": "Ready prompt kyun kaam nahi karta", "duration": 1.9},
   {"t": 3427.45, "title": "Sirf 2 cheezein: kya chahiye + features", "duration": 1.9},
   {"t": 3459.56, "title": "Jitna reference, utna achha kaam", "duration": 1.9},
   {"t": 1989.95, "title": "Claude ko developer ki tarah brief karo", "duration": 1.9},
   {"t": 6837.05, "title": "Type nahi, bol ke instruction do", "duration": 1.9},
   {"t": 6717.05, "title": "Live: ek instruction se poora course", "duration": 1.9},
   {"t": 3864.95, "title": "AI ka kaam review karo", "duration": 1.9},
   {"t": 6994.85, "title": "Ek Claude, teen logon ka kaam", "duration": 1.9},
 ],
 "layouts": [{"t": 3416.36, "layout": "face"}],
 "beats": [
   # cold open
   B(3424.80, 3425.90, "face", zoom=1.25),
   B(3426.25, 3427.30, "icon", layout=G, icon="Target", label="Claude GOAL pe kaam karta hai", color="accent"),
   # ch1
   B(3402.02, 3405.50, "icon", icon="Package", label="Ready prompt pack", sub="banana bahut easy", color="accent"),
   B(3405.60, 3407.60, "warning", text="Sabke liye kaam nahi karega", icon="Ban"),
   B(3407.94, 3409.20, "keyword", text="Sabka requirement alag", color="accent"),
   B(3409.36, 3415.40, "compare", layout=G, left={"title": "Doctor", "items": [{"text": "Website chahiye", "t": 3410.06}]},
       right={"title": "Real estate", "items": [{"text": "Automation chahiye", "t": 3412.66}]}),
   B(3446.50, 3450.70, "icon", icon="Globe", label="Website chahiye?", sub="par website mein kya chahiye?"),
   B(3450.94, 3454.90, "flow", layout=G, title="Same prompt = same website", items=[
       {"text": "Ek prompt", "icon": "FileText", "t": 3451.30}, {"text": "Sabki website", "icon": "Copy", "t": 3453.46},
       {"text": "SAME", "icon": "CircleX", "t": 3454.24, "color": "bad"}]),
   B(3455.10, 3459.30, "chips", mode="compact", items=[
       {"text": "Real estate site", "icon": "Building", "t": 3455.76}, {"text": "Aapki site", "icon": "Globe", "t": 3457.76}]),
   # ch2
   B(3427.56, 3428.70, "icon", icon="Target", label="Aapka main goal kya hai?", color="accent"),
   B(3428.84, 3431.40, "warning", text="Koi prompt nahi dena", icon="Ban"),
   B(3431.72, 3437.50, "list", layout=G, title="Sirf 2 cheezein", items=[
       {"text": "Mujhe kya chahiye", "icon": "Target", "t": 3431.72}, {"text": "Features pata hon", "icon": "ListChecks", "t": 3433.14}]),
   B(3438.00, 3440.90, "flow", layout=G, title="Bas itna batao", items=[
       {"text": "Goal", "icon": "Target", "t": 3438.18}, {"text": "Features", "icon": "ListChecks", "t": 3438.56},
       {"text": "Bana ke dega", "icon": "Bot", "t": 3440.24, "color": "good"}]),
   B(3441.28, 3442.85, "face", zoom=1.25),
   B(2818.74, 2823.30, "keyword", text="Mujhe kya automation karna hai", icon="Workflow", color="accent"),
   B(2823.42, 2826.70, "icon", icon="ListChecks", label="Kaun se features use karne hain"),
   B(2826.76, 2827.30, "face", zoom=1.3),
   B(2827.34, 2831.95, "chips", layout=G, title="Ye 2 cheezein pata hain?", items=[
       {"text": "Features", "icon": "ListChecks", "t": 2828.04}, {"text": "Kya karna hai", "icon": "Target", "t": 2829.54}]),
   B(2832.08, 2834.10, "icon", layout=G, icon="Bot", label="Claude karke de dega", color="good"),
   # ch3
   B(3459.56, 3462.70, "keyword", text="Isse better kya hai?", color="accent"),
   B(3462.78, 3467.60, "icon", icon="Link", label="Competitor ka link do", sub="jo aapko achha lagta hai", color="accent"),
   B(3467.76, 3470.10, "face", zoom=1.22),
   B(3470.16, 3475.60, "compare", layout=G, left={"title": "Copy karo", "items": [
       {"text": "Layout", "t": 3471.18}, {"text": "Branding", "t": 3472.80}]},
       right={"title": "Copy mat karo", "items": [{"text": "Content", "t": 3474.74}]}),
   B(3475.60, 3479.40, "icon", icon="FileText", label="Content ke liye", sub="apna reference do"),
   B(3304.86, 3306.80, "keyword", text="Zyada se zyada reference", color="accent"),
   B(3306.84, 3309.60, "stat", layout=G, value="Reference", label="jitna zyada, utna achha kaam", icon="TrendingUp", color="good"),
   B(3309.68, 3313.40, "compare", layout=G, left={"title": "Reference nahi", "items": [{"text": "Kaam hoga, achha nahi", "t": 3310.38}]},
       right={"title": "Reference hai", "items": [{"text": "Achha kaam", "t": 3313.60}]}),
   B(3492.76, 3495.80, "keyword", layout=G, text="Jitna context, utna achha", icon="TrendingUp", color="good"),
   B(3495.90, 3497.90, "icon", icon="MessageSquareText", label="Context chahiye", sub="prompt nahi", color="accent"),
   # ch4
   B(1990.00, 1993.90, "keyword", text="Poora detail instruction", icon="ClipboardList", color="accent"),
   B(1993.96, 1996.40, "face", zoom=1.22),
   B(1996.48, 2001.80, "icon", layout=G, icon="UserRound", label="Developer aapke saath baitha hai", sub="\"mujhe website bana do\""),
   B(2001.80, 2004.10, "keyword", text="Woh kaise banayega?", icon="CircleQuestionMark", color="bad"),
   B(2016.86, 2023.60, "list", layout=G, title="Developer ko kya batate ho", items=[
       {"text": "Andar kya hona chahiye", "icon": "ListChecks", "t": 2017.46}, {"text": "Doosre kya kar rahe: research", "icon": "Search", "t": 2018.94},
       {"text": "Idea leke banao", "icon": "Lightbulb", "t": 2022.06}]),
   B(2023.72, 2028.90, "chips", mode="compact", items=[
       {"text": "Developer", "icon": "Code", "t": 2024.50}, {"text": "Agency owner", "icon": "Building", "t": 2025.40}]),
   B(2028.96, 2031.60, "keyword", layout=G, text="Same brief Claude ko", icon="Bot", color="accent"),
   # ch5
   B(6837.10, 6839.50, "compare", left={"title": "Likh ke", "items": [{"text": "nahi", "t": 6838.06}]},
       right={"title": "Bol ke", "items": [{"text": "haan", "t": 6838.78}]}),
   B(6844.74, 6848.80, "icon", icon="Mic", label="Claude mein bhi", sub="bol ke instruction de sakte ho", color="accent"),
   B(6849.20, 6854.40, "compare", layout=G, left={"title": "Likh ke", "items": [{"text": "Short", "t": 6850.02}]},
       right={"title": "Bol ke", "items": [{"text": "Bahut difference", "t": 6852.14}]}),
   B(6857.70, 6860.50, "icon", layout=G, icon="Mic", label="Bol ke = zyada detail", color="good"),
   B(6860.60, 6862.00, "face", zoom=1.25),
   B(6862.12, 6863.90, "icon", icon="ListChecks", label="Saari cheez detail mein"),
   B(6864.10, 6866.20, "icon", icon="Bot", label="Claude usi pe kaam karta hai"),
   B(6866.36, 6870.85, "keyword", layout=G, text="Claude ko chahiye: CONTEXT", icon="MessageSquareText", color="accent"),
   # ch6
   B(6717.12, 6723.10, "icon", icon="FolderOpen", label="Saare videos", sub="ek folder mein"),
   B(6723.74, 6732.10, "flow", layout=G, title="Ek instruction", items=[
       {"text": "Videos", "icon": "Video", "t": 6721.28}, {"text": "Course", "icon": "GraduationCap", "t": 6722.22},
       {"text": "FunnelOS LMS", "icon": "LayoutDashboard", "t": 6724.72}, {"text": "Connector", "icon": "Plug", "t": 6728.20}]),
   B(6732.70, 6743.00, "face", zoom=1.15),
   B(6743.08, 6750.10, "list", layout=G, title="Course mein", items=[
       {"text": "Title", "icon": "Type", "t": 6743.44}, {"text": "Bonus PDFs", "icon": "FileText", "t": 6744.38},
       {"text": "Bonus / resource section", "icon": "FolderOpen", "t": 6748.46}]),
   B(6750.80, 6758.70, "list", layout=G, title="Videos", items=[
       {"text": "Upload", "icon": "Upload", "t": 6752.76}, {"text": "Title", "icon": "Type", "t": 6753.56},
       {"text": "Grouping", "icon": "Layers", "t": 6755.92}, {"text": "Kaise use karna hai", "icon": "CircleQuestionMark", "t": 6757.24}]),
   B(6758.96, 6762.10, "icon", icon="Image", label="Thumbnail bhi", color="accent"),
   B(6762.24, 6765.20, "keyword", layout=G, text="Achha thumbnail bana do", icon="Image", color="accent"),
   B(6770.20, 6773.00, "icon", icon="Type", label="Course ka naam"),
   B(6773.00, 6779.35, "flow", layout=G, title="Aur phir", items=[
       {"text": "Saare videos add", "icon": "Video", "t": 6773.48}, {"text": "Course live", "icon": "Radio", "t": 6776.10},
       {"text": "Publish", "icon": "Rocket", "t": 6777.90, "color": "good"}]),
   # ch7
   B(3865.01, 3866.40, "icon", icon="Bot", label="AI sab kuch karke dega"),
   B(3866.45, 3869.10, "compare", left={"title": "Sahi", "items": [{"text": "kya kiya", "t": 3867.51}]},
       right={"title": "Galat", "items": [{"text": "kya kiya", "t": 3868.41}]}),
   B(3869.11, 3870.75, "keyword", layout=G, text="Aapka kaam: REVIEW", icon="Eye", color="accent"),
   B(3870.79, 3876.50, "list", layout=G, title="Check karo", items=[
       {"text": "Finance mein product add hua?", "icon": "Square", "t": 3871.55, "color": "bad"}]),
   B(3878.93, 3880.30, "warning", text="Product create nahi kiya", icon="CircleX"),
   B(3881.31, 3885.40, "icon", icon="MessageSquareText", label="Humne ye bola hi nahi tha", color="bad"),
   B(3885.60, 3891.50, "flow", layout=G, title="Jo bolna tha", items=[
       {"text": "Finance mein product", "icon": "Package", "t": 3885.79}, {"text": "Create karo", "icon": "CirclePlus", "t": 3888.25},
       {"text": "Rs 99 add karo", "icon": "IndianRupee", "t": 3889.71}]),
   B(3894.89, 3897.55, "face", zoom=1.25),
   B(3897.61, 3906.50, "list", layout=G, title="2 galtiyan pakdi", items=[
       {"text": "Finance product: nahi bana", "icon": "Square", "t": 3897.61, "color": "bad"},
       {"text": "Payment gateway: kaunsa?", "icon": "Square", "t": 3902.41, "color": "bad"}]),
   B(3913.39, 3916.25, "icon", icon="CreditCard", label="2-3 payment gateway?"),
   B(3916.29, 3919.10, "keyword", layout=G, text="Batana padega: kaunsa connect karo", icon="CreditCard", color="accent"),
   B(3919.18, 3922.25, "keyword", layout=G, text="Aap bologe, tab pata chalega", icon="Mic", color="accent"),
   # ch8
   B(4126.52, 4128.30, "icon", icon="MessageSquareText", label="Simple instruction do"),
   B(4128.38, 4129.70, "keyword", layout=G, text="Aap SUPERVISOR ho", icon="UserCheck", color="accent"),
   B(4131.38, 4132.98, "icon", icon="Bot", label="Claude aapke liye kaam karega", color="good"),
   B(4134.98, 4135.60, "face", zoom=1.3),
   # ch9
   B(6994.90, 6998.80, "icon", icon="Bot", label="Claude ka plan", sub="jo aapne liya hua hai"),
   B(6998.94, 7002.40, "icon", icon="UserPlus", label="Ek person hire kiya", color="accent"),
   B(7002.88, 7016.90, "list", layout=G, title="Wahi ek person", items=[
       {"text": "Video edit", "icon": "Clapperboard", "t": 7003.38}, {"text": "Ads chalana", "icon": "Megaphone", "t": 7008.46},
       {"text": "Funnel create", "icon": "Workflow", "t": 7011.12}]),
   B(7017.00, 7018.70, "keyword", text="Usko salary deni padegi", icon="Wallet", color="bad"),
   B(7047.16, 7051.00, "keyword", layout=G, text="Seekhne ki zarurat nahi", icon="GraduationCap", color="good"),
   B(7051.24, 7054.00, "icon", icon="ListChecks", label="Bas features pata hone chahiye", color="accent"),
   B(7054.06, 7059.70, "quote", layout=G, text="Features nahi pata, toh instruction nahi de paoge", items=[{"text": "Features"}, {"text": "instruction"}]),
 ],
 "endScreen": {"title": "Claude ko apna employee banao", "text": "Free webinar ka link description mein", "duration": 8},
 "thumbnail": {"t": 3458.0, "title": "Prompt Pack Mat Khareedo", "highlight": ["Mat"], "subtitle": "Claude se kaam karwane ka sahi tareeka", "icon": "Ban"},
}
