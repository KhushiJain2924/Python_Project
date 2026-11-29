"""
MidnightBites — CHRIST University

A Streamlit dashboard for affordable late-night food choices.

Main features:
1. Filter meals by budget, diet, source, preparation time, and opening hours.
2. Recommend meals based on the student's goal.
3. Compare meal prices and estimate monthly savings.
4. Build a meal plate and track water intake.
5. Add new meals and download menu or meal history as CSV.

Run the app from the VS Code terminal:
    streamlit run app.py

The menu, prices, nutrition values, and opening hours are sample data.
"""
import streamlit as st
import pandas as pd
import altair as alt
import datetime as dt
import html
from zoneinfo import ZoneInfo
st.set_page_config(page_title='MidnightBites | CHRIST University', page_icon='🌙', layout='wide')
# -------------------- 1. SAMPLE MENU DATA --------------------
delivery_price = 320
meal_columns = ['Meal', 'Source', 'Diet', 'Price', 'Kcal', 'Protein', 'Fibre', 'Fried', 'Prep', 'Start', 'End', 'Emoji']
sample_meals = [('Poha with Peanuts', 'Campus Canteen', 'Veg', 40, 320, 8, 3, 0, 5, 19, 2, '🍛'), ('Egg Bhurji + 2 Roti', 'Campus Canteen', 'Egg', 60, 420, 22, 3, 0, 10, 19, 2, '🍳'), ('Curd Rice', 'Campus Canteen', 'Veg', 45, 350, 10, 2, 0, 5, 19, 3, '🥣'), ('Idli (3) + Sambar', 'Night Eatery', 'Veg', 50, 290, 9, 4, 0, 10, 20, 4, '🫓'), ('Sprouts Chaat', 'Night Eatery', 'Veg', 50, 230, 14, 8, 0, 8, 18, 1, '🥗'), ('Paneer Wrap', 'Night Eatery', 'Veg', 90, 480, 20, 4, 0, 12, 18, 2, '🌯'), ('Chicken Roll', 'Night Eatery', 'Non-veg', 110, 520, 24, 3, 1, 12, 18, 3, '🌯'), ('Masala Dosa', 'Night Eatery', 'Veg', 70, 430, 9, 3, 1, 12, 7, 23, '🥞'), ('Oats & Banana Bowl', 'Hostel Room', 'Veg', 25, 300, 10, 6, 0, 5, 0, 24, '🥣'), ('Peanut Butter Banana Toast', 'Hostel Room', 'Veg', 30, 330, 11, 5, 0, 3, 0, 24, '🍞'), ('Kettle Veg Upma', 'Hostel Room', 'Vegan', 20, 280, 7, 3, 0, 7, 0, 24, '🍲'), ('Roasted Chana + Makhana Mix', 'Hostel Room', 'Vegan', 25, 260, 12, 8, 0, 0, 0, 24, '🥜'), ('Boiled Egg Salad', 'Hostel Room', 'Egg', 30, 230, 16, 2, 0, 10, 0, 24, '🥚'), ('Curd + Fruit Bowl', 'Hostel Room', 'Veg', 35, 220, 8, 4, 0, 2, 0, 24, '🍓'), ('Delivery: Loaded Maggi Combo', 'Delivery App', 'Veg', 320, 650, 14, 2, 1, 30, 0, 24, '🍜'), ('Delivery: Chicken Biryani', 'Delivery App', 'Non-veg', 340, 780, 28, 2, 1, 35, 0, 24, '🍗')]
# -------------------- 2. SESSION AND THEME SETTINGS --------------------
session = st.session_state
session.setdefault('menu', pd.DataFrame(sample_meals, columns=meal_columns))
session.setdefault('plate', [])
session.setdefault('log', [])
session.setdefault('water', 0)
# Each theme stores colors for the background, text, cards, buttons, and charts.
# Hex color format: #RRGGBB (red, green, blue).
theme_options = {'🌿 Light': {'background_start': '#f3fcf0', 'background_end': '#e0f4dc', 'sidebar_background': '#d9f0d5', 'card_background': '#ffffff', 'border_color': '#b7e4c0', 'text_color': '#14402a', 'muted_text_color': '#3f6e52', 'accent_color': '#2d9a52', 'accent_light_color': '#74c69d', 'pill_background': '#d8f3dc', 'pill_text_color': '#1b5e34', 'hero_start_color': '#b7e4c0', 'hero_middle_color': '#d8f3dc', 'hero_end_color': '#a8dfb4', 'input_background': '#ffffff', 'progress_track_color': '#d8efd8', 'shadow_color': '#2d9a5233', 'chart_color_range': '["#1b7f3b","#52b788","#95d5b2","#d9663f"]'}, '🌲 Dark': {'background_start': '#0b1c12', 'background_end': '#12291b', 'sidebar_background': '#08150d', 'card_background': '#163020', 'border_color': '#2f6342', 'text_color': '#e4f7e1', 'muted_text_color': '#a7d6b5', 'accent_color': '#3fae68', 'accent_light_color': '#74c69d', 'pill_background': '#21503a', 'pill_text_color': '#d8f3dc', 'hero_start_color': '#1b4d32', 'hero_middle_color': '#25613f', 'hero_end_color': '#17412b', 'input_background': '#10261a', 'progress_track_color': '#0b1c12', 'shadow_color': '#00000066', 'chart_color_range': '["#52b788","#95d5b2","#2d9a52","#ef8354"]'}}
# -------------------- 3. USER FILTERS --------------------
with st.sidebar:
    st.markdown('### 🌗 Theme')
    st.radio('Theme', list(theme_options), key='mode', horizontal=True, label_visibility='collapsed')
    st.markdown('### 🎛️ Your Filters')
    max_budget = st.slider('Max budget per meal (₹)', 20, 400, 120, 5)
    selected_diets = st.multiselect('Diet', ['Veg', 'Vegan', 'Egg', 'Non-veg'], ['Veg', 'Vegan', 'Egg', 'Non-veg'])
    available_sources = sorted(session.menu.Source.unique())
    selected_sources = st.multiselect('Where from', available_sources, [s for s in available_sources if s != 'Delivery App'])
    max_prep_time = st.slider('Max prep / wait (min)', 0, 40, 20)
    show_open_only = st.toggle("Only show what's open now", True)
    st.toggle('🕒 Simulate time (for demo)', key='sim')
    if session.sim:
        st.time_input('Pretend it is', dt.time(0, 30), key='simt')
    st.caption('Prices & timings are editable sample data. Add real ones in the Add Meal tab.')
