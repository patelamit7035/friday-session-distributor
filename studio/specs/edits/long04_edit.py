ID = "long04-webinar-ke-baad-sale-automation"
R5 = 'spec:reel05.json'
SOURCES = [
 (R5, 10650, 10672), (R5, 10740, 10817), ('long04_10858.json', 10858, 10890),
 ('long04_10010.json', 10010, 10028.4), ('long04g_10028.5.json', 10028.4, 10031.3), ('long04_10010.json', 10040, 10066.0),
 ('long04g_10066.json', 10066.0, 10068.95), ('long04_10010.json', 10068.95, 10105.45), ('long04g_10105.5.json', 10105.45, 10117.5),
 ('long04_10010.json', 10117.5, 10135.40), ('long04g_10134.5.json', 10135.40, 10146.5), ('long04_10010.json', 10146.5, 10162.95),
 ('long04g_10163.json', 10162.95, 10166.5), ('long04_10010.json', 10166.5, 10178),
 ('long04_9655.json', 9656, 9670.9), ('long04g_9671.json', 9670.9, 9683.45), ('long04_9655.json', 9683.45, 9730.4),
 ('long04g_9730.5.json', 9730.4, 9733.0), ('long04_9831.json', 9831, 9870),
 ('long04_2644.json', 2644, 2680.0), ('long04_2644.json', 2694, 2763.3), ('long04g_2763.json', 2763.3, 2775.7),
 ('long04_2644.json', 2778.0, 2790)]
SPANS = [
 (10655.38, 10660.82), (10866.90, 10873.06),                                          # cold open
 (10742.50, 10744.76), (10750.00, 10756.20), (10759.70, 10762.35), (10762.38, 10768.62), (10770.00, 10780.15),
 (10805.28, 10811.40), (10811.90, 10816.75),                    # ch1 live lagta hai
 (10664.70, 10671.40), (10873.15, 10884.70),                                          # ch2 kab live
 (10016.40, 10023.70), (10028.45, 10031.30), (10043.15, 10045.95), (10046.10, 10053.60),
 (10063.90, 10068.93), (10068.95, 10081.80),                                          # ch3 registration seq
 (10082.10, 10088.52), (10088.60, 10102.15), (10102.25, 10103.80), (10105.45, 10115.40),
 (10117.60, 10121.30), (10121.60, 10125.30), (10125.62, 10127.60),
 (10127.88, 10133.48), (10133.50, 10138.34),                                          # ch4 after webinar
 (10138.40, 10146.36), (10146.85, 10161.76), (10162.05, 10166.50), (10166.80, 10173.52),  # ch5 recording
 (9661.75, 9666.50), (9682.20, 9686.00), (9686.10, 9692.74), (9693.20, 9697.24),
 (9705.70, 9711.90), (9720.30, 9727.64), (9730.45, 9732.86),
 (9831.00, 9838.15),                                                                  # ch6 utility template
 (9838.40, 9866.65),                                                                  # ch7 utility + marketing
 (2647.00, 2656.26), (2656.55, 2661.20), (2661.35, 2670.14), (2670.35, 2675.15),      # ch8 1-to-1 follow-up
 (2695.40, 2700.30), (2700.65, 2704.94), (2706.55, 2711.90), (2721.20, 2726.00),
 (2728.55, 2732.42), (2745.70, 2751.38), (2751.45, 2757.58), (2760.50, 2766.90),
 (2766.90, 2769.55), (2769.80, 2774.36), (2778.55, 2786.02),                          # ch9 hot lead
]
CUTS = [(2772.03, 2773.42), (9861.10, 9864.30)]
MERGE_HYPHEN = True
CLAMP_LONG = True
FIX = {'baalon': 'waalon', 'jogoot': 'zarurat', 'parasan': 'person', 'phom-philap': 'form fill-up', 'phorm': 'form',
 'imidital': 'immediately', 'groop': 'group', 'karvaane': 'karwaane', 'ment': 'minute', 'minit': 'minute', 'karan': 'karna',
 'windows': 'window', 'gante': 'ghante', 'gande': 'ghante', 'clock': 'Claude', 'cloud': 'Claude', 'chaahta': 'chahta',
 'ese': 'aise', 'kise': 'kisi', 'aatmetil': 'automatically', 'jaae': 'jaaye', 'pahla': 'pehla', 'besh': 'bhej',
 'alagalar': 'alag-alag', 'VTS': 'VTT', 'phaail': 'file', 'phlog': 'flow', 'aaegi': 'aayegi', 'sem': 'same',
 'jismen': 'jismein', 'karoonga': 'karunga', 'karooga': 'karunga', 'jast': 'just', 'chait': 'chat', 'bataao': 'batao',
 'bheejna': 'bhejna', 'jahaan': 'jahan', 'bejta': 'bhejta', 'phel': 'fail', 'donon': 'dono', 'logonne': 'logon ne',
 'kyonki': 'kyunki', 'hoi': 'hui', 'turand': 'turant', 'black': 'Black', 'friday': 'Friday', 'rupe': 'rupees',
 'si': 'se', 'sabsakripshan': 'subscription', 'ordyoo': 'overdue', 'pharak': 'farak', 'boloonga': 'bolunga',
 'hamne': 'humne', 'whatsapp': 'WhatsApp', 'batayenge': 'batayenge'}
