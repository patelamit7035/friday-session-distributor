ID = "long02-junk-leads-low-ticket-funnel"
R2 = 'spec:reel02.json'
SOURCES = [
 (R2, 5599, 5656.6), ('long02g_5656.json', 5656.6, 5660),
 ('long02_5670.json', 5674.9, 5705.6), ('long02g_5704.json', 5705.6, 5711.3), ('long02_5670.json', 5711.3, 5727.3),
 ('long02_5670.json', 5743.4, 5808),
 ('long02_7893.json', 7893, 7910.4), ('long02g_7910.5.json', 7910.4, 7920.78), ('long02_7893.json', 7920.78, 7936.42),
 ('long02g_7936.5.json', 7936.42, 7948.85), ('long02_7893.json', 7948.85, 8031.9), ('long02g_8031.5.json', 8031.9, 8043.6),
 ('long02_8045.json', 8045.9, 8082.3), ('long02g_8082.json', 8082.3, 8094.0), ('long02_8045.json', 8094.0, 8111.3),
 ('long02g_8111.5.json', 8111.3, 8124.9), ('long02g_8125.json', 8124.9, 8135.1), ('long02_8045.json', 8135.1, 8205),
 ('jsonl', 1710.5, 1719.0)]
SPANS = [
 (7922.28, 7923.82), (5804.05, 5807.12),                                           # cold open
 (5599.20, 5623.40), (5625.00, 5632.80), (5637.65, 5650.25), (5653.35, 5658.55),   # ch1 junk lead vs filter
 (5675.05, 5690.28), (5700.20, 5705.56), (5705.70, 5711.36), (5711.38, 5716.32),
 (5719.70, 5721.65), (5722.45, 5727.34),                                           # ch2 47 + 99 call
 (5743.45, 5767.79),                                           # ch3 thank you video script
 (5781.45, 5802.66),                                                               # ch4 referral
 (7894.70, 7905.62), (7910.45, 7921.70), (7925.95, 7932.05),   # ch5 webinar 9
 (7936.40, 7950.22), (7950.45, 7959.50),                                           # ch6 digital product
 (7965.25, 7970.90), (7972.80, 7977.96), (7978.90, 7984.80),                       # ch7 cross/up/down
 (7988.25, 7996.10), (7996.20, 8007.18), (8008.00, 8012.35), (8013.60, 8027.40),
 (8032.00, 8043.60), (8046.58, 8056.32),                                           # ch8 paid call
 (8082.40, 8093.95),                                                               # ch9 live first
 (8094.65, 8102.97), (1711.00, 1718.88), (8102.95, 8114.58), (8123.15, 8126.50),
 (8135.20, 8137.76),                                                               # ch10 bumps
 (8137.77, 8142.42), (8145.30, 8152.62), (8156.20, 8161.24),
 (8165.35, 8172.08), (8175.65, 8181.34), (8186.65, 8199.60),                       # ch11 OTO
]
CUTS = [(8010.50, 8011.50), (8158.50, 8159.90)]
MERGE_HYPHEN = True
CLAMP_LONG = True
FIX = {'roopeej': 'rupees', 'rupis': 'rupees', 'rupi': 'rupees', 'loopeej': 'rupees', 'karenga': 'karega',
 'thenkyoo': 'thank you', 'sot': 'short', 'doorna': 'dhoondna', 'opar': 'upar', 'raheena': 'rehna', 'hamne': 'humne',
 'Hamne': 'Humne', 'bild': 'build', 'aaenge': 'aayenge', 'aaegi': 'aayegi', 'chaahte': 'chahte', 'siph': 'sirf',
 'madab': 'matlab', 'jalaata': 'chalata', 'turoo': 'thru', 'thuroo': 'thru', 'thooroo': 'thru', 'thoon': 'thru',
 'vejoge': 'bhejoge', 'phase': 'face', 'banaae': 'banaye', 'proses': 'process', 'gol': 'goal', 'bataaoonga': 'bataunga',
 'chaans': 'chance', 'doonga': 'dunga', 'karoonga': 'karunga', 'vartso': 'workshop', 'deele': 'delay',
 'whatsapp': 'WhatsApp', 'betar': 'better', 'jastaart': 'just start', 'ophar': 'offer', 'olvej': 'always', 'sail': 'sell',
 'mainse': 'mein se', 'prodak': 'product', 'jaada': 'zyada', 'sem': 'same', 'sakto': 'sakte', 'jaaoge': 'jaoge',
 'samjhaao': 'samjhao', 'bataao': 'batao', 'kyonki': 'kyunki', 'rakhke': 'rakh ke', 'chalaake': 'chala ke',
 'parasan': 'person', 'thru': 'thru', 'aaye': 'aaye', 'hone': 'hone', 'paanch': 'paanch', 'nikaal': 'nikal',
 'panals': 'funnel', 'chaarj': 'charge'}