theme_colors = theme_options[session.mode]
custom_css = """<style>
.stApp{background:linear-gradient(135deg,§background_start§,§background_end§)!important}
[data-testid=stHeader]{background:transparent!important}
[data-testid=stHeader] *{color:§text_color§!important}
[data-testid=stSidebar]{background:§sidebar_background§!important;border-right:1px solid §border_color§}
.stApp,.stApp p,.stApp li,.stApp label,.stApp small,.stApp [data-testid=stMarkdownContainer],.stApp [data-testid=stWidgetLabel] p{color:§text_color§!important}
.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp h5{color:§text_color§!important}
.stApp [data-testid=stCaptionContainer],.stApp [data-testid=stCaptionContainer] *,.stApp .mut{color:§muted_text_color§!important}
.stApp div[data-baseweb=input],.stApp div[data-baseweb=base-input],.stApp div[data-baseweb=select]>div,.stApp textarea,.stApp input{background:§input_background§!important;color:§text_color§!important;border-color:§border_color§!important}
.stApp div[data-baseweb=select] *,.stApp [data-testid=stNumberInputContainer] button{color:§text_color§!important}
.stApp [data-testid=stNumberInputContainer] button{background:§input_background§!important}
div[data-baseweb=popover] ul,div[data-baseweb=popover] li,div[data-baseweb=popover] div[role=listbox]{background:§input_background§!important}
div[data-baseweb=popover] *{color:§text_color§!important}
div[data-baseweb=popover] li:hover{background:§pill_background§!important}
.stApp span[data-baseweb=tag]{background:§accent_color§!important}
.stApp span[data-baseweb=tag] *{color:#fff!important}
.stApp button[data-baseweb=tab]{background:transparent!important}
.stApp button[data-baseweb=tab] p{color:§muted_text_color§!important;font-weight:600}
.stApp button[data-baseweb=tab][aria-selected=true] p{color:§accent_color§!important}
.stApp div[data-baseweb=tab-highlight]{background:§accent_color§!important;height:3px}
.stApp div[data-baseweb=tab-border]{background:§border_color§!important}
.stApp .stButton>button,.stApp [data-testid=stDownloadButton]>button,.stApp [data-testid=stFormSubmitButton]>button{background:§accent_color§!important;border:0!important;border-radius:12px;font-weight:600;transition:.2s}
.stApp .stButton>button:hover,.stApp [data-testid=stDownloadButton]>button:hover,.stApp [data-testid=stFormSubmitButton]>button:hover{transform:translateY(-2px);box-shadow:0 6px 16px §shadow_color§;filter:brightness(1.1)}
.stApp .stButton>button p,.stApp [data-testid=stDownloadButton]>button p,.stApp [data-testid=stFormSubmitButton]>button p{color:#fff!important}
.stApp [data-testid=stMetric]{background:§card_background§;border:1px solid §border_color§;border-radius:16px;padding:12px 16px;box-shadow:0 4px 14px §shadow_color§;animation:up .6s ease both}
.stApp [data-testid=stMetricValue],.stApp [data-testid=stMetricValue] *{color:§accent_color§!important}
.stApp [data-testid=stMetricLabel] *{color:§muted_text_color§!important}
.stApp [data-testid=stAlert]{background:§card_background§!important;border:1px solid §border_color§;border-left:5px solid §accent_color§;border-radius:14px}
.stApp [data-testid=stAlert] *{color:§text_color§!important}
.stApp [data-testid=stForm]{background:§card_background§;border:1px solid §border_color§;border-radius:18px}
.stApp [data-testid=stProgress] div[role=progressbar]{background:§progress_track_color§!important}
.stApp [data-testid=stProgress] div[role=progressbar]>div{background:linear-gradient(90deg,§accent_light_color§,§accent_color§)!important}
[data-testid=stToast]{background:§card_background§!important;border:1px solid §border_color§}
[data-testid=stToast] *{color:§text_color§!important}
.hero{background:linear-gradient(120deg,§hero_start_color§,§hero_middle_color§,§hero_end_color§);background-size:200% 200%;animation:flow 8s ease infinite;border-radius:22px;padding:24px 30px;position:relative;overflow:hidden;box-shadow:0 8px 24px §shadow_color§;border:1px solid §border_color§;margin-bottom:14px}
.hero h1{margin:0;padding:0;font-size:2.1rem;position:relative;z-index:2}
.stApp .hero p{margin:6px 0 0;color:§muted_text_color§!important;position:relative;z-index:2}
.float{position:absolute;font-size:2rem;opacity:.5;animation:rise 7s linear infinite;z-index:1}
.card{background:§card_background§;border:1px solid §border_color§;border-radius:18px;padding:16px;margin-bottom:8px;animation:up .6s ease both;transition:.25s}
.card:hover{transform:translateY(-6px);box-shadow:0 12px 26px §shadow_color§}
.card h4{margin:4px 0 8px;padding:0}.card p{margin:8px 0 0}
.em{font-size:2.4rem;animation:bob 2.4s ease-in-out infinite;display:inline-block}
.stApp .pill{background:§pill_background§;color:§pill_text_color§!important;border-radius:20px;padding:2px 10px;font-size:.75rem;margin-right:5px;display:inline-block;margin-bottom:4px}
.bar{background:§progress_track_color§;border-radius:10px;height:9px;margin:8px 0 4px;overflow:hidden}
.bar div{background:linear-gradient(90deg,§accent_light_color§,§accent_color§);height:9px;border-radius:10px;animation:grow 1.2s ease}
.stApp .live{display:inline-block;background:§accent_color§;color:#fff!important;border-radius:20px;padding:6px 14px;animation:pulse 2s infinite;font-weight:700;white-space:nowrap}
.tw{overflow-x:auto;border:1px solid §border_color§;border-radius:16px;background:§card_background§;animation:up .6s ease both;margin-bottom:8px}
.tw table{width:100%;border-collapse:collapse;font-size:.92rem}
.stApp .tw th{background:§pill_background§;color:§pill_text_color§!important;text-align:left;padding:10px 12px;white-space:nowrap}
.stApp .tw td{padding:9px 12px;border-top:1px solid §border_color§;color:§text_color§!important}
.tw tr:hover td{background:§background_end§}
.gl span{font-size:1.8rem;margin-right:4px;display:inline-block;animation:bob 2.4s ease-in-out infinite}
@keyframes flow{0%{background-position:0 50%}50%{background-position:100% 50%}100%{background-position:0 50%}}
@keyframes rise{from{transform:translateY(120px) rotate(0);opacity:0}30%{opacity:.6}to{transform:translateY(-120px) rotate(30deg);opacity:0}}
@keyframes up{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
@keyframes grow{from{width:0}}
@keyframes pulse{0%{box-shadow:0 0 0 0 §accent_color§99}70%{box-shadow:0 0 0 12px §accent_color§00}100%{box-shadow:0 0 0 0 §accent_color§00}}
@media(max-width:700px){.hero h1{font-size:1.5rem}.hero{padding:18px}}
</style>"""

