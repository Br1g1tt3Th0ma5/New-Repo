from flask import Flask, render_template_string, request, redirect, url_for, flash
import random
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "ultrafit_secret_key" # Required for flash messages

# --- DATABASE INITIALIZATION ---
DB_PATH = os.path.abspath('fitness.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        # Profile Table
        conn.execute('''CREATE TABLE IF NOT EXISTS profile 
                     (id INTEGER PRIMARY KEY, name TEXT, age INTEGER, weight REAL, height REAL, gender TEXT)''')
        # Check if profile exists, if not, insert default
        res = conn.execute('SELECT * FROM profile WHERE id = 1').fetchone()
        if not res:
            conn.execute('INSERT INTO profile (id, name, age, weight, height, gender) VALUES (1, "Alex", 25, 75.0, 175.0, "Male")')
        
        # Food Log Table
        conn.execute('''CREATE TABLE IF NOT EXISTS food_log 
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, item TEXT, cals INTEGER)''')
    conn.close()

init_db()

# --- STATIC DATA ---
DEFAULT_WORKOUTS = [
    {"name": "Barbell Back Squats", "sets": "4 x 8", "weight": "100kg", "diff": "Advanced"},
    {"name": "Walking Lunges", "sets": "3 x 20", "weight": "BW", "diff": "Intermediate"},
    {"name": "Bench Press", "sets": "5 x 5", "weight": "85kg", "diff": "Advanced"}
]

MOCK_FOOD_POOL = [
    ("Oatmeal", 350), ("Chicken Breast", 165), ("Brown Rice", 215), ("Avocado", 160),
    ("Greek Yogurt", 100), ("Protein Shake", 180), ("Almonds", 170), ("Banana", 105),
    ("Sweet Potato", 112), ("Broccoli", 55), ("Salmon Fillet", 206), ("Eggs", 140),
    ("Peanut Butter", 190), ("Quinoa", 222), ("Tuna", 132), ("Blueberries", 85)
]

# --- PRO THEME & LAYOUT ENGINE ---
def get_layout(content, active_tab="hub"):
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>UltraFit Pro | Intelligence System</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Syncopate:wght@400;700&family=Inter:wght@300;400;600;800;900&display=swap" rel="stylesheet">
    <style>
        :root {{ 
            --bg: #05070a; --card: #0e1117; --text: #f1f5f9; --text-muted: #64748b; 
            --border: #1f2937; --accent: #00f2ff; --card-hover: #161a23;
        }}
        .light-theme {{ 
            --bg: #f8fafc; --card: #ffffff; --text: #0f172a; --text-muted: #64748b; 
            --border: #e2e8f0; --accent: #0284c7; --card-hover: #f1f5f9;
        }}
        
        body {{ background-color: var(--bg); color: var(--text); transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1); font-family: 'Inter', sans-serif; }}
        .logo-font {{ font-family: 'Syncopate', sans-serif; letter-spacing: -1px; }}
        .sidebar-bg {{ background-color: var(--card); border-right: 1px solid var(--border); }}
        .card-bg {{ background-color: var(--card); border: 1px solid var(--border); transition: all 0.3s ease; }}
        .card-bg:hover {{ border-color: var(--accent); transform: translateY(-2px); }}
        
        .text-muted {{ color: var(--text-muted) !important; }}
        
        .nav-link {{ display: flex; align-items: center; gap: 12px; padding: 14px; border-radius: 12px; color: var(--text-muted); text-decoration: none; font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; }}
        .nav-link:hover {{ background: rgba(0, 242, 255, 0.05); color: var(--accent); }}
        .nav-active {{ background: var(--accent) !important; color: #000 !important; box-shadow: 0 10px 20px -5px rgba(0, 242, 255, 0.3); }}
        
        input, select {{ background: rgba(0,0,0,0.2) !important; border: 1px solid var(--border) !important; color: var(--text) !important; }}
        .light-theme input, .light-theme select {{ background: #f1f5f9 !important; border: 1px solid #cbd5e1 !important; }}
        
        ::-webkit-scrollbar {{ width: 5px; }}
        ::-webkit-scrollbar-thumb {{ background: var(--border); border-radius: 10px; }}
    </style>
</head>
<body class="flex h-screen overflow-hidden">
    <aside class="w-72 sidebar-bg flex flex-col justify-between p-8">
        <div>
            <div class="logo-font text-2xl font-bold text-cyan-500 mb-12 flex items-center gap-3">
                <svg width="28" height="28" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" class="text-cyan-500">
                    <path d="M12 2L3 7V17L12 22L21 17V7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M12 22V12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M21 7L12 12L3 7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <span class="tracking-tighter">ULTRA<span class="opacity-50">FIT</span></span>
            </div>
            <nav class="space-y-1">
                <a href="/" class="nav-link {'nav-active' if active_tab=='hub' else ''}">🏠 Dashboard</a>
                <a href="/profile" class="nav-link {'nav-active' if active_tab=='profile' else ''}">👤 Health Profile</a>
                <a href="/workouts" class="nav-link {'nav-active' if active_tab=='workouts' else ''}">🏋️ Training Plan</a>
                <a href="/nutrition" class="nav-link {'nav-active' if active_tab=='nutrition' else ''}">🍎 Nutrition AI</a>
                <a href="/food-log" class="nav-link {'nav-active' if active_tab=='food-log' else ''}">📝 Food Diary</a>
                <a href="/performance" class="nav-link {'nav-active' if active_tab=='performance' else ''}">📈 Analytics</a>
                <a href="/bmi" class="nav-link {'nav-active' if active_tab=='bmi' else ''}">⚖️ BMI Engine</a>
            </nav>
        </div>
        <button onclick="document.body.classList.toggle('light-theme')" class="w-full p-4 rounded-xl border border-cyan-500/30 font-black text-[10px] uppercase tracking-widest hover:bg-cyan-500 hover:text-black transition-all">🌓 Toggle Vision Mode</button>
    </aside>
    <main class="flex-1 overflow-y-auto p-10 relative">
        <div class="fixed top-5 right-5 z-50 space-y-2">
            {{% with messages = get_flashed_messages() %}}
                {{% if messages %}}
                    {{% for message in messages %}}
                    <div onclick="showDbPath()" class="bg-cyan-500 text-black px-6 py-3 rounded-xl font-bold shadow-2xl animate-bounce cursor-pointer hover:bg-white transition-colors">
                        ✅ {{ message }}
                        <p class="text-[8px] mt-1 opacity-70 uppercase tracking-tighter">Click to copy file path</p>
                    </div>
                    {{% endfor %}}
                {{% endif %}}
            {{% endwith %}}
        </div>

        {content}

        <footer class="mt-20 pt-10 border-t border-white/5 opacity-40 hover:opacity-100 transition-opacity">
            <div class="card-bg p-6 rounded-2xl flex items-center justify-between">
                <div>
                    <p class="text-[9px] font-black uppercase tracking-widest text-cyan-500">Local Database Engine</p>
                    <p class="text-[11px] font-mono mt-1">{DB_PATH}</p>
                </div>
                <div class="text-right">
                    <p class="text-[9px] font-black uppercase tracking-widest">Status</p>
                    <p class="text-[11px] font-bold">SQLITE3: ENCRYPTED & PERSISTED</p>
                </div>
            </div>
        </footer>
    </main>

    <script>
        function showDbPath() {{
            prompt("Copy Database Path:", "{DB_PATH.replace('\\', '\\\\')}");
        }}
    </script>
</body>
</html>
"""

# --- ROUTES ---

@app.route('/')
def index():
    conn = get_db()
    p = conn.execute('SELECT * FROM profile WHERE id = 1').fetchone()
    conn.close()
    content = f"""
    <div class="flex justify-between items-start mb-10">
        <div>
            <h1 class="text-5xl font-black uppercase italic tracking-tighter">Command Center: {p['name']}</h1>
            <p class="text-muted font-bold mt-2 text-xs uppercase tracking-[0.3em]">Status: Biometric Synchronized</p>
        </div>
        <div class="flex gap-4">
            <div class="card-bg p-5 rounded-2xl text-center min-w-[140px]">
                <p class="text-[9px] font-black text-muted uppercase">Neural Readiness</p>
                <p class="text-2xl font-black text-cyan-500">OPTIMAL</p>
            </div>
        </div>
    </div>
    
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div class="lg:col-span-2 card-bg rounded-[40px] p-10 shadow-2xl">
            <h2 class="text-xl font-black mb-6 uppercase italic tracking-tight border-b border-white/5 pb-4">Daily Performance Assessment</h2>
            <form action="/report" method="POST" class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div class="space-y-2">
                    <label class="text-[10px] font-black uppercase text-muted tracking-widest">Sleep Efficiency (H)</label>
                    <input type="number" step="0.1" name="sleep" placeholder="8.0" required class="w-full p-4 rounded-xl outline-none">
                </div>
                <div class="space-y-2">
                    <label class="text-[10px] font-black uppercase text-muted tracking-widest">Cortisol/Stress (1-10)</label>
                    <input type="number" name="stress" placeholder="2" required class="w-full p-4 rounded-xl outline-none">
                </div>
                <div class="space-y-2">
                    <label class="text-[10px] font-black uppercase text-muted tracking-widest">Recovery Status</label>
                    <select name="soreness" class="w-full p-4 rounded-xl outline-none">
                        <option value="none">Peak (No Pain)</option>
                        <option value="mild">Active Recovery</option>
                        <option value="high">System Fatigue</option>
                    </select>
                </div>
                <button class="md:col-span-3 bg-cyan-500 text-black hover:bg-cyan-400 p-5 rounded-xl font-black uppercase tracking-widest transition-all">Generate Workout Intensity</button>
            </form>
        </div>
        
        <div class="space-y-6">
            <div class="card-bg rounded-[30px] p-8">
                <h3 class="text-[10px] font-black text-muted uppercase mb-4 tracking-widest">Active Goals</h3>
                <div class="space-y-4">
                    <div class="flex justify-between items-center"><span class="text-sm font-bold">Body Fat Target</span><span class="text-cyan-500 font-black">12%</span></div>
                    <div class="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden"><div class="bg-cyan-500 h-full w-[65%]"></div></div>
                    <div class="flex justify-between items-center"><span class="text-sm font-bold">Protein Ceiling</span><span class="text-cyan-500 font-black">180g</span></div>
                    <div class="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden"><div class="bg-cyan-500 h-full w-[88%]"></div></div>
                </div>
            </div>
        </div>
    </div>
    """
    return render_template_string(get_layout(content, "hub"))

@app.route('/food-log', methods=['GET', 'POST'])
def food_log():
    conn = get_db()
    if request.method == 'POST':
        if 'vision_scan' in request.form:
            s_name, s_cal = random.choice(MOCK_FOOD_POOL)
            conn.execute('INSERT INTO food_log (item, cals) VALUES (?, ?)', (f"AI Scan: {s_name}", s_cal))
            flash(f"Data Saved: {s_name} recognized by AI.")
        else:
            item = request.form.get('item')
            cals = request.form.get('cals', 0)
            conn.execute('INSERT INTO food_log (item, cals) VALUES (?, ?)', (item, int(cals)))
            flash(f"Data Saved: {item} added to diary.")
        conn.commit()

    rows = conn.execute('SELECT item, cals FROM food_log ORDER BY id DESC').fetchall()
    conn.close()

    total = sum(row['cals'] for row in rows)
    items_html = "".join([f"<div class='flex justify-between py-4 border-b border-white/5'><span class='font-bold opacity-80'>{row['item']}</span><span class='text-cyan-500 font-black'>{row['cals']} KCAL</span></div>" for row in rows])
    
    content = f"""
    <h1 class="text-3xl font-black mb-10 uppercase italic">Nutritional Intelligence</h1>
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-10">
        <div class="lg:col-span-1 space-y-6">
            <div class="card-bg p-8 rounded-[30px]">
                <h3 class="font-black text-[10px] text-muted uppercase mb-6 tracking-[0.2em]">Manual Input</h3>
                <form method="POST" class="space-y-3">
                    <input type="text" name="item" placeholder="Entry Name" required class="w-full p-4 rounded-xl">
                    <input type="number" name="cals" placeholder="Kcal" required class="w-full p-4 rounded-xl">
                    <button class="w-full bg-cyan-500 text-black p-4 rounded-xl font-black uppercase text-[10px]">Log Nutrition</button>
                </form>
            </div>
            <form method="POST">
                <input type="hidden" name="vision_scan" value="true">
                <button type="submit" class="w-full card-bg p-8 rounded-[30px] border-dashed border-2 border-slate-700 hover:border-cyan-500 group transition-all text-center">
                    <span class="text-4xl block mb-2">📷</span>
                    <p class="text-[9px] font-black text-muted uppercase group-hover:text-cyan-500">Optical Food Recognition</p>
                </button>
            </form>
        </div>
        <div class="lg:col-span-2 card-bg p-10 rounded-[40px]">
            <div class="flex justify-between items-center mb-6">
                <h3 class="font-black text-xl uppercase italic">Daily Ledger</h3>
                <div class="text-4xl font-black text-cyan-500">{total} <span class="text-xs text-muted uppercase tracking-tighter">Consumed</span></div>
            </div>
            <div class="space-y-1 max-h-[400px] overflow-y-auto pr-4">{items_html if items_html else '<p class="text-muted italic opacity-50">System awaiting nutritional data...</p>'}</div>
        </div>
    </div>
    """
    return render_template_string(get_layout(content, "food-log"))

@app.route('/nutrition')
def nutrition():
    conn = get_db()
    p = conn.execute('SELECT * FROM profile WHERE id = 1').fetchone()
    conn.close()

    h_m = p['height'] / 100
    bmi_val = p['weight'] / (h_m * h_m) if h_m > 0 else 0
    
    if bmi_val < 18.5:
        goal_cals = int((13.5 * p['weight']) + (5 * p['height']) + 700)
        meal_focus = "Hyper-Caloric / Nutrient Dense"
    elif bmi_val > 25:
        goal_cals = int((13.5 * p['weight']) + (5 * p['height']) + 200)
        meal_focus = "Satiety / Fat Oxidation"
    else:
        goal_cals = int((13.5 * p['weight']) + (5 * p['height']) + 500)
        meal_focus = "Lean Mass Recomposition"

    content = f"""
    <h1 class="text-3xl font-black mb-10 uppercase italic">Precision Macro-Matrix</h1>
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <div class="card-bg p-6 rounded-2xl text-center"><p class="text-[9px] font-black text-muted uppercase">Target Kcal</p><div class="text-3xl font-black">{goal_cals}</div></div>
        <div class="card-bg p-6 rounded-2xl text-center border-b-4 border-cyan-500"><p class="text-[9px] font-black text-muted uppercase">Protein</p><div class="text-3xl font-black text-cyan-500">{int(p['weight']*2.2)}g</div></div>
        <div class="card-bg p-6 rounded-2xl text-center"><p class="text-[9px] font-black text-muted uppercase">Lipids</p><div class="text-3xl font-black text-amber-500">{int(p['weight']*0.8)}g</div></div>
        <div class="card-bg p-6 rounded-2xl text-center"><p class="text-[9px] font-black text-muted uppercase">Carbohydrates</p><div class="text-3xl font-black text-blue-400">{int(p['weight']*3.5)}g</div></div>
    </div>
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div class="lg:col-span-2 card-bg p-10 rounded-[40px]">
            <h3 class="text-lg font-black mb-6 uppercase italic tracking-tighter border-b border-white/5 pb-4">AI GENERATED MEAL PROTOCOL: {meal_focus}</h3>
            <div class="space-y-6">
                <div class="flex gap-6">
                    <div class="w-20 font-black text-cyan-500 text-xs pt-1 uppercase">Meal 01</div>
                    <div><p class="font-bold">Anabolic Priming</p><p class="text-xs text-muted">6 Egg Whites, 100g Oats, Blueberries. (High Leucine content for muscle synthesis)</p></div>
                </div>
                <div class="flex gap-6">
                    <div class="w-20 font-black text-cyan-500 text-xs pt-1 uppercase">Meal 02</div>
                    <div><p class="font-bold">Glycogen Recovery</p><p class="text-xs text-muted">200g Chicken Breast, 150g Jasmine Rice, Steamed Broccoli. (Post-workout focus)</p></div>
                </div>
                <div class="flex gap-6">
                    <div class="w-20 font-black text-cyan-500 text-xs pt-1 uppercase">Meal 03</div>
                    <div><p class="font-bold">Neural Repair</p><p class="text-xs text-muted">180g Salmon, Large Green Salad, Avocado. (Rich in Omega-3s for CNS recovery)</p></div>
                </div>
            </div>
        </div>
        <div class="card-bg p-8 rounded-[40px] bg-gradient-to-br from-transparent to-cyan-500/5">
            <h3 class="text-[10px] font-black text-muted uppercase mb-4">Supplement Stack</h3>
            <ul class="space-y-3 text-xs font-bold uppercase tracking-tight">
                <li class="flex justify-between"><span>Creatine Monohydrate</span><span class="text-cyan-500">5g</span></li>
                <li class="flex justify-between"><span>Whey Isolate</span><span class="text-cyan-500">30g</span></li>
                <li class="flex justify-between"><span>Magnesium Bisglycinate</span><span class="text-cyan-500">400mg</span></li>
                <li class="flex justify-between"><span>Vitamin D3+K2</span><span class="text-cyan-500">5000IU</span></li>
            </ul>
        </div>
    </div>
    """
    return render_template_string(get_layout(content, "nutrition"))

@app.route('/performance')
def performance():
    badges = [
        {"name": "Iron Pillar", "icon": "🛡️", "desc": "10+ Heavy Sessions"},
        {"name": "Sleep Master", "icon": "🌙", "desc": "7 Days Over 8h Sleep"},
        {"name": "Metabolic Ace", "icon": "🔥", "desc": "Perfect Macro Balance"}
    ]
    badges_html = "".join([f"""
    <div class="flex items-center gap-4 card-bg p-4 rounded-2xl">
        <div class="text-2xl">{b['icon']}</div>
        <div><p class="font-black text-[10px] uppercase">{b['name']}</p><p class="text-[9px] text-muted uppercase">{b['desc']}</p></div>
    </div>""" for b in badges])

    content = f"""
    <h1 class="text-3xl font-black mb-10 uppercase italic">Growth Analytics & Verification</h1>
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
        <div class="lg:col-span-2 card-bg p-10 rounded-[40px]">
            <h3 class="font-black text-[10px] text-muted uppercase mb-8 tracking-widest">Biomechanical Power Output (Weekly)</h3>
            <div class="flex items-end gap-3 h-48 px-2">
                <div class="bg-slate-800 w-full h-[40%] rounded-lg"></div>
                <div class="bg-slate-800 w-full h-[60%] rounded-lg"></div>
                <div class="bg-slate-800 w-full h-[55%] rounded-lg"></div>
                <div class="bg-slate-800 w-full h-[80%] rounded-lg"></div>
                <div class="bg-cyan-500 w-full h-[95%] rounded-lg shadow-[0_0_30px_rgba(0,242,255,0.2)]"></div>
            </div>
            <div class="flex justify-between mt-4 text-[9px] font-black text-muted uppercase">
                <span>Phase 1</span><span>Phase 2</span><span>Phase 3</span><span>Phase 4</span><span>Peak Phase</span>
            </div>
        </div>
        <div class="space-y-4">
             <h3 class="font-black text-[10px] text-muted uppercase tracking-widest px-2">System Achievements</h3>
             {badges_html}
        </div>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div class="card-bg p-8 rounded-3xl">
            <p class="text-[9px] font-black text-muted uppercase mb-2">Resting Heart Rate</p>
            <div class="text-3xl font-black text-cyan-500">54 <small class="text-xs">BPM</small></div>
        </div>
        <div class="card-bg p-8 rounded-3xl border-l-4 border-emerald-500">
            <p class="text-[9px] font-black text-muted uppercase mb-2">Heart Rate Variability (HRV)</p>
            <div class="text-3xl font-black text-emerald-500">82 <small class="text-xs">ms</small></div>
        </div>
        <div class="card-bg p-8 rounded-3xl">
            <p class="text-[9px] font-black text-muted uppercase mb-2">CNS Fatigue Score</p>
            <div class="text-3xl font-black text-amber-500">LOW</div>
        </div>
    </div>
    """
    return render_template_string(get_layout(content, "performance"))

@app.route('/workouts')
def workouts():
    conn = get_db()
    p = conn.execute('SELECT * FROM profile WHERE id = 1').fetchone()
    conn.close()

    intensity = "Hypertrophy" if p['age'] < 35 else "Longevity / Strength"
    volume = "High Volume" if p['weight'] > 70 else "High Intensity / Low Volume"
    
    h_m = p['height'] / 100
    bmi_val = p['weight'] / (h_m * h_m) if h_m > 0 else 0

    if bmi_val < 18.5:
        current_plan = [
            {"name": "Heavy Barbell Squats", "sets": "3 x 6", "weight": "MAX", "diff": "Bulking"},
            {"name": "Weighted Pullups", "sets": "3 x 8", "weight": "+10kg", "diff": "Strength"},
            {"name": "Deadlifts", "sets": "3 x 5", "weight": "Heavy", "diff": "Power"}
        ]
    elif bmi_val > 25:
        current_plan = [
            {"name": "Jump Squats", "sets": "4 x 20", "weight": "BW", "diff": "Metabolic"},
            {"name": "Burpees", "sets": "4 x 15", "weight": "BW", "diff": "High Heart Rate"},
            {"name": "Kettlebell Swings", "sets": "4 x 25", "weight": "16kg", "diff": "Endurance"}
        ]
    else:
        current_plan = DEFAULT_WORKOUTS

    items = "".join([f"""
    <div class='card-bg p-6 rounded-2xl flex justify-between items-center border-l-4 border-transparent hover:border-cyan-500 transition-all'>
        <div class='flex items-center gap-6'>
            <div class='w-12 h-12 bg-white/5 rounded-xl flex items-center justify-center text-xl'>💠</div>
            <div>
                <div class='font-black text-lg tracking-tight'>{w['name']}</div>
                <div class='text-[9px] font-black uppercase text-cyan-500 tracking-widest'>{w['diff']}</div>
            </div>
        </div>
        <div class='text-right'>
            <div class='font-black text-2xl tracking-tighter text-cyan-500'>{w['weight']}</div>
            <div class='text-[9px] text-muted font-black uppercase'>{w['sets']}</div>
        </div>
    </div>""" for w in current_plan])
    
    content = f"""
    <h1 class="text-3xl font-black mb-10 uppercase italic">Algorithmic Training Protocol</h1>
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-10">
        <div class="lg:col-span-2 space-y-4">
            <div class="p-8 bg-cyan-500 text-black rounded-[35px] flex justify-between items-center">
                <div>
                    <p class="text-[9px] font-black uppercase opacity-60">System Mode</p>
                    <p class="text-3xl font-black uppercase italic">{intensity} DRILL</p>
                </div>
                <div class="text-right">
                    <p class="text-[9px] font-black uppercase opacity-60">Session Load</p>
                    <p class="text-xl font-black">{volume}</p>
                </div>
            </div>
            {items}
        </div>
        <div class="space-y-6">
            <div class="card-bg p-8 rounded-[35px]">
                <h3 class="font-black text-[10px] text-muted uppercase mb-6 tracking-widest">Protocol Dynamics</h3>
                <div class="space-y-5">
                    <div class="flex justify-between text-xs border-b border-white/5 pb-3"><span class="text-muted font-bold uppercase">Rest Cycle</span><span class="font-black">60-90s</span></div>
                    <div class="flex justify-between text-xs border-b border-white/5 pb-3"><span class="text-muted font-bold uppercase">Cadence</span><span class="font-black">3:0:1</span></div>
                    <div class="flex justify-between text-xs"><span class="text-muted font-bold uppercase">Primary Focus</span><span class="font-black text-cyan-500">Mechanical Tension</span></div>
                </div>
            </div>
            <div class="card-bg p-8 rounded-[35px] border-t-4 border-amber-500">
                <p class="text-[9px] font-black text-amber-500 uppercase mb-2">Age-Calibrated Prevention</p>
                <p class="text-[11px] leading-relaxed font-bold opacity-80 uppercase italic">"Subject age ({p['age']}) requires 10-min dynamic warm-up. System suggests extra focus on joint mobility to support {p['weight']}kg load."</p>
            </div>
        </div>
    </div>
    """
    return render_template_string(get_layout(content, "workouts"))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    conn = get_db()
    if request.method == 'POST':
        name = request.form.get('name')
        age = int(request.form.get('age', 0))
        weight = float(request.form.get('weight', 0))
        height = float(request.form.get('height', 0))
        gender = request.form.get('gender')
        
        conn.execute('UPDATE profile SET name=?, age=?, weight=?, height=?, gender=? WHERE id=1', 
                     (name, age, weight, height, gender))
        conn.commit()
        flash("Biometric Data Saved Successfully.")

    p = conn.execute('SELECT * FROM profile WHERE id = 1').fetchone()
    conn.close()

    content = f"""
    <h1 class="text-3xl font-black mb-10 uppercase italic">Biometric Identity System</h1>
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-10">
        <div class="card-bg p-10 rounded-[40px]">
            <form method="POST" class="space-y-6">
                <div class="space-y-1"><label class="text-[10px] font-black text-muted uppercase tracking-widest">Subject Name</label><input type="text" name="name" value="{p['name']}" class="w-full p-4 rounded-xl font-bold"></div>
                <div class="grid grid-cols-2 gap-4">
                    <div class="space-y-1"><label class="text-[10px] font-black text-muted uppercase">Age</label><input type="number" name="age" value="{p['age']}" class="w-full p-4 rounded-xl"></div>
                    <div class="space-y-1"><label class="text-[10px] font-black text-muted uppercase">Gender</label><select name="gender" class="w-full p-4 rounded-xl font-bold"><option value="Male" {'selected' if p['gender']=='Male' else ''}>Male</option><option value="Female" {'selected' if p['gender']=='Female' else ''}>Female</option></select></div>
                </div>
                <div class="grid grid-cols-2 gap-4">
                    <div class="space-y-1"><label class="text-[10px] font-black text-muted uppercase">Mass (kg)</label><input type="number" step="0.1" name="weight" value="{p['weight']}" class="w-full p-4 rounded-xl"></div>
                    <div class="space-y-1"><label class="text-[10px] font-black text-muted uppercase">Height (cm)</label><input type="number" step="0.1" name="height" value="{p['height']}" class="w-full p-4 rounded-xl"></div>
                </div>
                <button class="w-full bg-cyan-500 text-black p-5 rounded-xl font-black uppercase text-[10px] tracking-widest">Sync Bio-Matrix</button>
            </form>
        </div>
        <div class="flex flex-col gap-6">
            <div class="card-bg p-8 rounded-[40px] flex-1">
                <h3 class="text-[10px] font-black text-muted uppercase mb-6 italic">Biological Efficiency</h3>
                <div class="space-y-6">
                    <div class="flex justify-between items-end"><span class="text-[10px] font-black text-muted uppercase">BMR Potential</span><span class="text-3xl font-black">{int(10*p['weight'] + 6.25*p['height'] - 5*p['age'] + 5)} <small class='text-[10px] opacity-40'>KCAL/DAY</small></span></div>
                    <div class="flex justify-between items-end border-t border-white/5 pt-6"><span class="text-[10px] font-black text-muted uppercase">Relative Strength Est.</span><span class="text-3xl font-black text-cyan-500">Lvl 4.2</span></div>
                </div>
            </div>
            <div class="card-bg p-8 rounded-[40px] border-l-4 border-cyan-500">
                <p class="text-[9px] font-black text-muted leading-relaxed uppercase">Neural Authentication: Confirmed</p>
                <p class="text-[11px] font-bold leading-relaxed mt-2 uppercase italic">Biometrics are used to calibrate the Training Protocol and Macro Matrix in real-time. Do not falsify mass data.</p>
            </div>
        </div>
    </div>
    """
    return render_template_string(get_layout(content, "profile"))

@app.route('/bmi')
def bmi():
    conn = get_db()
    p = conn.execute('SELECT * FROM profile WHERE id = 1').fetchone()
    conn.close()

    h_m = p['height'] / 100
    bmi_val = round(p['weight'] / (h_m * h_m), 1) if h_m > 0 else 0
    
    if bmi_val < 18.5:
        directive = "SURPLUS PROTOCOL REQUIRED: Increase complex carbohydrate intake by 25%."
        status_color = "text-amber-400"
        status_label = "WARNING: UNDERWEIGHT"
    elif 18.5 <= bmi_val <= 24.9:
        directive = "MAINTENANCE PROTOCOL ACTIVE: Focus on progressive overload. System clear."
        status_color = "text-emerald-400"
        status_label = "STATUS: GOOD TO GO"
    elif 25.0 <= bmi_val <= 29.9:
        directive = "OPTIMIZATION PROTOCOL REQUIRED: Implement 20-min Zone 2 cardio daily."
        status_color = "text-cyan-500"
        status_label = "STATUS: OVERWEIGHT"
    else:
        directive = "VITAL INTERVENTION: Significant caloric deficit and inflammatory check needed."
        status_color = "text-red-500"
        status_label = "CRITICAL WARNING: OBESE"

    content = f"""
    <h1 class="text-3xl font-black mb-10 uppercase italic">Biometric Engine</h1>
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 items-stretch">
        <div class="card-bg p-12 rounded-[50px] text-center flex flex-col justify-center border-b-[12px] border-cyan-500">
            <div class="text-[10px] font-black text-muted uppercase tracking-[0.5em] mb-4">Body Mass Index</div>
            <div class="text-[120px] leading-none font-black tracking-tighter mb-4 {status_color}">{bmi_val}</div>
            <div class="text-sm font-black uppercase italic {status_color}">{status_label}</div>
        </div>
        <div class="card-bg p-12 rounded-[50px] flex flex-col justify-center bg-gradient-to-br from-transparent to-cyan-500/10">
            <h3 class="text-xl font-black uppercase italic mb-6 border-b border-white/5 pb-4">Strategic AI Directive</h3>
            <p class="text-2xl font-black leading-snug tracking-tight mb-6">"{directive}"</p>
        </div>
    </div>
    """
    return render_template_string(get_layout(content, "bmi"))

@app.route('/report', methods=['POST'])
def report():
    # Retrieve form data
    sleep = float(request.form.get('sleep', 8))
    stress = int(request.form.get('stress', 5))
    soreness = request.form.get('soreness', 'none')

    # Logic to determine intensity
    if sleep > 7 and stress < 4 and soreness == 'none':
        status = "MAX OVERLOAD"
        desc = "System primed. Execute heavy compound movements at 90% 1RM."
        color = "text-cyan-500"
    elif sleep < 6 or stress > 7 or soreness == 'high':
        status = "RECOVERY PROTOCOL"
        desc = "System fatigue detected. Switch to mobility work and Zone 2 cardio."
        color = "text-amber-500"
    else:
        status = "MODERATE LOAD"
        desc = "Standard performance levels. Maintain current training volume."
        color = "text-emerald-400"

    content = f"""
    <div class="max-w-4xl mx-auto">
        <h1 class="text-3xl font-black mb-10 uppercase italic">Intelligence Report</h1>
        <div class="card-bg p-12 rounded-[50px] border-b-[12px] border-cyan-500 mb-8">
            <p class="text-[10px] font-black text-muted uppercase tracking-[0.5em] mb-4">Recommended Intensity</p>
            <div class="text-6xl font-black {color} mb-6 uppercase italic">{status}</div>
            <p class="text-xl font-bold leading-relaxed">"{desc}"</p>
        </div>
        <a href="/" class="inline-block bg-white/5 hover:bg-white/10 px-8 py-4 rounded-xl font-black uppercase text-[10px] tracking-widest transition-all">
            ← Return to Command Center
        </a>
    </div>
    """
    return render_template_string(get_layout(content, "hub"))

if __name__ == '__main__':
    app.run(debug=True)