WORDFIX = {10018.54: 'ne', 10096.84: 'FunnelOS', 10097.18: None, 10097.42: 'ke', 10134.54: 'Claude', 10135.22: 'ko,',
 10146.68: None, 10149.00: None, 10876.48: None, 10884.22: 'padega.', 10884.44: None,
 9688.44: '100%', 9688.80: None, 9707.10: None, 9726.28: 'FunnelOS', 9726.52: 'mein', 9833.98: 'use', 9835.42: 'aap kar'}
ADD = []
EMPH = {'live': 'good', 'recorded': 'accent', 'psychology': 'accent', 'common': 'accent', 'city': 'accent',
 'whatsapp': 'accent', 'email': 'accent', 'utility': 'good', 'marketing': 'accent', 'claude': 'accent',
 'funnelos': 'accent', 'tag': 'accent', 'segment': 'accent', 'sequence': 'accent', 'automation': 'good',
 'automatically': 'good', 'upsell': 'accent', 'oto': 'accent', 'reminder': 'accent', 'hot': 'good', 'recording': 'accent',
 'variables': 'accent', 'fail': 'bad', 'convert': 'good', 'diwali': 'accent', 'festival': 'accent', 'zaruri': 'accent',
 'manually': 'bad', 'turant': 'bad', '90': 'accent', 'angle': 'accent', 'delay': 'accent'}
SL = {"content": [0, 250, 1470, 650]}
RP = [130, 235, 660, 270]
RT = [20, 320, 760, 340]
def B(t, end, typ, **k):
    d = {"t": t, "end": end, "type": typ}; d.update(k); return d