for color_name, color_value in theme_colors.items():
    custom_css = custom_css.replace(f'§{color_name}§', color_value)
st.markdown(custom_css, unsafe_allow_html=True)

# -------------------- 4. HELPER FUNCTIONS --------------------
def get_current_time():
    return dt.datetime.combine(dt.date.today(), session.get('simt', dt.time(0, 30))) if session.get('sim') else dt.datetime.now(ZoneInfo('Asia/Kolkata'))

def is_meal_open(start_hour, end_hour, current_hour):
    # Handles opening hours that continue past midnight.
    if start_hour < end_hour:
        return start_hour <= current_hour < end_hour
    return current_hour >= start_hour or current_hour < end_hour

def calculate_health_score(meal):
    return int(max(0, min(100, 30 + meal.Protein * 2 + meal.Fibre * 3 - max(0, meal.Kcal - 600) / 8 - meal.Fried * 15)))

def get_time_based_tip(current_hour):
    if 0 <= current_hour < 2:
        return '🌙 Midnight Mode: pick light, protein-rich food to stay alert without a sugar crash.'
    if 2 <= current_hour < 5:
        return '😴 Deep Night: choose easy-to-digest meals (curd, idli, oats) and avoid heavy fried food.'
    if current_hour >= 21:
        return '🌃 Late Evening: a filling, balanced meal now keeps you going through the study session.'
    return '☀️ Daytime: the campus canteen is your cheapest option. Come back after 9 PM for Midnight Mode!'