WORDFIX = {5613.64: '27', 5614.90: '99', 5616.04: '199',
 5710.50: 'one-to-one', 5710.64: None, 5710.84: None, 5711.76: None, 5715.26: 'Zoom',
 5745.34: 'rahe ho,', 5752.86: 'kiya', 5755.36: None, 5765.94: 'karke', 5766.06: None,
 5787.26: 'generate', 5789.96: 'hoke', 5793.36: 'kyunki', 5800.24: 'and',
 7900.80: 'ad', 7901.98: 'ad', 7973.44: 'ad', 8136.10: 'ad', 8178.14: 'ad',
 7920.74: None, 7915.38: None, 7915.48: 'webinar', 7915.78: 'pe aaye,', 7921.86: 'haan,', 7958.92: 'le',
 7993.00: 'nahi,', 8049.62: 'thru', 8050.28: None, 8111.50: None, 8191.08: None, 8165.40: 'Ek', 5678.48: 'ad', 5790.06: None, 5787.92: 'but', 8015.28: 'video'}
ADD = []
EMPH = {'junk': 'bad', 'filter': 'good', 'quality': 'good', '27': 'accent', '99': 'accent', '199': 'accent', '47': 'accent',
 '9': 'accent', 'webinar': 'accent', 'bump': 'accent', 'oto': 'accent', 'referral': 'bad', 'automation': 'good',
 'profit': 'good', 'profitable': 'good', 'conversion': 'good', 'intent': 'accent', 'cold': 'bad', 'hot': 'good',
 'delay': 'accent', 'whatsapp': 'accent', 'email': 'accent', 'consulting': 'accent', 'paid': 'good', 'free': 'bad',
 'predict': 'bad', 'live': 'good', 'automate': 'good', 'compulsory': 'bad', 'manually': 'bad', 'system': 'accent',
 'zoom': 'accent', 'video': 'accent', 'trust': 'accent', 'alag': 'accent', 'same': 'bad', 'kam': 'good'}
SL = {"content": [0, 250, 1470, 650]}
RA = [75, 233, 1072, 447]
RB = [50, 275, 1080, 535]
def B(t, end, typ, **k):
    d = {"t": t, "end": end, "type": typ}; d.update(k); return d