G = "graphic"
SPEC = {
 "sourceLayout": SL,
 "style": {"faceCenter": [0.5, 0.42]},
 "hook": {"text": "90% auto webinar, phir bhi LIVE", "highlight": ["90%", "LIVE"], "highlightColor": "good",
          "duration": 3.0, "position": "top", "size": 100},
 "hookMontage": {"ranges": [[10076.40, 10079.78], [9848.72, 9852.50], [2778.60, 2780.92]], "afterT": 10872.7,
                 "label": "IS VIDEO MEIN", "title": "Webinar ke baad ka poora automation", "layout": "face"},
 "lowerThird": {"t": 10742.8, "name": "Amit Patel", "title": "One-Person System | Claude + FunnelOS", "duration": 5},
 "chapters": [
   {"t": 10742.50, "title": "Recorded webinar jo live lagta hai", "duration": 1.9},
   {"t": 10664.70, "title": "Kab live jaana padta hai", "duration": 1.9},
   {"t": 10016.40, "title": "Registration se webinar tak: WhatsApp sequence", "duration": 1.9},
   {"t": 10082.10, "title": "Webinar ke baad: attendee tag + sequence", "duration": 1.9},
   {"t": 10138.40, "title": "Recording Claude ko do: upsell messages", "duration": 1.9},
   {"t": 9661.75, "title": "100% utility template kaise banwaye", "duration": 1.9},
   {"t": 9838.40, "title": "Utility + marketing dono saath bhejo", "duration": 1.9},
   {"t": 2647.00, "title": "1-to-1 ke baad: WhatsApp + email", "duration": 1.9},
   {"t": 2695.40, "title": "Hot lead turant nahi khareedti", "duration": 1.9},
 ],
 "layouts": [{"t": 10655.38, "layout": "face"},
             {"t": 9730.45, "layout": "split", "rect": RP}, {"t": 9831.00, "layout": "split", "rect": RT},
             {"t": 9840.60, "layout": "face"}],
 "beats": [
   # cold open
   B(10659.36, 10660.82, "keyword", text="Logon ko pata bhi nahi", icon="EyeOff", color="bad"),
   B(10866.96, 10872.80, "compare", layout=G, left={"title": "Asal mein", "items": [{"text": "Recorded", "t": 10868.72}]},
       right={"title": "Lagta hai", "items": [{"text": "LIVE", "t": 10870.08}]}),
   # ch1
   B(10742.56, 10744.60, "icon", icon="Brain", label="Isme psychology hai", color="accent"),
   B(10750.08, 10752.60, "face", zoom=1.2),
   B(10752.70, 10756.20, "icon", layout=G, icon="MapPin", label="Log kahan kahan se aate hain?"),
   B(10759.72, 10762.35, "chips", layout=G, title="Common jagah", items=[
       {"text": "Gujarat", "icon": "MapPin", "t": 10760.26}, {"text": "Mumbai", "icon": "MapPin", "t": 10761.02},
       {"text": "Maharashtra", "icon": "MapPin", "t": 10761.72}]),
   B(10762.40, 10765.10, "face", zoom=1.2),
   B(10765.66, 10768.50, "quote", layout=G, text="Just type your city name", items=[{"text": "city name"}]),
   B(10770.06, 10773.00, "icon", icon="MessageCircle", label="Log chat mein batayenge"),
   B(10773.14, 10775.50, "chips", mode="compact", items=[
       {"text": "Mumbai", "icon": "MapPin", "t": 10773.14}, {"text": "Pune", "icon": "MapPin", "t": 10773.70},
       {"text": "Maharashtra", "icon": "MapPin", "t": 10774.46}]),
   B(10775.94, 10780.10, "keyword", layout=G, text="Main wahi bolta hoon jo common hai", icon="Repeat", color="accent"),
   B(10805.30, 10811.40, "flow", layout=G, title="Formula", items=[
       {"text": "Common sawal poochho", "icon": "CircleQuestionMark", "t": 10806.76},
       {"text": "Answer batao", "icon": "BadgeCheck", "t": 10809.98}]),
   B(10811.94, 10814.00, "face", zoom=1.2),
   B(10814.08, 10816.75, "quote", layout=G, text="Achha, ye toh live ho raha hai!", items=[{"text": "live"}]),
   # ch2
   B(10664.74, 10671.40, "compare", layout=G, left={"title": "Nayi cheez", "items": [{"text": "LIVE", "t": 10666.64}]},
       right={"title": "Repeat content", "items": [{"text": "Recorded", "t": 10669.40}]}),
   B(10873.20, 10875.60, "icon", icon="Video", label="Recording chalao"),
   B(10875.72, 10879.40, "keyword", text="Repeat content: live ki zarurat nahi", icon="Repeat"),
   B(10880.12, 10882.90, "face", zoom=1.2),
   B(10883.00, 10884.60, "icon", layout=G, icon="Radio", label="Naya content = LIVE", color="good"),
   # ch3
   B(10016.46, 10019.30, "icon", icon="ClipboardList", label="Form fill-up kiya"),
   B(10019.42, 10023.70, "flow", layout=G, title="Turant", items=[
       {"text": "Pehla message", "icon": "MessageCircle", "t": 10020.42}, {"text": "WhatsApp group join", "icon": "Users", "t": 10022.02}]),
   B(10028.50, 10031.15, "stat", layout=G, value="5 min", label="baad: upsell", icon="Timer", color="accent"),
   B(10043.22, 10045.85, "icon", icon="Gift", label="OTO product offer"),
   B(10046.14, 10050.60, "stat", layout=G, value="24 hours", label="ka window, delay rakho", icon="Clock", color="accent"),
   B(10050.70, 10053.45, "icon", icon="Bell", label="Phir se remind karo"),
   B(10063.94, 10066.00, "icon", icon="CalendarDays", label="Webinar ki date ke saath"),
   B(10066.06, 10068.55, "keyword", layout=G, text="Reminder = UTILITY message", icon="MessageCircle", color="good"),
   B(10068.98, 10073.40, "face", zoom=1.2),
   B(10073.62, 10081.45, "flow", layout=G, title="Reminder sequence", items=[
       {"text": "1 din pehle", "icon": "CalendarDays", "t": 10074.54}, {"text": "24 hours pehle", "icon": "Clock", "t": 10076.46},
       {"text": "5 ghante pehle", "icon": "Clock", "t": 10077.90}, {"text": "1 ghanta pehle", "icon": "Bell", "t": 10078.94}]),
   # ch4
   B(10082.14, 10085.40, "icon", icon="Download", label="Webinar ke baad: data download"),
   B(10085.70, 10088.30, "flow", layout=G, title="Data Claude ko do", items=[
       {"text": "Attendee data", "icon": "Download", "t": 10085.84}, {"text": "Claude", "icon": "Bot", "t": 10087.66}]),
   B(10088.64, 10093.30, "icon", icon="Users", label="Jisne webinar attend kiya"),
   B(10093.70, 10097.40, "icon", icon="LayoutDashboard", label="Directly FunnelOS mein"),
   B(10097.56, 10103.80, "list", layout=G, title="Claude karega", items=[
       {"text": "Alag segment", "icon": "Layers", "t": 10099.02}, {"text": "Tag: webinar attended", "icon": "Tag", "t": 10103.18}]),
   B(10105.45, 10107.90, "face", zoom=1.2),
   B(10108.05, 10115.30, "flow", layout=G, title="Pehle se sequence banao", items=[
       {"text": "Sequence banao", "icon": "Workflow", "t": 10108.10},
       {"text": "Webinar tag", "icon": "Tag", "t": 10112.48}, {"text": "Automatic", "icon": "Bot", "t": 10113.64},
       {"text": "Sequence start", "icon": "Workflow", "t": 10114.62}]),
   B(10117.64, 10121.30, "icon", icon="MessageCircle", label="Tag laga, WhatsApp gaya", color="good"),
   B(10121.66, 10127.60, "flow", layout=G, title="Follow-up", items=[
       {"text": "2-3 ghante", "icon": "Clock", "t": 10122.42}, {"text": "WhatsApp + email", "icon": "Mail", "t": 10124.12},
       {"text": "24 hours", "icon": "Clock", "t": 10125.86}]),
   B(10127.92, 10129.90, "icon", icon="Flame", label="2-3 din lead HOT hoti hai", color="good"),
   B(10130.22, 10133.35, "keyword", layout=G, text="Alag-alag angle se message", icon="Shuffle", color="accent"),
   B(10133.54, 10138.10, "icon", icon="Bot", label="Claude ko bolo", sub="alag-alag angle se offer"),
   # ch5
   B(10138.44, 10141.20, "icon", icon="Video", label="Webinar ki poori recording"),
   B(10141.88, 10146.25, "flow", layout=G, title="Claude ko do", items=[
       {"text": "Recording", "icon": "Video", "t": 10142.36}, {"text": "VTT caption file", "icon": "FileText", "t": 10144.06}]),
   B(10146.88, 10149.60, "face", zoom=1.2),
   B(10149.66, 10151.90, "icon", icon="Brain", label="Claude samajh jayega"),
   B(10152.02, 10154.40, "chips", mode="compact", items=[
       {"text": "Aap kya sell kar rahe", "icon": "Package", "t": 10152.14}, {"text": "Offer kya hai", "icon": "Gift", "t": 10153.04}]),
   B(10154.46, 10160.10, "flow", layout=G, title="Upsell ke liye bana ke dega", items=[
       {"text": "Email", "icon": "Mail", "t": 10158.02}, {"text": "WhatsApp", "icon": "MessageCircle", "t": 10158.70}]),
   B(10160.24, 10161.65, "icon", icon="Workflow", label="Uske basis pe workflow"),
   B(10162.08, 10166.30, "flow", layout=G, title="Automation", items=[
       {"text": "Lead aayi", "icon": "Users", "t": 10162.92}, {"text": "Message gaya", "icon": "MessageCircle", "t": 10163.82},
       {"text": "Webinar attend", "icon": "Video", "t": 10164.88}, {"text": "Purchase nahi?", "icon": "CircleX", "t": 10165.84, "color": "bad"}]),
   B(10166.84, 10169.60, "icon", icon="Repeat", label="Sequence chalta rahega", color="good"),
   B(10170.40, 10173.35, "keyword", layout=G, text="Poora automation flow", icon="Workflow", color="good"),
   # ch6
   B(9661.78, 9664.20, "icon", icon="MessageCircle", label="Utility message banana hai"),
   B(9664.92, 9666.50, "keyword", text="Claude ko simple bata do", icon="Bot"),
   B(9682.24, 9685.45, "icon", icon="Package", label="Is product ke liye", sub="ek utility message"),
   B(9686.14, 9689.90, "stat", layout=G, value="100%", label="utility hona chahiye", icon="BadgeCheck", color="good"),
   B(9690.34, 9692.45, "warning", text="Marketing words NAHI", icon="Ban"),
   B(9693.24, 9696.90, "flow", layout=G, title="Marketing words kahan?", items=[
       {"text": "Marketing words", "icon": "Megaphone", "t": 9693.86}, {"text": "Variables mein", "icon": "Braces", "t": 9695.94}]),
   B(9705.74, 9711.70, "flow", layout=G, title="Automatic", items=[
       {"text": "Lead aayi", "icon": "Users", "t": 9707.78}, {"text": "Utility message", "icon": "MessageCircle", "t": 9710.42}]),
   B(9720.34, 9723.50, "icon", icon="MessageSquareText", label="Pehle chat mein bana ke do"),
   B(9723.64, 9727.15, "flow", layout=G, title="Main agree karun, tab", items=[
       {"text": "Agree", "icon": "ThumbsUp", "t": 9725.48}, {"text": "FunnelOS mein banao", "icon": "LayoutDashboard", "t": 9726.28}]),
   B(9833.38, 9838.15, "icon", icon="Braces", label="Variable mein marketing sentence"),
   # ch7
   B(9838.44, 9840.52, "face", zoom=1.2),
   B(9840.68, 9844.60, "chips", layout=G, title="Do message banata hoon", items=[
       {"text": "Marketing", "icon": "Megaphone", "t": 9840.84}, {"text": "Utility", "icon": "MessageCircle", "t": 9842.72}]),
   B(9844.84, 9848.40, "icon", icon="TriangleExclamationPoint", label="Marketing kai baar nahi jaata", color="bad"),
   B(9848.72, 9852.05, "keyword", layout=G, text="Dono ek saath bhejo", icon="Send", color="accent"),
   B(9852.54, 9857.80, "compare", layout=G, left={"title": "Marketing fail", "items": [{"text": "Utility pahunch gaya", "t": 9853.86}]},
       right={"title": "Utility gaya", "items": [{"text": "Marketing bhi gaya", "t": 9856.14}]}),
   B(9857.98, 9861.10, "icon", icon="FileText", label="Marketing message mein", sub="zyada detail"),
   B(9864.54, 9866.65, "keyword", text="Utility toh jaata hi hai", icon="BadgeCheck", color="good"),
   # ch8
   B(2647.02, 2650.82, "icon", icon="Phone", label="1-to-1 ke baad"),
   B(2651.04, 2652.45, "keyword", text="Uska bhi sequence", icon="Workflow"),
   B(2652.50, 2656.05, "icon", layout=G, icon="Users", label="Jinhone 99 pay karke call book kiya", color="accent"),
   B(2656.60, 2660.40, "chips", layout=G, title="Follow-up bhejo", items=[
       {"text": "WhatsApp", "icon": "MessageCircle", "t": 2658.88}, {"text": "Email", "icon": "Mail", "t": 2660.00}]),
   B(2660.56, 2663.30, "keyword", text="Main cheez: EMAIL", icon="Mail", color="accent"),
   B(2663.68, 2665.30, "icon", icon="FileText", label="Email mein zyada cheez daal sakte ho"),
   B(2665.36, 2670.10, "compare", layout=G, left={"title": "WhatsApp marketing", "items": [{"text": "Delivery kam", "t": 2668.04}]},
       right={"title": "Email", "items": [{"text": "Better delivery", "t": 2669.82}]}),
   B(2670.40, 2675.15, "icon", icon="Mail", label="Email se follow-up karo", color="good"),
   # ch9
   B(2695.46, 2697.80, "icon", icon="ListChecks", label="Aapki list"),
   B(2697.90, 2700.30, "stat", layout=G, value="HOT", label="99 pay karke aaye", icon="Flame", color="good"),
   B(2700.70, 2702.60, "warning", text="Turant convert nahi hoti", icon="Clock"),
   B(2703.20, 2704.80, "icon", icon="TrendingUp", label="Aage jaake convert hoti hai", color="good"),
   B(2706.60, 2711.75, "chips", layout=G, title="Festival offers", items=[
       {"text": "Diwali", "icon": "Gift", "t": 2707.82}, {"text": "Black Friday", "icon": "Tag", "t": 2710.76}]),
   B(2721.24, 2723.60, "face", zoom=1.2),
   B(2723.64, 2726.00, "keyword", text="Turant nahi, aage jaake", icon="Hourglass", color="accent"),
   B(2728.58, 2732.35, "keyword", layout=G, text="Follow-up karna ZARURI", icon="Repeat", color="accent"),
   B(2745.74, 2748.90, "icon", layout=G, icon="CalendarDays", label="Festival offers pehle se bana ke rakho"),
   B(2749.18, 2751.38, "face", zoom=1.2),
   B(2751.48, 2755.30, "icon", icon="Tag", label="Program pe discount"),
   B(2755.84, 2757.58, "icon", icon="Workflow", label="Side karke rakho"),
   B(2760.54, 2766.90, "flow", layout=G, title="Jaise humara subscription", items=[
       {"text": "Overdue", "icon": "Clock", "t": 2764.08}, {"text": "Automatic message", "icon": "MessageCircle", "t": 2765.28}]),
   B(2766.92, 2769.20, "keyword", text="Kuch manually nahi", icon="Bot", color="good"),
   B(2769.82, 2774.20, "keyword", layout=G, text="Conversion mein bahut farak", icon="TrendingUp", color="good"),
   B(2778.60, 2781.00, "icon", icon="Repeat", label="Baar-baar message"),
   B(2781.06, 2783.00, "quote", layout=G, text="Haan, maine iske saath 1-to-1 kiya tha", items=[{"text": "1-to-1"}]),
   B(2783.24, 2785.70, "keyword", layout=G, text="Purchase ka chance ZYADA", icon="TrendingUp", color="good"),
 ],
 "endScreen": {"title": "Webinar ke baad ka automation set karo", "text": "Free webinar ka link description mein", "duration": 8},
 "thumbnail": {"t": 10766.0, "title": "Webinar Ke Baad Sale", "highlight": ["Sale"], "subtitle": "WhatsApp + email automation", "icon": "MessageCircle"},
}