def style_chart(column_c):
    return column_c.configure(background='transparent').configure_view(strokeWidth=0).configure_axis(labelColor=theme_colors['muted_text_color'], titleColor=theme_colors['text_color'], gridColor=theme_colors['border_color'], domainColor=theme_colors['border_color'], tickColor=theme_colors['border_color']).configure_title(color=theme_colors['text_color'], fontSize=15).configure_legend(labelColor=theme_colors['text_color'], titleColor=theme_colors['text_color'])

def display_table(column_d, cols):

    def format_table_cell(meal, column_name):
        cell_value = meal[column_name]
        if column_name == 'Price':
            return f'₹{cell_value}'
        if column_name == 'Health':
            return f"<div class='bar' style='min-width:90px'><div style='width:{cell_value}%'></div></div>{cell_value}/100"
        if column_name == 'Open':
            return '🟢 Open' if cell_value else '🔴 Closed'
        if column_name == 'Prep':
            return f'{cell_value} min'
        return html.escape(str(cell_value))
    table_header = ''.join((f"<th>{('' if column_c == 'Emoji' else column_c)}</th>" for column_c in cols))
    table_rows = ''.join(('<tr>' + ''.join((f'<td>{format_table_cell(meal, column_c)}</td>' for column_c in cols)) + '</tr>' for _, meal in column_d.iterrows()))
    st.markdown(f"<div class='tw'><table><tr>{table_header}</tr>{table_rows}</table></div>", unsafe_allow_html=True)