G = "graphic"
SPEC = {
 "sourceLayout": SL,
 "style": {"faceCenter": [0.5, 0.42]},
 "hook": {"text": "Junk lead kam karne ka funnel", "highlight": ["Junk"], "highlightColor": "bad",
          "duration": 3.0, "position": "top", "size": 110},
 "hookMontage": {"ranges": [[7911.2, 7913.55], [7993.5, 7996.1], [8099.3, 8101.42]], "afterT": 5807.0,
                 "label": "IS VIDEO MEIN", "title": "Low ticket funnel, step by step", "layout": "face"},
 "lowerThird": {"t": 5599.6, "name": "Amit Patel", "title": "One-Person System | Claude + FunnelOS", "duration": 5},
 "chapters": [
   {"t": 5599.20, "title": "Free lead = junk lead", "duration": 1.9},
   {"t": 5675.05, "title": "47 ka product + 99 ka 1-to-1 call", "duration": 1.9},
   {"t": 5743.45, "title": "Thank you video mein kya bolo", "duration": 1.9},
   {"t": 5781.45, "title": "Referral pe revenue predict nahi hota", "duration": 1.9},
   {"t": 7894.70, "title": "Webinar 9 rupees ka kyun", "duration": 1.9},
   {"t": 7936.40, "title": "Digital product: revenue nahi, quality lead", "duration": 1.9},
   {"t": 7965.25, "title": "Profit: cross-sell, upsell, down-sell", "duration": 1.9},
   {"t": 7988.25, "title": "99 ka paid 1-to-1 call", "duration": 1.9},
   {"t": 8082.40, "title": "Pehle live webinar, phir automate", "duration": 1.9},
   {"t": 8094.65, "title": "Checkout pe 2 bump offer", "duration": 1.9},
   {"t": 8137.75, "title": "OTO se lead ka cost kam", "duration": 1.9},
 ],
 "layouts": [{"t": 7922.28, "layout": "face"},
             {"t": 7950.45, "layout": "split", "rect": RA}, {"t": 7965.25, "layout": "face"},
             {"t": 7988.25, "layout": "split", "rect": RB}, {"t": 7996.20, "layout": "face"}],
 "beats": [
   # cold open
   B(5805.55, 5807.05, "keyword", layout=G, text="Har business mein kaam karta hai", icon="BadgeCheck", color="good"),
   # ch1
   B(5599.30, 5606.90, "flow", layout=G, title="Normal tareeka", items=[
       {"text": "Ad", "icon": "Megaphone", "t": 5600.74}, {"text": "Lead", "icon": "Users", "t": 5602.58},
       {"text": "JUNK lead", "icon": "Trash", "t": 5605.46, "color": "bad"}]),
   B(5607.50, 5609.30, "face", zoom=1.22),
   B(5609.42, 5612.00, "icon", icon="Package", label="Digital product sell karo", color="accent"),
   B(5613.08, 5617.00, "chips", layout=G, title="Chhota price", items=[
       {"text": "Rs 27", "icon": "IndianRupee", "t": 5613.64}, {"text": "Rs 99", "icon": "IndianRupee", "t": 5614.90},
       {"text": "Rs 199", "icon": "IndianRupee", "t": 5616.04}]),
   B(5618.24, 5620.60, "icon", icon="Funnel", label="Filter lead aati hai", color="good"),
   B(5621.34, 5623.30, "keyword", layout=G, text="Conversion sabse zyada", icon="TrendingUp", color="good"),
   B(5625.04, 5628.90, "icon", icon="BadgeCheck", label="Quality lead chahiye?", color="accent"),
   B(5629.94, 5632.30, "keyword", text="Simple digital product banao", icon="Package"),
   B(5637.70, 5641.40, "face", zoom=1.2),
   B(5641.50, 5644.60, "icon", layout=G, icon="Wallet", label="Pay tab karta hai", sub="jab usko sach mein chahiye", color="good"),
   B(5645.43, 5647.50, "keyword", text="Conversion ratio zyada", icon="TrendingUp", color="good"),
   B(5647.58, 5649.95, "icon", icon="Phone", label="1-to-1 call pe zyada log"),
   B(5653.40, 5658.00, "icon", layout=G, icon="Target", label="Time sirf target customer ko", color="accent"),
   # ch2
   B(5675.10, 5677.70, "face", zoom=1.2),
   B(5678.26, 5683.20, "icon", icon="Package", label="Ek product banao"),
   B(5683.30, 5686.40, "stat", layout=G, value="Rs 47", label="product ka price", icon="Package", color="accent"),
   B(5686.52, 5690.10, "flow", layout=G, title="Purchase ke saath", items=[
       {"text": "Product", "icon": "ShoppingCart", "t": 5686.96}, {"text": "1-to-1 call book", "icon": "CalendarCheck", "t": 5688.32}]),
   B(5700.24, 5703.40, "icon", icon="CalendarCheck", label="Seedha call book karega"),
   B(5703.42, 5705.45, "stat", layout=G, value="Rs 99", label="1-to-1 call bhi paid", icon="Phone", color="good"),
   B(5705.76, 5716.00, "flow", layout=G, title="Poora funnel", items=[
       {"text": "Rs 47 product", "icon": "Package", "t": 5706.60}, {"text": "Thank you page", "icon": "BadgeCheck", "t": 5709.10},
       {"text": "Rs 99 call", "icon": "Phone", "t": 5711.88}, {"text": "Zoom meeting", "icon": "Video", "t": 5715.26}]),
   B(5719.76, 5721.45, "icon", icon="Video", label="Thank you page pe short video", color="accent"),
   B(5722.50, 5727.25, "list", layout=G, title="Video mein kya ho", items=[
       {"text": "Problems", "icon": "TriangleExclamationPoint", "t": 5725.26}, {"text": "System ki recording", "icon": "Monitor", "t": 5726.66}]),
   # ch3 video script
   B(5743.50, 5746.10, "icon", icon="Hand", label="Abhi bhi sab manually?", color="bad"),
   B(5746.24, 5748.45, "icon", icon="UserSearch", label="Har baar naya client dhoondo", color="bad"),
   B(5748.46, 5750.45, "keyword", text="Sirf referral pe depend", icon="Users", color="bad"),
   B(5750.54, 5753.10, "face", zoom=1.2),
   B(5753.12, 5759.30, "flow", layout=G, title="Humara system", items=[
       {"text": "Automation", "icon": "Workflow", "t": 5753.66}, {"text": "Client aayenge", "icon": "Users", "t": 5754.58},
       {"text": "Purchase", "icon": "ShoppingCart", "t": 5756.24}, {"text": "Consistent lead", "icon": "TrendingUp", "t": 5757.70}]),
   B(5759.40, 5761.80, "keyword", text="Sab automation par", icon="Workflow", color="good"),
   B(5761.88, 5764.60, "face", zoom=1.25),
   B(5764.64, 5767.72, "keyword", layout=G, text="Rs 99 mein consulting call", icon="Phone", color="accent"),
   # ch4 referral
   B(5781.50, 5784.60, "icon", icon="Users", label="Sirf referral pe depend?", color="bad"),
   B(5784.74, 5787.60, "keyword", layout=G, text="Revenue predict nahi kar sakte", icon="CircleQuestionMark", color="bad"),
   B(5787.92, 5793.30, "flow", layout=G, title="System se", items=[
       {"text": "Cold lead", "icon": "Snowflake", "t": 5788.56}, {"text": "Warm", "icon": "Flame", "t": 5789.74},
       {"text": "Conversion sabse zyada", "icon": "TrendingUp", "t": 5792.04, "color": "good"}]),
   B(5793.36, 5797.50, "chips", mode="compact", title="Dono se conversion", items=[
       {"text": "Referral", "icon": "Users", "t": 5793.72}, {"text": "Cold lead", "icon": "Snowflake", "t": 5795.30}]),
   B(5798.06, 5802.45, "list", layout=G, title="Sabse zyada", items=[
       {"text": "Conversion", "icon": "TrendingUp", "t": 5799.06}, {"text": "Revenue", "icon": "IndianRupee", "t": 5800.00},
       {"text": "Profit", "icon": "Wallet", "t": 5800.82, "color": "good"}]),
   # ch5 webinar 9
   B(7894.74, 7897.30, "icon", icon="Rocket", label="Maine bhi aise hi start kiya"),
   B(7897.40, 7899.95, "face", zoom=1.2),
   B(7900.38, 7905.40, "flow", layout=G, title="Mera tareeka", items=[
       {"text": "Ad", "icon": "Megaphone", "t": 7900.80}, {"text": "Lead", "icon": "Users", "t": 7902.46},
       {"text": "Webinar", "icon": "Video", "t": 7904.24}]),
   B(7910.50, 7915.80, "stat", layout=G, value="Rs 9", label="ka webinar", icon="Ticket", color="accent"),
   B(7916.28, 7919.60, "icon", icon="Funnel", label="Is process se jo lead aayegi"),
   B(7919.68, 7921.40, "keyword", text="Intent clear hoga", icon="Target", color="good"),
   B(7925.98, 7929.20, "keyword", layout=G, text="Webinar conversion ratio badhega", icon="TrendingUp", color="good"),
   B(7929.30, 7932.00, "face", zoom=1.22),
   # ch6 digital product
   B(7936.45, 7939.40, "icon", icon="Package", label="Koi bhi digital product banao"),
   B(7939.46, 7943.10, "warning", text="Price zyada mat rakho", icon="IndianRupee"),
   B(7943.68, 7948.80, "compare", layout=G, left={"title": "Goal nahi", "items": [{"text": "Revenue", "t": 7945.70}]},
       right={"title": "Goal", "items": [{"text": "Quality lead", "t": 7947.86}]}),
   B(7948.90, 7950.20, "keyword", text="Zyada intent ki lead", icon="Target", color="good"),
   B(7951.00, 7959.10, "chips", mode="compact", title="Phir webinar pe", items=[
       {"text": "Rs 47", "icon": "Package", "t": 7951.12}, {"text": "Rs 99", "icon": "Package", "t": 7953.74},
       {"text": "Webinar", "icon": "Video", "t": 7957.92}]),
   # ch7 profit
   B(7965.30, 7967.75, "icon", icon="Wallet", label="Profitable hona hai?", color="accent"),
   B(7968.14, 7970.55, "chips", layout=G, title="Karna hi padega", items=[
       {"text": "Cross-sell", "icon": "Repeat", "t": 7968.64}, {"text": "Upsell", "icon": "TrendingUp", "t": 7969.26},
       {"text": "Down-sell", "icon": "TrendingDown", "t": 7969.64}]),
   B(7972.84, 7977.90, "keyword", layout=G, text="Ad wali lead = COLD", icon="Snowflake", color="bad"),
   B(7978.94, 7981.40, "icon", icon="Flame", label="Webinar se lead HOT", color="good"),
   B(7981.58, 7984.70, "icon", icon="Users", label="Kuch ko trust hai, kuch ko nahi", color="accent"),
   # ch8 paid call
   B(7988.30, 7992.40, "icon", icon="Phone", label="1-to-1 call start karo"),
   B(7992.52, 7995.95, "compare", layout=G, left={"title": "Free", "items": [{"text": "nahi", "t": 7992.80}]},
       right={"title": "Paid", "items": [{"text": "Rs 99", "t": 7993.56}]}),
   B(7996.30, 7998.00, "face", zoom=1.2),
   B(7998.08, 8001.30, "icon", icon="Database", label="Webinar attendee ka data"),
   B(8002.12, 8011.95, "flow", layout=G, title="Webinar ke baad", items=[
       {"text": "Webinar khatam", "icon": "Video", "t": 8003.64}, {"text": "Attendee data", "icon": "Database", "t": 8006.30},
       {"text": "WhatsApp API message", "icon": "MessageCircle", "t": 8009.60}]),
   B(8013.66, 8017.30, "icon", icon="Video", label="Ek simple video"),
   B(8017.58, 8022.60, "icon", icon="Target", label="Audience ki problem ke hisaab se"),
   B(8022.92, 8027.40, "flow", layout=G, title="Video mein", items=[
       {"text": "Problem", "icon": "TriangleExclamationPoint", "t": 8023.22}, {"text": "Humara system", "icon": "Workflow", "t": 8025.72}]),
   B(8032.02, 8035.70, "icon", icon="Flag", label="Goal tak kaise pahunchoge"),
   B(8035.98, 8038.60, "icon", icon="Hand", label="Karna chahte ho?"),
   B(8038.72, 8040.95, "keyword", layout=G, text="Mere saath 1-to-1 call book karo", icon="CalendarCheck", color="accent"),
   B(8041.20, 8043.60, "face", zoom=1.2),
   B(8046.60, 8050.20, "icon", icon="Phone", label="Ye aapka consulting call"),
   B(8050.90, 8053.20, "stat", layout=G, value="Rs 99", label="pay karke aaya", icon="Wallet", color="good"),
   B(8053.26, 8055.90, "keyword", layout=G, text="Purchase ka chance ZYADA", icon="TrendingUp", color="good"),
   # ch9 live first
   B(8082.42, 8084.04, "icon", icon="Bot", label="Auto webinar: baad mein"),
   B(8084.06, 8085.40, "keyword", text="Abhi LIVE karo", icon="Radio", color="good"),
   B(8085.62, 8088.40, "face", zoom=1.2),
   B(8088.50, 8091.80, "list", layout=G, title="Live se samjho", items=[
       {"text": "Process kaise chalega", "icon": "Workflow", "t": 8088.64}, {"text": "Conversion kaise aayega", "icon": "TrendingUp", "t": 8090.64}]),
   B(8091.96, 8093.95, "keyword", layout=G, text="Phir AUTOMATE", icon="Bot", color="good"),
   # ch10 bumps
   B(8094.70, 8098.80, "icon", icon="Ticket", label="Rs 9 pay karke lead aayi"),
   B(8098.92, 8102.75, "stat", layout=G, value="2", label="bump offer: compulsory", icon="ShoppingCart", color="accent"),
   B(1711.00, 1718.75, "list", layout=G, title="Bump offer ka rule", items=[
       {"text": "Jo sell kar rahe ho, usi se", "icon": "Package", "t": 1712.98}, {"text": "Chhota product", "icon": "Gift", "t": 1715.08},
       {"text": "Same nahi, ALAG", "icon": "BadgeCheck", "t": 1716.44, "color": "accent"}]),
   B(8102.98, 8106.00, "face", zoom=1.2),
   B(8106.02, 8110.10, "icon", icon="MousePointerClick", label="Workshop checkout pe click"),
   B(8110.26, 8114.50, "keyword", layout=G, text="2 product offer karunga hi", icon="Gift", color="accent"),
   B(8123.18, 8126.50, "icon", icon="Clapperboard", label="Workshop ki recording", sub="bump mein add"),
   B(8135.24, 8137.60, "keyword", layout=G, text="Bump se ad ka cost nikal jaata hai", icon="Wallet", color="good"),
   # ch11 OTO
   B(8137.78, 8142.00, "icon", icon="ShoppingCart", label="Purchase ke baad"),
   B(8145.36, 8149.60, "stat", layout=G, value="5-10 min", label="ka delay rakho", icon="Timer", color="accent"),
   B(8149.68, 8152.40, "icon", icon="Workflow", label="Workflow ke andar"),
   B(8156.22, 8161.15, "chips", layout=G, title="Phir bhejo", items=[
       {"text": "WhatsApp", "icon": "MessageCircle", "t": 8156.96}, {"text": "Email", "icon": "Mail", "t": 8159.94}]),
   B(8165.40, 8168.10, "icon", layout=G, icon="Gift", label="OTO product banao", sub="One Time Offer", color="accent"),
   B(8168.22, 8171.65, "stat", layout=G, value="Rs 500", label="ke aas paas OTO price", icon="Tag", color="accent"),
   B(8175.72, 8181.15, "list", layout=G, title="OTO se nikal jaata hai", items=[
       {"text": "Ad ka cost", "icon": "Megaphone", "t": 8178.14}, {"text": "Marketing ka cost", "icon": "IndianRupee", "t": 8179.24}]),
   B(8186.70, 8191.60, "stat", layout=G, value="5 mein 1", label="bump offer lega", icon="Users", color="good"),
   B(8191.74, 8196.40, "stat", layout=G, value="5 mein 1", label="OTO lega", icon="Users", color="good"),
   B(8196.42, 8199.40, "keyword", layout=G, text="Lead ka cost already KAM", icon="TrendingDown", color="good"),
 ],
 "endScreen": {"title": "Junk leads band, quality leads shuru", "text": "Free webinar ka link description mein", "duration": 8},
 "thumbnail": {"t": 5622.0, "title": "Junk Leads Band!", "highlight": ["Junk"], "subtitle": "Low ticket funnel jo har business mein chalta hai", "icon": "Funnel"},
}