# -------------------- 5. FILTER THE MENU --------------------
current_time = get_current_time()
current_hour = current_time.hour
all_meals = session.menu.copy()
all_meals['Health'] = all_meals.apply(calculate_health_score, axis=1)
all_meals['Open'] = all_meals.apply(lambda meal: is_meal_open(meal.Start, meal.End, current_hour), axis=1)
filtered_meals = all_meals[(all_meals.Price <= max_budget) & all_meals.Diet.isin(selected_diets) & all_meals.Source.isin(selected_sources) & (all_meals.Prep <= max_prep_time)]
if show_open_only:
    filtered_meals = filtered_meals[filtered_meals.Open]
floating_food_icons = ''.join((f"<span class='float' style='left:{left_column}%;animation-delay:{column_d}s'>{e}</span>" for left_column, column_d, e in [(5, 0, '🥗'), (22, 2, '🍌'), (45, 1, '🥜'), (63, 3, '🍳'), (80, 0.5, '🥣'), (92, 2.5, '🍓')]))
st.markdown(f"<div class='hero'>{floating_food_icons}<h1>🌙 MidnightBites <small style='font-size:1rem'>· CHRIST University</small></h1><p>Healthy, affordable late-night meals for hostel & PG students, instead of repetitive mess food or ₹300+ delivery orders.</p></div>", unsafe_allow_html=True)

@st.fragment(run_every=1)
def show_live_clock():
    current_clock_time = get_current_time()
    column_a, column_b, column_c = st.columns([1.2, 3, 1])
    column_a.markdown(f"<span class='live'>🟢 LIVE {current_clock_time.strftime('%I:%M:%S %p')}</span>", unsafe_allow_html=True)
    column_b.info(get_time_based_tip(current_clock_time.hour))
    column_c.metric('Open now', int(all_meals.Open[all_meals.Source != 'Delivery App'].sum()))
show_live_clock()

def show_meal_card(meal, button_key):
    availability_badge = '🟢 Open' if meal.Open else '🔴 Closed'
    st.markdown(f"<div class='card_background'><div class='em'>{html.escape(str(meal.Emoji))}</div><h4>{html.escape(str(meal.Meal))}</h4><span class='pill_background'>{html.escape(str(meal.Source))}</span><span class='pill_background'>{meal.Diet}</span><span class='pill_background'>{availability_badge}</span><p>₹{meal.Price} · {meal.Kcal} kcal · {meal.Protein}g protein · ⏱ {meal.Prep} min</p><div class='bar'><div style='width:{meal.Health}%'></div></div><small class='muted_text_color'>Health score {meal.Health}/100 · saves ₹{delivery_price - meal.Price} vs delivery</small></div>", unsafe_allow_html=True)
    if st.button('➕ Add to plate', key=button_key, width='stretch'):
        session.plate.append(meal.to_dict())
        st.toast(f'{meal.Meal} added to your plate!', icon='🥗')
# -------------------- 6. DASHBOARD TABS --------------------
smart_pick_tab, menu_tab, savings_tab, plate_tab, add_meal_tab = st.tabs(['✨ Smart Pick', '📋 Menu Explorer', '📊 Savings Insights', '🍽️ My Plate', '➕ Add Meal'])
with smart_pick_tab:
    c1, c2 = st.columns(2)
    study_hours = c1.select_slider('Study hours left tonight', [1, 2, 3, 4, 5, 6], 3)
    meal_goal = c2.radio('What do you need?', ['Stay awake & focused', 'Light & sleepy-safe', 'Max filling'], horizontal=True)
    if filtered_meals.empty:
        st.warning("No meals match right now. Try a higher budget, turn off 'Only show what's open now', or use Simulate time.")
    else:
        goal_adjustment = {'Stay awake & focused': filtered_meals.Protein * 1.5, 'Light & sleepy-safe': -filtered_meals.Kcal / 10, 'Max filling': filtered_meals.Kcal / 10}[meal_goal]
        top_meals = filtered_meals.assign(Score=filtered_meals.Health * 0.4 + goal_adjustment + (max_budget - filtered_meals.Price) / max_budget * 20 - filtered_meals.Prep * 0.3).nlargest(3, 'Score')
        st.markdown(f'#### 🏆 Top picks for a {study_hours}-hour session')
        for display_column, (meal_index, meal) in zip(st.columns(len(top_meals)), top_meals.iterrows()):
            with display_column:
                show_meal_card(meal, f'pick{meal_index}')
        st.success(f'💧 Plan about {study_hours * 2} glasses of water over your session. Hydration helps focus more than extra caffeine.')
with menu_tab:
    search_text = st.text_input('🔎 Search meals', placeholder='e.g. egg, oats, wrap')
    matching_meals = filtered_meals[filtered_meals.Meal.str.contains(search_text, case=False, regex=False)] if search_text else filtered_meals
    if matching_meals.empty:
        st.info('No meals found. Try changing the filters.')
    else:
        display_table(matching_meals, ['Emoji', 'Meal', 'Source', 'Diet', 'Price', 'Kcal', 'Protein', 'Prep', 'Health', 'Open'])
    st.caption(f'Showing {len(matching_meals)} meals within your filters.')
with savings_tab:
    campus_meals = all_meals[all_meals.Source != 'Delivery App']
    average_price = float(filtered_meals.Price.mean()) if not filtered_meals.empty else float(campus_meals.Price.mean())
    column_a, column_b, column_c = st.columns(3)
    nights_per_week = column_a.slider('Late nights per week', 1, 7, 4)
    current_spending = column_b.number_input('Current spend per night (₹)', 50, 800, delivery_price, 10)
    monthly_savings = max(0, current_spending - average_price) * nights_per_week * 4
    column_c.metric('Estimated monthly savings', f'₹{monthly_savings:,.0f}', f'avg meal ₹{average_price:.0f}')
    if monthly_savings > 0 and st.button('🎉 Celebrate my savings'):
        st.balloons()
    source_names = ['Campus Canteen', 'Night Eatery', 'Hostel Room', 'Delivery App']
    price_health_chart = alt.Chart(all_meals[['Meal', 'Source', 'Price', 'Health', 'Kcal', 'Protein']]).mark_circle(size=230, opacity=0.9).encode(x=alt.X('Price:Q', title='Price (₹)'), y=alt.Y('Health:Q', title='Health score'), color=alt.Color('Source:N', scale=alt.Scale(domain=source_names, range=eval(theme_colors['chart_color_range']))), tooltip=['Meal', 'Source', 'Price', 'Health', 'Kcal', 'Protein']).properties(height=330, title='Price vs Health: top-left is the sweet spot').interactive()
    st.altair_chart(style_chart(price_health_chart), width='stretch', theme=None)
    source_averages = all_meals.groupby('Source', as_index=False).Price.mean()
    average_price_chart = alt.Chart(source_averages).mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8).encode(x=alt.X('Source:N', sort='-y', axis=alt.Axis(labelAngle=0)), y=alt.Y('Price:Q', title='Average price (₹)'), color=alt.Color('Source:N', legend=None, scale=alt.Scale(domain=source_names, range=eval(theme_colors['chart_color_range']))), tooltip=['Source', 'Price']).properties(height=260, title='Average meal price by source')
    st.altair_chart(style_chart(average_price_chart), width='stretch', theme=None)
with plate_tab:
    if not session.plate:
        st.info('Your plate is empty. Add meals from Smart Pick 🥗')
    else:
        plate_data = pd.DataFrame(session.plate)
        plate_cost = int(plate_data.Price.sum())
        money_saved = delivery_price * len(plate_data) - plate_cost
        column_a, column_b, column_c, column_d = st.columns(4)
        column_a.metric('Items', len(plate_data))
        column_b.metric('Total cost', f'₹{plate_cost}')
        column_c.metric('Protein', f'{int(plate_data.Protein.sum())} g')
        column_d.metric('Saved vs delivery', f'₹{money_saved}')
        st.progress(min(1.0, plate_cost / max_budget), text=f'₹{plate_cost} of ₹{max_budget} budget used')
        display_table(plate_data, ['Emoji', 'Meal', 'Source', 'Price', 'Kcal', 'Protein'])
        left_column, right_column = st.columns(2)
        remove_options = left_column.selectbox('Remove item', range(len(plate_data)), format_func=lambda meal_index: plate_data.Meal[meal_index])
        if left_column.button('🗑️ Remove'):
            session.plate.pop(remove_options)
            st.rerun()
        if right_column.button('✅ Eat & log this meal', width='stretch'):
            session.log.append({'Time': current_time.strftime('%d %b %I:%M %p'), 'Items': len(plate_data), 'Cost': plate_cost, 'Saved': money_saved})
            session.plate = []
            st.balloons()
            st.success(f'Logged! You saved ₹{money_saved} tonight 🎉')
    st.markdown('#### 💧 Hydration Tracker')
    st.markdown("<div class='gl'>" + ''.join((f"<span style='animation-delay:{meal_index * 0.15}s;opacity:{(1 if meal_index < session.water else 0.25)}'>💧</span>" for meal_index in range(8))) + '</div>', unsafe_allow_html=True)
    st.progress(min(1.0, session.water / 8), text=f'{session.water}/8 glasses')
    w1, w2 = st.columns(2)
    if w1.button('💧 +1 glass', width='stretch'):
        session.water += 1
        st.rerun()
    if w2.button('↺ Reset', width='stretch'):
        session.water = 0
        st.rerun()
    if session.water >= 8:
        st.success('Hydration goal reached! 🌊')
    if session.log:
        savings_log = pd.DataFrame(session.log)
        st.markdown('#### 📈 Savings History')
        st.metric('Total saved so far', f'₹{int(savings_log.Saved.sum())}')
        savings_chart = alt.Chart(savings_log).mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8, color=theme_colors['accent_color']).encode(x=alt.X('Time:N', sort=None, axis=alt.Axis(labelAngle=-30)), y=alt.Y('Saved:Q', title='Saved (₹)'), tooltip=['Time', 'Cost', 'Saved']).properties(height=240)
        st.altair_chart(style_chart(savings_chart), width='stretch', theme=None)
        st.download_button('⬇️ Download my log (CSV)', savings_log.to_csv(index=False), 'my_meal_log.csv', 'text/csv')
with add_meal_tab:
    st.markdown('#### Add a real meal or place you know')
    with st.form('add', clear_on_submit=True):
        column_a, column_b = st.columns(2)
        meal_name = column_a.text_input('Meal name')
        meal_source = column_b.text_input('Source (e.g. Night Eatery)', 'Night Eatery')
        column_c, column_d, e = st.columns(3)
        meal_diet = column_c.selectbox('Diet', ['Veg', 'Vegan', 'Egg', 'Non-veg'])
        meal_price = column_d.number_input('Price (₹)', 5, 500, 60)
        meal_calories = e.number_input('Calories', 50, 1500, 400)
        g1, g2, g3, g4 = st.columns(4)
        meal_protein = g1.number_input('Protein (g)', 0, 80, 10)
        meal_fibre = g2.number_input('Fibre (g)', 0, 30, 3)
        meal_prep_time = g3.number_input('Prep (min)', 0, 60, 10)
        is_fried = g4.selectbox('Fried?', [0, 1], format_func=lambda left_column: 'Yes' if left_column else 'No')
        opening_column, closing_column, emoji_column = st.columns(3)
        opening_hour = opening_column.number_input('Opens (hour 0-23)', 0, 23, 20)
        closing_hour = closing_column.number_input('Closes (hour 1-24)', 1, 24, 2)
        meal_emoji = emoji_column.text_input('Emoji', '🍽️')
        if st.form_submit_button('Add to menu') and meal_name:
            session.menu = pd.concat([session.menu, pd.DataFrame([[meal_name, meal_source, meal_diet, meal_price, meal_calories, meal_protein, meal_fibre, is_fried, meal_prep_time, opening_hour, closing_hour, meal_emoji]], columns=meal_columns)], ignore_index=True)
            st.success(f'{meal_name} added!')
            st.balloons()
    st.download_button('⬇️ Download full menu (CSV)', session.menu.to_csv(index=False), 'midnightbites_menu.csv', 'text/csv')
