import swisseph as swe
import streamlit as st
from skyfield.api import load
from datetime import datetime, timedelta, time
import pandas as pd
import streamlit.components.v1 as components
import math
import base64
import os
import json
import google.generativeai as genai

def get_image_base64(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except Exception:
        return "" 

# ============================================================
# ⛔ БЛОК 1: КОНФИГУРАЦИЯ И СТИЛИ (ОРИГИНАЛ)
# ============================================================
st.set_page_config(page_title="Julia Assistant", layout="wide")

def add_video_background(video_path="space_background.mp4"):
    try:
        with open(video_path, "rb") as f:
            video_bytes = f.read()
        b64_video = base64.b64encode(video_bytes).decode()
        
        video_html = f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;800&family=Montserrat:wght@300;400;600;700&family=Rajdhani:wght@600;700&family=Space+Grotesk:wght@600;700;800&family=Unbounded:wght@600;700;800&display=swap');

            .stApp {{
                background: transparent !important;
                color: #ffffff !important;
            }}
            .video-bg {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100vw;
                height: 100vh;
                object-fit: cover;
                z-index: -2;
                pointer-events: none;
            }}
            .video-overlay {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100vw;
                height: 100vh;
                background: rgba(0, 5, 15, 0.65);
                z-index: -1;
                pointer-events: none;
            }}
            
            /* CLEAN VIP MINIMAL HEADER */
            .header-box {{
                background: transparent !important;
                border: none !important;
                box-shadow: none !important;
                padding: 10px 0 0 0 !important;
                margin-bottom: 30px !important;
                text-align: left !important;
            }}
            .main-title {{
                font-family: 'Space Grotesk', sans-serif !important;
                font-size: 3.2rem !important;
                font-weight: 800 !important;
                letter-spacing: 4px !important;
                color: #ffffff !important;
                margin: 0 !important;
                padding: 0 !important;
                text-transform: uppercase !important;
                line-height: 1.1 !important;
                -webkit-text-fill-color: #ffffff !important;
            }}
            .sub-title {{
                font-family: 'Montserrat', sans-serif !important;
                font-size: 0.85rem !important;
                font-weight: 600 !important;
                letter-spacing: 6px !important;
                color: #94a3b8 !important;
                margin-top: 10px !important;
                opacity: 0.9;
                text-transform: uppercase !important;
            }}
            
            /* HIDE ANCHOR LINKS */
            .stMarkdown a.header-anchor, a.anchor-link {{
                display: none !important;
            }}

            /* Заголовки блоков */
            .stMarkdown h3, .stMarkdown h2, h2, h3 {{
                font-family: 'Unbounded', sans-serif !important;
                font-size: 1.1rem !important;
                font-weight: 700 !important;
                letter-spacing: 1.5px !important;
                text-transform: uppercase !important;
                color: #f8fafc !important;
            }}

            /* Основной текст */
            div, p, span, small {{
                font-family: 'Montserrat', sans-serif !important;
            }}

            /* СБРОС СТАНДАРТНЫХ НЕПРОЗРАЧНЫХ ОБЕРТОК STREAMLIT */
            [data-testid="stVerticalBlock"] > div:has(div.custom-metric-box),
            [data-testid="stHorizontalBlock"] > div,
            .element-container {{
                background: transparent !important;
            }}

            /* ПОЛУПРОЗРАЧНЫЕ СТЕКЛЯННЫЕ ПАНЕЛИ МЕТРИК */
            .custom-metric-box {{
                background: rgba(15, 23, 42, 0.25) !important;
                border: 1px solid rgba(255, 255, 255, 0.15) !important;
                border-radius: 16px !important;
                padding: 20px !important;
                color: #ffffff !important;
                backdrop-filter: blur(12px) !important;
                -webkit-backdrop-filter: blur(12px) !important;
                box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3) !important;
            }}
            .custom-metric-box:hover {{
                border-color: rgba(56, 189, 248, 0.4) !important;
                background: rgba(15, 23, 42, 0.35) !important;
            }}

            .widget-title {{
                font-family: 'Unbounded', sans-serif !important;
                color: #38bdf8 !important;
                font-size: 1.15em !important;
                font-weight: 700 !important;
                margin-bottom: 12px !important;
            }}
            p, span, label, div {{
                color: #f1f5f9;
            }}
            span[style*="color:#00d4ff"] {{
                color: #38bdf8 !important;
                text-shadow: 0 0 10px rgba(56, 189, 248, 0.5);
            }}
            
            div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {{
                background-color: #1e293b !important;
                border-color: #334155 !important;
                color: #f1f5f9 !important;
            }}
            div[data-baseweb="input"] input {{
                color: #f1f5f9 !important;
                -webkit-text-fill-color: #f1f5f9 !important;
            }}
            div[data-baseweb="popover"], div[data-baseweb="menu"], div[data-baseweb="calendar"], ul[role="listbox"] {{
                background-color: #1e293b !important;
                border: 1px solid #334155 !important;
            }}
            
            .stButton > button {{
                width: 100% !important;
                background: linear-gradient(135deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9)) !important;
                color: #38bdf8 !important;
                border: 1px solid rgba(56, 189, 248, 0.4) !important;
                border-radius: 10px !important;
                padding: 12px 20px !important;
                font-weight: 600 !important;
                backdrop-filter: blur(8px) !important;
                transition: all 0.3s ease-in-out !important;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3) !important;
            }}
            .stButton > button:hover {{
                background: linear-gradient(135deg, rgba(56, 189, 248, 0.25), rgba(30, 41, 59, 0.9)) !important;
                color: #ffffff !important;
                border-color: #38bdf8 !important;
                box-shadow: 0 0 20px rgba(56, 189, 248, 0.6) !important;
                transform: translateY(-2px);
            }}
        </style>
        <video autoplay loop muted playsinline class="video-bg">
            <source src="data:video/mp4;base64,{b64_video}" type="video/mp4">
        </video>
        <div class="video-overlay"></div>
        """
        st.markdown(video_html, unsafe_allow_html=True)
    except Exception as e:
        st.warning(f"Ошибка видео-фона: {e}")

add_video_background()

@st.cache_resource
def init_engine():
    ts = load.timescale()
    eph = load('de421.bsp')
    return ts, eph

ts, eph = init_engine()

# ============================================================
# 📚 БЛОК СПРАВОЧНИКОВ: НАКШАТРЫ, САМБАНДХА И ЗОЛОТО
# ============================================================
ZODIAC_SIGNS = ["Овен", "Телец", "Близнецы", "Рак", "Лев", "Дева", "Весы", "Скорпион", "Стрелец", "Козерог", "Водолей", "Рыбы"]

NAKSHATRAS = [
    "Ашвини", "Бхарани", "Криттика", "Рохини", "Мригашира", "Ардра", 
    "Пунарвасу", "Пушья", "Ашлеша", "Магха", "Пурва-Пхалгуни", "Уттара-Пхалгуни", 
    "Хаста", "Читра", "Свати", "Вишакха", "Анурадха", "Джьешта", 
    "Мула", "Пурва-Ашадха", "Уттара-Ашадха", "Шравана", "Дханишта", 
    "Шатабхиша", "Пурва-Бхадрапада", "Уттара-Бхадрапада", "Ревати"
]

NAK_LORDS = ["Кету", "Венера", "Солнце", "Луна", "Марс", "Раху", "Юпитер", "Сатурн", "Меркурий"] * 3

NAK_TEXT_SYMBOLS = [
    "Голова лошади / Скорость / Целительство", "Йони / Очищение / Удача через кризис", 
    "Лезвие / Острие бритвы / Очищающее пламя", "Повозка / Росток / Питание / Рост", 
    "Голова оленя / Поиск / Исследование", "Слеза / Буря / Хаос / Трансформация", 
    "Лук и стрелы / Возврат / Обновление", "Вымя коровы / Цветок / Питание / Защита", 
    "Змея / Интуиция / Ловушки / Скрытое", "Трон / Власть / Предки / Престиж", 
    "Ножки кровати / Слияние / Отдых / Роскошь", "Задние ножки / Солнце / Успех", 
    "Ладонь / Кулак / Мастерство / Ловкость", "Жемчужина / Сияющий камень / Красота", 
    "Побег растения / Меч / Баланс / Ветер", "Триумфальные ворота / Целеустремленность", 
    "Посох / Лотос / Круг / Дружба / Защита", "Амулет / Зонтик / Серьга / Власть", 
    "Связка корней / Лев / Дно / Глубинная истина", "Веер / Сито / Очищение / Выбор", 
    "Бивень слона / Победа / Высшая цель", "Ухо / Три следа / Обучение / Слух", 
    "Барабан / Музыка / Слава / Ритм", "Пустой круг / 100 лекарей / Магия / Скрытое", 
    "Двуликий человек / Меч / Смерть / Переход", "Близнецы / Змея / Поток / Глубина", 
    "Рыба / Море / Завершение / Питание"
]

# СПРАВОЧНИК ДЛЯ XAUUSD ПО 27 НАКШАТРАМ
NAK_XAU_PROFILE = {
    "Ашвини": {"type": "⚡ Быстрый импульс", "behavior": "Внезапные агрессивные старты, резкое открытие позиций, пробой первых уровней."},
    "Бхарани": {"type": "⚠️ Снятие стопов / Давление", "behavior": "Борьба за экстремумы, тяжелые откаты, чистка ликвидности перед направленным ходом."},
    "Криттика": {"type": "🔥 Очищающий импульс (Солнце)", "behavior": "Сильный тренд на золоте. Пробой ключевых уровней сопротивления/поддержки."},
    "Рохини": {"type": "📈 Устойчивый бычий набор", "behavior": "Плавный рост, стабильный набор позиций крупными игроками, отсутствие сильной пилы."},
    "Мригашира": {"type": "↔️ Поисковый боковик", "behavior": "Тестирование границ диапазона, поиск ликвидности, ложные выходы из консолидации."},
    "Ардра": {"type": "🌪️ Шторм и волатильность (Раху)", "behavior": "Максимальный риск резких сквизов, новостные выбросы, выбивание стоп-ордеров с обеих сторон."},
    "Пунарвасу": {"type": "🔄 Возврат к балансу", "behavior": "Возврат цены к VWAP / средним значениям, отскок от глубоких уровней поддержки."},
    "Пушья": {"type": "🛡️ Надежный институциональный тренд", "behavior": "Один из лучших периодов: устойчивое движение, идеальное удержание трендовых линий."},
    "Ашлеша": {"type": "🐍 Ловушки и манипуляции", "behavior": "Коварные ложные пробои, заманивание толпы в лонги/шорты на хаях и резкий разворот."},
    "Магха": {"type": "👑 Доминирование крупных объемов", "behavior": "Масштабные импульсы, влияние институционального капитала, удержание позиций."},
    "Пурва-Пхалгуни": {"type": "🍹 Фиксация прибыли / Откат", "behavior": "Затухание утренней волатильности, фиксация прибыли, коррекционные волны."},
    "Уттара-Пхалгуни": {"type": "🎯 Структурный тренд (Солнце)", "behavior": "Истинный трендовый день для XAUUSD, работа по правилам технического анализа."},
    "Хаста": {"type": "🖐️ Внутридневной скальпинг", "behavior": "Высокая скорость реакции рынка, множество локальных движений, отличная реакция на уровни."},
    "Читра": {"type": "💎 Тест ювелирных уровней", "behavior": "Прецизионная отработка уровней Фибоначчи и ордерблоков, резкие реакции на касание."},
    "Свати": {"type": "💨 Расширение диапазона", "behavior": "Ветреное, непредсказуемое движение, расширяющийся клин, резкие смены локального направления."},
    "Вишакха": {"type": "🏹 Целевой пробой", "behavior": "Целенаправленное движение цены к сильному магниту ликвидности до полного исполнения цели."},
    "Анурадха": {"type": "🤝 Спокойный тренд по тренду", "behavior": "Управляемый рынок, плавный трендовый канал без сюрпризов и панических свечей."},
    "Джьешта": {"type": "⚠️ Кульминация и манипуляция", "behavior": "Ложный вынос перед крупным разворотом. Опасность входа в продолжение движения."},
    "Мула": {"type": "⚡ Слоб структуры / Глубинный слив", "behavior": "Агрессивные разворотные импульсы, слом многодневных трендов, панические движения."},
    "Пурва-Ашадха": {"type": "🌊 Волна ликвидности", "behavior": "Нарастание торговых объемов, сильное направленное волновое движение."},
    "Уттара-Ашадха": {"type": "🏆 Фиксация победы тренда", "behavior": "Окончательное закрепление выше/ниже ключевого психологического круглого уровня."},
    "Шравана": {"type": "👂 Реакция на макроданные", "behavior": "Рынок слушает новости (ФРС, инфляция, ставки), отработка заявлений спикеров."},
    "Дханишта": {"type": "🥁 Ритмичный импульс", "behavior": "Серия уверенных однонаправленных свечей, идеальная работа импульсных стратегий."},
    "Шатабхиша": {"type": "🌀 Скрытые ордера / Аномалии", "behavior": "Работа айсберг-заявок, неожиданные остановки цены в воздухе, сложный для чтения флэт."},
    "Пурва-Бхадрапада": {"type": "⚡ Экстремальный взрыв волатильности", "behavior": "Очень резкие, драматические свечи на XAUUSD, сильные двухсторонние выносы."},
    "Уттара-Бхадрапада": {"type": "🌊 Глубокая ликвидность", "behavior": "Спокойное, мощное глубинное удержание позиций фондами, защита ключевых минимумов."},
    "Ревати": {"type": "🏁 Экспирация / Завершение цикла", "behavior": "Закрытие позиций перед выходными/новым циклом, медленное затухание в рендж."}
}

# СПРАВОЧНИК ВЗАИМНЫХ ПОЛОЖЕНИЙ (САМБАНДХА) И ИХ ВЛИЯНИЯ НА РЫНОК
MUTUAL_RELATIONS_GUIDE = {
    "1/1": {
        "title": "Соединение (1/1)",
        "badge": "⚡ Юддха / Концентрация",
        "market": "Колоссальная концентрация капитала. Либо резкое сжатие пружины (флэт перед взрывом), либо мощнейший импульсный прорыв дня."
    },
    "1/7": {
        "title": "Оппозиция (1/7)",
        "badge": "⚔️ Оппозиция / Кульминация",
        "market": "Максимальное напряжение между покупателями и продавцами. Кульминация тренда, фиксация прибыли на экстремумах, высокий риск V-образного разворота."
    },
    "4/10": {
        "title": "Кендра (4/10)",
        "badge": "🚀 Кендра (Действие)",
        "market": "Агрессивная реализация рыночной воли. 10-й дом дает максимальную силу воплощения идей. Пробои уровней истинные, импульсы подтверждаются объемом."
    },
    "5/9": {
        "title": "Трикона (5/9)",
        "badge": "✨ Трикона (Гармония)",
        "market": "Органичный институциональный тренд. Рынок движется легко, без надрыва и паники, по тренду. Отличный контекст для удержания позиций."
    },
    "3/11": {
        "title": "Упачая (3/11)",
        "badge": "📈 Упачая (Рост волатильности)",
        "market": "Нарастание спекулятивного азарта, рост открытого интереса. Бычий сентимент, ускорение движения цены к локальным целям."
    },
    "6/8": {
        "title": "Шадаштака (6/8)",
        "badge": "☠️ Шадаштака (Ловушка)",
        "market": "Критическая конфигурация скрытого конфликта. Внезапные проливы, ложные пробои, срабатывание скрытых стоп-ордеров, слом ожиданий толпы."
    },
    "2/12": {
        "title": "Двирдаша (2/12)",
        "badge": "🥀 Двирдаша (Истощение)",
        "market": "Потеря импульса и ликвидности. Тренды затухают в вялый боковик, дивергенции на индикаторах, выход участников в кэш."
    }
}

PADA_LORDS_MAP = ["Марс", "Венера", "Меркурий", "Луна", "Солнце", "Меркурий", "Венера", "Марс", "Юпитер", "Сатурн", "Сатурн", "Юпитер"]
P_ICONS = {'Sun': '☀️ Sun', 'Moon': '🌙 Moon', 'Mars': '🔴 Mars', 'Mercury': '☿️ Merc', 'Jupiter': '🔵 Jup', 'Venus': '♀️ Venus', 'Saturn': '🪐 Sat', 'Rahu': '🐉 Rahu'}
Z_ICONS = {"Овен": "♈ Овен", "Телец": "♉ Телец", "Близнецы": "♊ Близн", "Рак": "♋ Рак", "Лев": "♌ Лев", "Дева": "♍ Дева", "Весы": "♎ Весы", "Скорпион": "♏ Скорп", "Стрелец": "♐ Стрел", "Козерог": "♑ Козер", "Водолей": "♒ Водол", "Рыбы": "♓ Рыбы"}

# ============================================================
# ⛔ БЛОК 2: ЯДРО РАСЧЕТОВ
# ============================================================
def get_dynamic_ayanamsa(t):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    return swe.get_ayanamsa(t.tt)

def deg_to_dms(decimal_deg):
    d = int(decimal_deg)
    m = int(round((decimal_deg - d) * 60))
    if m == 60: d += 1; m = 0
    return f"{d}° {m:02d}'"

def deg_to_dms_full(decimal_deg):
    d = int(decimal_deg)
    rem = (decimal_deg - d) * 60
    m = int(rem)
    s = int(round((rem - m) * 60))
    if s == 60: m += 1; s = 0
    if m == 60: d += 1; m = 0
    return f"{d}° {m:02d}' {s:02d}\""

def check_gandanta(lon):
    deg_in_sign = lon % 30
    sign_idx = int(lon / 30)
    if sign_idx in [3, 7, 11] and deg_in_sign >= (26 + 40/60.0):
        return True
    return False

def get_planet_speed_data(t_ut, obj_id, flags):
    # Гарантируем наличие флага скорости
    flags_with_speed = flags | swe.FLG_SPEED
    pos, _ = swe.calc_ut(t_ut, obj_id, flags_with_speed)
    lon = pos[0]
    speed = pos[3]  # реальная скорость в градусах/сутки
    
    # Солнце и Луна никогда не бывают ретроградными или стационарными
    if obj_id in [swe.SUN, swe.MOON]:
        st_code = "D"
        st_label = "Директ"
        st_badge = "<span style='background:#10b981; color:white; padding:1px 6px; border-radius:3px; font-size:0.75em; font-weight:bold;'>▶️ ДИРЕКТ</span>"
        return lon, speed, st_code, st_label, st_badge

    # Пороги истинного стационара (остановка в пределах менее 1 суток до разворота)
    thresholds = {
        swe.MERCURY: 0.015,
        swe.VENUS: 0.010,
        swe.MARS: 0.008,
        swe.JUPITER: 0.004,
        swe.SATURN: 0.003
    }
    th = thresholds.get(obj_id, 0.004)
    is_stationary = abs(speed) <= th
    
    if speed < 0:
        if is_stationary:
            st_code = "SR"
            st_label = "Стационар (Ретро)"
            st_badge = "<span style='background:#f59e0b; color:black; padding:1px 6px; border-radius:3px; font-size:0.75em; font-weight:bold;'>⏸️ СТАЦИОНАР (R)</span>"
        else:
            st_code = "R"
            st_label = "Ретро"
            st_badge = "<span style='background:#ef4444; color:white; padding:1px 6px; border-radius:3px; font-size:0.75em; font-weight:bold;'>🔄 RETRO</span>"
    else:
        if is_stationary:
            st_code = "SD"
            st_label = "Стационар (Директ)"
            st_badge = "<span style='background:#f59e0b; color:black; padding:1px 6px; border-radius:3px; font-size:0.75em; font-weight:bold;'>⏸️ СТАЦИОНАР (D)</span>"
        else:
            st_code = "D"
            st_label = "Директ"
            st_badge = "<span style='background:#10b981; color:white; padding:1px 6px; border-radius:3px; font-size:0.75em; font-weight:bold;'>▶️ ДИРЕКТ</span>"
        
    return lon, speed, st_code, st_label, st_badge

def get_mutual_relation(lon_a, lon_b):
    sign_a = int(lon_a / 30)
    sign_b = int(lon_b / 30)
    
    diff_forward = (sign_b - sign_a) % 12 + 1
    diff_backward = (sign_a - sign_b) % 12 + 1
    
    pair = tuple(sorted([diff_forward, diff_backward]))
    
    if pair == (1, 1):
        key = "1/1"
    elif pair == (7, 7):
        key = "1/7"
    elif pair in [(4, 10)]:
        key = "4/10"
    elif pair in [(5, 9)]:
        key = "5/9"
    elif pair in [(3, 11)]:
        key = "3/11"
    elif pair in [(6, 8)]:
        key = "6/8"
    elif pair in [(2, 12)]:
        key = "2/12"
    else:
        key = "4/10"
        
    data = MUTUAL_RELATIONS_GUIDE.get(key, {
        "title": f"{diff_forward}/{diff_backward}",
        "badge": f"Взаимный дом {diff_forward}/{diff_backward}",
        "market": "Нейтральный силовой баланс между караками."
    })
    return {
        "key": key,
        "forward": diff_forward,
        "backward": diff_backward,
        "title": data["title"],
        "badge": data["badge"],
        "market": data["market"]
    }

def get_next_nakshatra_transition(start_dt, max_hours=36):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SIDEREAL | swe.FLG_SWIEPH
    
    t0 = ts.utc(start_dt.year, start_dt.month, start_dt.day, start_dt.hour, start_dt.minute)
    pos0, _ = swe.calc_ut(t0.ut1, swe.MOON, flags)
    curr_idx = int(pos0[0] / (360 / 27)) % 27
    
    for step in range(1, max_hours * 6):
        t_check = start_dt + timedelta(minutes=step * 10)
        t_obj = ts.utc(t_check.year, t_check.month, t_check.day, t_check.hour, t_check.minute)
        pos, _ = swe.calc_ut(t_obj.ut1, swe.MOON, flags)
        idx = int(pos[0] / (360 / 27)) % 27
        if idx != curr_idx:
            # Детализация с точностью до 1 минуты
            t_base = t_check - timedelta(minutes=10)
            for m in range(11):
                t_exact = t_base + timedelta(minutes=m)
                t_obj_e = ts.utc(t_exact.year, t_exact.month, t_exact.day, t_exact.hour, t_exact.minute)
                pos_e, _ = swe.calc_ut(t_obj_e.ut1, swe.MOON, flags)
                if int(pos_e[0] / (360 / 27)) % 27 == idx:
                    return {
                        "dt_utc": t_exact,
                        "dt_local": t_exact + timedelta(hours=3),
                        "curr_nak": NAKSHATRAS[curr_idx],
                        "next_nak": NAKSHATRAS[idx],
                        "next_lord": NAK_LORDS[idx],
                        "profile": NAK_XAU_PROFILE.get(NAKSHATRAS[idx], {"type": "Смена импульса", "behavior": "Адаптация к новому ритму."})
                    }
    return None

def get_planet_data(t):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SIDEREAL | swe.FLG_SWIEPH | swe.FLG_SPEED
    
    p_map = {
        'Sun': swe.SUN, 
        'Moon': swe.MOON, 
        'Mars': swe.MARS, 
        'Mercury': swe.MERCURY, 
        'Jupiter': swe.JUPITER, 
        'Venus': swe.VENUS, 
        'Saturn': swe.SATURN
    }
    
    res = []
    for name, obj_id in p_map.items():
        lon, spd, st_c, st_lbl, st_badge = get_planet_speed_data(t.ut1, obj_id, flags)
        res.append({
            'Planet': name, 
            'Lon': lon, 
            'Deg': lon % 30,
            'Speed': spd,
            'SpeedCode': st_c,
            'SpeedLabel': st_lbl,
            'SpeedBadge': st_badge
        })
        
    df = pd.DataFrame(res).sort_values(by='Deg', ascending=False).reset_index(drop=True)
    roles = ['AK', 'AmK', 'BK', 'MK', 'PiK', 'GK', 'DK']
    df['Role'] = (roles + ['-']*5)[:len(df)]
    df['RahuAbove'] = False
    
    pos_rahu, _ = swe.calc_ut(t.ut1, swe.TRUE_NODE, flags)
    ra_lon = pos_rahu[0]
    ra_speed = pos_rahu[3]
    ra_deg_inv = 30.0 - (ra_lon % 30)
    
    ak_deg = df.iloc[0]['Deg']
    amk_deg = df.iloc[1]['Deg']
    rahu_note = "-"
    
    if ra_deg_inv > ak_deg:
        rahu_note = "⭐ Сверх-АК (Раху выше)"
        df.at[0, 'RahuAbove'] = True
        df.at[1, 'RahuAbove'] = True
    elif ra_deg_inv > amk_deg:
        rahu_note = "⭐ Сверх-AmK (Раху выше)"
        df.at[1, 'RahuAbove'] = True

    ra_badge = "<span style='background:#ef4444; color:white; padding:1px 5px; border-radius:3px; font-size:0.75em; font-weight:bold;'>🔄 RETRO (Узел)</span>"
    ra_row = pd.DataFrame([{
        'Planet': 'Rahu', 
        'Lon': ra_lon, 
        'Deg': ra_lon % 30, 
        'Speed': ra_speed,
        'SpeedCode': 'R',
        'SpeedLabel': 'Ретро (True Node)',
        'SpeedBadge': ra_badge,
        'Role': rahu_note, 
        'RahuAbove': False
    }])
    
    return pd.concat([df, ra_row], ignore_index=True)

def format_cell(row):
    lon = row.get('Lon', 0)
    s_idx = int(lon/30); n_deg = 360/27; n_idx = int(lon / n_deg) % 27
    p_deg = n_deg / 4; pada = int((lon % n_deg) / p_deg) + 1; nav_idx = int((lon * 9) / 30) % 12
    
    deg_in_sign = row['Deg']
    gandanta_mark = ""
    bg_style = ""
    
    if check_gandanta(lon):
        gandanta_mark = " <span style='background:#b91c1c; color:white; padding:2px 6px; border-radius:4px; font-size:0.75em; font-weight:bold;'>🔥 ГАНДАНТА</span>"
        bg_style = "background: repeating-linear-gradient(45deg, rgba(185, 28, 28, 0.1), rgba(185, 28, 28, 0.1) 10px, transparent 10px, transparent 20px); border-radius: 8px; padding: 4px;"
    
    role_mark = ""
    role_val = str(row.get('Role', '-'))
    if role_val and role_val != '-':
        role_mark = f" <span style='background:#7c3aed; color:white; padding:2px 6px; border-radius:4px; font-size:0.75em; font-weight:bold; white-space:nowrap;'>{role_val}</span>"

    if row.get('RahuAbove', False):
        role_mark += " <span style='background:#dc2626; color:white; padding:2px 6px; border-radius:4px; font-size:0.75em; font-weight:bold; white-space:nowrap;'>⚠️ Раху выше</span>"

    speed_badge = row.get('SpeedBadge', '')

    extra_str = ""
    if row.get('Planet') == 'Rahu':
        inv_deg = 30.0 - deg_in_sign
        inv_d = int(inv_deg)
        inv_m = int(round((inv_deg - inv_d) * 60))
        if inv_m == 60: inv_d += 1; inv_m = 0
        deg_str = f"{inv_d}° {inv_m:02d}'"
        
        norm_d = int(deg_in_sign)
        norm_m = int(round((deg_in_sign - norm_d) * 60))
        if norm_m == 60: norm_d += 1; norm_m = 0
        extra_str = f" <br><span style='color:#fca5a5; font-size:0.85em;'>(Прямые: {norm_d}°{norm_m:02d}')</span>"
    else:
        deg_str = deg_to_dms(deg_in_sign)

    return f"""<div style='font-size:1.15em; line-height:1.35; {bg_style}'><b>{P_ICONS.get(row['Planet'], row['Planet'])}</b> {speed_badge} | {Z_ICONS[ZODIAC_SIGNS[s_idx]]} {deg_str}{role_mark}{gandanta_mark}{extra_str}<br><span style='color:#38bdf8; font-weight:700; font-size:1.02em;'>{NAKSHATRAS[n_idx]}</span> ({NAK_LORDS[n_idx]})<br><span style='font-size:0.82em; color:#94a3b8;'>{NAK_TEXT_SYMBOLS[n_idx]}</span><br><span style='color:#64748b; font-size:0.82em; font-weight:600;'>Пада {pada} | Упр: {PADA_LORDS_MAP[nav_idx]}</span></div>"""

def get_lunar_full_data(t_now):
    earth = eph['earth']
    def get_diff(t_v):
        s = earth.at(t_v).observe(eph['sun']).ecliptic_latlon()[1].degrees
        m = earth.at(t_v).observe(eph['moon']).ecliptic_latlon()[1].degrees
        return (m - s) % 360
    def find_nearest(target):
        curr = t_now.utc_datetime()
        for d in range(32):
            check_t = ts.utc(curr + timedelta(days=d))
            diff = (get_diff(check_t) - target + 180) % 360 - 180
            if abs(diff) < 15:
                sub_curr = check_t.utc_datetime() - timedelta(days=1)
                for m in range(2880):
                    precise_t = ts.utc(sub_curr + timedelta(minutes=m))
                    if abs((get_diff(precise_t) - target + 180) % 360 - 180) < 0.1: return precise_t.utc_datetime()
        return curr
    f_dt = find_nearest(180); n_dt = find_nearest(0); now_diff = get_diff(t_now); ayan = get_dynamic_ayanamsa(t_now)
    m_lon = (earth.at(t_now).observe(eph['moon']).ecliptic_latlon()[1].degrees - ayan) % 360
    nak_name = NAKSHATRAS[int(m_lon/(360/27))%27]
    return {
        "tithi": math.ceil(now_diff / 12) or 1, 
        "phase_icon": ["🌑","🌒","🌓","🌔","🌕","🌖","🌗","🌘"][int(((now_diff + 22.5) % 360) / 45)], 
        "illum": (1 - math.cos(math.radians(now_diff))) / 2 * 100, 
        "sign": ZODIAC_SIGNS[int(m_lon/30)], 
        "nak": nak_name,
        "nak_profile": NAK_XAU_PROFILE.get(nak_name, {"type": "Сбалансированное движение", "behavior": "Работа по тренду."}),
        "full_dt": f_dt + timedelta(hours=3), 
        "new_dt": n_dt + timedelta(hours=3)
    }

def find_rotations(start_dt):
    events = []
    t_start = ts.utc(start_dt.year, start_dt.month, start_dt.day, start_dt.hour, start_dt.minute)
    df_now = get_planet_data(t_start); current_pair = f"{df_now.iloc[0]['Planet']}-{df_now.iloc[1]['Planet']}"
    
    for i in range(1, 20160, 3):
        t_check_dt = start_dt - timedelta(minutes=i)
        df_p = get_planet_data(ts.utc(t_check_dt.year, t_check_dt.month, t_check_dt.day, t_check_dt.hour, t_check_dt.minute))
        if f"{df_p.iloc[0]['Planet']}-{df_p.iloc[1]['Planet']}" != current_pair:
            events.append({"type": "Прошлая", "dt": t_check_dt + timedelta(hours=3), "ak": df_p.iloc[0], "amk": df_p.iloc[1]}); break
            
    for i in range(1, 20160, 3):
        t_check_dt = start_dt + timedelta(minutes=i)
        df_f = get_planet_data(ts.utc(t_check_dt.year, t_check_dt.month, t_check_dt.day, t_check_dt.hour, t_check_dt.minute))
        if f"{df_f.iloc[0]['Planet']}-{df_f.iloc[1]['Planet']}" != current_pair:
            events.append({"type": "Следующая", "dt": t_check_dt + timedelta(hours=3), "ak": df_f.iloc[0], "amk": df_f.iloc[1]}); break
            
    return events

def scan_nakshatras_in_range(start_utc, end_utc):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SIDEREAL | swe.FLG_SWIEPH
    
    timeline = []
    curr = start_utc
    t0 = ts.utc(curr.year, curr.month, curr.day, curr.hour, curr.minute)
    pos0, _ = swe.calc_ut(t0.ut1, swe.MOON, flags)
    last_idx = int(pos0[0] / (360 / 27)) % 27
    
    timeline.append({
        "dt": curr + timedelta(hours=3),
        "nakshatra": NAKSHATRAS[last_idx],
        "lord": NAK_LORDS[last_idx],
        "profile": NAK_XAU_PROFILE.get(NAKSHATRAS[last_idx], {"type": "-", "behavior": "-"})
    })
    
    step_min = 15
    while curr < end_utc:
        curr += timedelta(minutes=step_min)
        t_c = ts.utc(curr.year, curr.month, curr.day, curr.hour, curr.minute)
        pos, _ = swe.calc_ut(t_c.ut1, swe.MOON, flags)
        idx = int(pos[0] / (360 / 27)) % 27
        if idx != last_idx:
            # Уточнение момента ингрессии
            t_back = curr - timedelta(minutes=step_min)
            for m in range(step_min + 1):
                t_exact = t_back + timedelta(minutes=m)
                t_fine = ts.utc(t_exact.year, t_exact.month, t_exact.day, t_exact.hour, t_exact.minute)
                pos_f, _ = swe.calc_ut(t_fine.ut1, swe.MOON, flags)
                if int(pos_f[0] / (360 / 27)) % 27 == idx:
                    timeline.append({
                        "dt": t_exact + timedelta(hours=3),
                        "nakshatra": NAKSHATRAS[idx],
                        "lord": NAK_LORDS[idx],
                        "profile": NAK_XAU_PROFILE.get(NAKSHATRAS[idx], {"type": "-", "behavior": "-"})
                    })
                    break
            last_idx = idx
    return timeline

def scan_gandanta_range(start_dt, end_dt, step_hours=1):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    hourly_records = []
    curr = start_dt
    
    while curr <= end_dt:
        t_ev = ts.utc(curr.year, curr.month, curr.day, curr.hour, curr.minute)
        df_planets = get_planet_data(t_ev)
        
        for idx, row in df_planets.iterrows():
            lon = row['Lon']
            if check_gandanta(lon):
                p_name = row['Planet']
                role = row['Role'] if p_name != 'Rahu' else 'Рычаг спекуляций'
                s_idx = int(lon / 30)
                n_deg = 360 / 27
                n_idx = int(lon / n_deg) % 27
                pada = int((lon % n_deg) / (n_deg / 4)) + 1
                
                hourly_records.append({
                    "dt": curr + timedelta(hours=3),
                    "planet": p_name,
                    "role": role,
                    "deg_exact": lon % 30,
                    "sign": ZODIAC_SIGNS[s_idx],
                    "nakshatra": NAKSHATRAS[n_idx],
                    "pada": pada
                })
        curr += timedelta(hours=step_hours)
        
    if not hourly_records:
        return []

    grouped_events = []
    hourly_records.sort(key=lambda x: (x['planet'], x['dt']))
    current_interval = None
    
    for rec in hourly_records:
        if current_interval is None:
            current_interval = {
                "planet": rec['planet'],
                "role": rec['role'],
                "sign": rec['sign'],
                "nakshatra": rec['nakshatra'],
                "pada": rec['pada'],
                "start_dt": rec['dt'],
                "end_dt": rec['dt'],
                "start_deg": rec['deg_exact'],
                "end_deg": rec['deg_exact']
            }
        else:
            if rec['planet'] == current_interval['planet'] and (rec['dt'] - current_interval['end_dt']) <= timedelta(hours=step_hours + 0.5):
                current_interval['end_dt'] = rec['dt']
                current_interval['end_deg'] = rec['deg_exact']
            else:
                grouped_events.append(current_interval)
                current_interval = {
                    "planet": rec['planet'],
                    "role": rec['role'],
                    "sign": rec['sign'],
                    "nakshatra": rec['nakshatra'],
                    "pada": rec['pada'],
                    "start_dt": rec['dt'],
                    "end_dt": rec['dt'],
                    "start_deg": rec['deg_exact'],
                    "end_deg": rec['deg_exact']
                }
    if current_interval:
        grouped_events.append(current_interval)
        
    grouped_events.sort(key=lambda x: x['start_dt'])
    return grouped_events

# ============================================================
# ⛔ БЛОК 3: ИНТЕРФЕЙС И ВСПЛЫВАЮЩИЕ ОТЧЕТЫ
# ============================================================
st.markdown("""
<div class="header-box">
    <div class="main-title">JULIA ASSISTANT</div>
    <div class="sub-title">ASTRO COORDINATION CENTER</div>
</div>
""", unsafe_allow_html=True)

t1, t2, t3 = st.tabs(["📊 ПРЯМОЙ ЭФИР (XAUUSD)", "📅 ПЛАНИРОВЩИК И СИНТЕЗ", "⚡ ГАНДАНТЫ"])

with t1:
    now_u = datetime.utcnow(); t_n = ts.utc(now_u.year, now_u.month, now_u.day, now_u.hour, now_u.minute)
    df_n = get_planet_data(t_n); l = get_lunar_full_data(t_n)
    next_nak = get_next_nakshatra_transition(now_u)
    
    st.subheader("🌙 Лунный Алтарь (Золотой сентимент)")
    
    # Расчет обратного отсчета до смены накшатры
    nak_change_str = "Расчет ингрессии..."
    if next_nak:
        rem_min = int((next_nak['dt_local'] - (now_u + timedelta(hours=3))).total_seconds() / 60)
        hours_rem = rem_min // 60
        mins_rem = rem_min % 60
        nak_change_str = f"<b>{next_nak['dt_local'].strftime('%d.%m %H:%M')} МСК</b> (через {hours_rem} ч {mins_rem} мин) ➔ <b style='color:#38bdf8;'>{next_nak['next_nak']}</b> (Упр: {next_nak['next_lord']})"

    altar_html = f"""<div class="custom-metric-box" style="margin-bottom:20px;">
<div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
<div>
<div style="font-size: 3.8em; line-height:1;">{l['phase_icon']}</div>
<div style="font-size: 2em; font-weight: bold; margin-top:5px;">{l['tithi']} лунные сутки</div>
<div style="color: #94a3b8; font-size:0.95em;">Освещенность: <b style="color:#ffffff;">{int(l['illum'])}%</b></div>
</div>
<div style="text-align: right;">
<div style="font-size: 1.8em; font-weight: bold;">{l['sign']}</div>
<div style="color: #38bdf8; font-size:1.6em; font-weight:bold;">{l['nak']}</div>
<div style="color: #f59e0b; font-weight:600; font-size:0.95em; margin-top:4px;">{l['nak_profile']['type']}</div>
</div>
</div>
<div style="margin-top:15px; padding:12px; background:rgba(56, 189, 248, 0.08); border-left:4px solid #38bdf8; border-radius:8px; backdrop-filter:blur(6px);">
<div style="font-size:0.9em; color:#cbd5e1;"><b>Поведение XAUUSD:</b> {l['nak_profile']['behavior']}</div>
</div>
<div style="margin-top:15px; padding:12px; background:rgba(255, 255, 255, 0.04); border:1px solid rgba(255, 255, 255, 0.12); border-radius:10px; backdrop-filter:blur(6px);">
<div style="font-size:0.85em; color:#94a3b8; text-transform:uppercase; letter-spacing:1px;">⏳ Следующая ингрессия накшатры:</div>
<div style="font-size:1.05em; color:#f1f5f9; margin-top:4px;">{nak_change_str}</div>
<div style="font-size:0.85em; color:#94a3b8; margin-top:2px;">Характер следующей накшатры: <span style="color:#f59e0b;">{next_nak['profile']['type'] if next_nak else '-'}</span> — {next_nak['profile']['behavior'] if next_nak else '-'}</div>
</div>
<div style="display: flex; justify-content: space-between; font-size: 1.1em; margin-top: 20px; border-top: 1px solid rgba(255,255,255,0.1); padding-top:15px;">
<div>🌕 <b>Полнолуние:</b> {l['full_dt'].strftime('%d.%m %H:%M')}</div>
<div style="text-align: right;">🌑 <b>Новолуние:</b> {l['new_dt'].strftime('%d.%m %H:%M')}</div>
</div>
</div>"""
    st.markdown(altar_html.replace('\n', ''), unsafe_allow_html=True)

    # Взаимное положение АК и AmK прямо сейчас
    ak_now = df_n.iloc[0]
    amk_now = df_n.iloc[1]
    rel_now = get_mutual_relation(ak_now['Lon'], amk_now['Lon'])

    st.markdown(f"""
    <div class="custom-metric-box" style="border-left:5px solid #8b5cf6; margin-bottom:20px;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div class="widget-title" style="margin:0;">📐 ВЗАИМНАЯ САМБАНДХА (АК ↔ AmK): {rel_now['badge']}</div>
            <div style="color:#8b5cf6; font-weight:bold; font-size:1.1em;">{rel_now['title']}</div>
        </div>
        <div style="font-size:0.95em; color:#cbd5e1; margin-top:8px;"><b>Влияние на Золото (XAUUSD):</b> {rel_now['market']}</div>
    </div>
    """, unsafe_allow_html=True)

    # Блок Gemini AI анализа
    GOOGLE_API_KEY = st.secrets.get("GOOGLE_API_KEY", "")
    rots_for_ai = find_rotations(now_u)
    ai_period_str = "Текущий момент"
    if len(rots_for_ai) >= 2:
        ai_period_str = f"С ротации {rots_for_ai[0]['dt'].strftime('%d.%m %H:%M')} по {rots_for_ai[1]['dt'].strftime('%d.%m %H:%M')}"

    if st.button("🤖 Сгенерировать глубокий XAUUSD-прогноз", use_container_width=True):
        if not GOOGLE_API_KEY:
            st.error("⚠️ На сервере не настроен GOOGLE_API_KEY в secrets!")
        else:
            with st.spinner("Анализирую динамику Золота через квантово-астрологическую матрицу..."):
                try:
                    genai.configure(api_key=GOOGLE_API_KEY)
                    model = genai.GenerativeModel('gemini-2.5-flash')
                    
                    sun_row = df_n[df_n['Planet'] == 'Sun'].iloc[0]
                    moon_row = df_n[df_n['Planet'] == 'Moon'].iloc[0]
                    rahu_row = df_n[df_n['Planet'] == 'Rahu'].iloc[0]
                    sat_row = df_n[df_n['Planet'] == 'Saturn'].iloc[0]
                    
                    ak_info = f"{ak_now['Planet']} ({ak_now['SpeedLabel']}) в {ZODIAC_SIGNS[int(ak_now['Lon']/30)]} {deg_to_dms(ak_now['Deg'])}, накшатра {NAKSHATRAS[int(ak_now['Lon']/(360/27))%27]}"
                    amk_info = f"{amk_now['Planet']} ({amk_now['SpeedLabel']}) в {ZODIAC_SIGNS[int(amk_now['Lon']/30)]} {deg_to_dms(amk_now['Deg'])}, накшатра {NAKSHATRAS[int(amk_now['Lon']/(360/27))%27]}"
                    sun_info = f"Солнце ({sun_row['SpeedLabel']}) в {ZODIAC_SIGNS[int(sun_row['Lon']/30)]} {deg_to_dms(sun_row['Deg'])}, накшатра {NAKSHATRAS[int(sun_row['Lon']/(360/27))%27]}"
                    moon_info = f"Луна в {ZODIAC_SIGNS[int(moon_row['Lon']/30)]} {deg_to_dms(moon_row['Deg'])}, накшатра {l['nak']} ({l['nak_profile']['type']})"
                    
                    prompt = f"""
Ты — институциональный квантовый трейдер и финансовый астролог, специализирующийся исключительно на золоте (XAUUSD).
Составь строгий, профессиональный торговый отчет без лишней воды и метафор.

Входные астрометрические параметры:
1. ЛУНА: {moon_info}. Освещенность: {int(l['illum'])}%. Торговый характер накшатры: {l['nak_profile']['behavior']}
2. СОЛНЦЕ (Главный управитель физического Золота): {sun_info}.
3. ATMAKARAKA (АК - генеральный вектор рынка): {ak_info}.
4. AMATYAKARAKA (AmK - механика толпы и реализация): {amk_info}.
   * Взаимное положение АК ↔ AmK: {rel_now['title']} ({rel_now['badge']}). Влияние: {rel_now['market']}
5. РАХУ (Спекулятивный леверидж, аномалии и ложные пробои): В знаке {ZODIAC_SIGNS[int(rahu_row['Lon']/30)]}, Статус к каракам: {rahu_row.get('Role', '-')}.
6. САТУРН (Институциональное сопротивление/ликвидность): {sat_row['Planet']} ({sat_row['SpeedLabel']}) в {ZODIAC_SIGNS[int(sat_row['Lon']/30)]}.

Структура ответа (строгие bullet-points):
• Психологический настрой рынка (ПНР) и Луна: настроение участников, ожидание ликвидности.
• Вектор Карак (АК ↔ AmK): как геометрия аспектов ({rel_now['title']}) раскроет движение котировок XAUUSD.
• Фактор Раху и Ловушки: зоны опасности, вероятность сквизов и ложных пробоев уровней.
• План по XAUUSD: сценарий движения золота (импульс, тест зоны сопротивления, проторговка или откат).
• Итоговый торговый вывод: конкретные рекомендации для позиции (Long / Short / Wait / Scale out).
"""
                    res_ai = model.generate_content(prompt)
                    st.session_state['last_ai_forecast'] = res_ai.text
                    st.session_state['last_ai_period'] = ai_period_str
                    st.info(res_ai.text)
                except Exception as e:
                    st.error(f"Сбой ИИ: {e}")

    # Блок отображения карак и планет
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("👑 Основные Караки и Статусы")
    c1, c2 = st.columns(2)
    with c1: st.markdown(f'<div class="custom-metric-box"><div class="widget-title">💎 ATMAKARAKA (АК)</div>{format_cell(df_n.iloc[0])}</div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="custom-metric-box"><div class="widget-title">🥈 AMATYAKARAKA (AmK)</div>{format_cell(df_n.iloc[1])}</div>', unsafe_allow_html=True)

    st.subheader("📋 Таблица статусов и скоростей планет")
    df_v = df_n.copy()
    df_v['Детализация'] = df_v.apply(format_cell, axis=1)
    st.write(df_v[['Role', 'Planet', 'SpeedLabel', 'Deg', 'Детализация']].to_html(escape=False, index=False).replace('\n', ''), unsafe_allow_html=True)


with t2:
    st.subheader("⚙️ Сетка планирования ротаций и XAUUSD-диагностика")
    cx, cy = st.columns(2)
    with cx: ds = st.date_input("Начало", datetime.now()); ts_i = st.time_input("Старт", time(0, 0))
    with cy: de = st.date_input("Конец", datetime.now() + timedelta(days=2)); te_i = st.time_input("Финиш", time(23, 59))
    
    if st.button("🚀 ПОСТРОИТЬ ТАБЛИЦУ РОТАЦИЙ И СГЕНЕРИРОВАТЬ ОТЧЕТ"):
        status_text = st.empty()
        p_bar = st.empty()
        status_text.markdown("⏳ **Синхронизация с эфемеридами, расчет взаимных самбандх и накшатр...**")
        
        s_u = datetime.combine(ds, ts_i) - timedelta(hours=3)
        e_u = datetime.combine(de, te_i) - timedelta(hours=3)
        results = []; curr = s_u; last_p = ""
        
        total_sec = (e_u - s_u).total_seconds()
        step_min = 3 
        total_steps = max(int(total_sec / (step_min * 60)), 1)
        current_step = 0
        days_ru = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        
        while curr < e_u:
            t_ev = ts.utc(curr.year, curr.month, curr.day, curr.hour, curr.minute)
            df_ev = get_planet_data(t_ev)
            
            new_p = f"{df_ev.iloc[0]['Planet']}-{df_ev.iloc[1]['Planet']}"
            if new_p != last_p:
                ak_p = df_ev.iloc[0]
                amk_p = df_ev.iloc[1]
                sun = df_ev[df_ev['Planet']=='Sun'].iloc[0]
                moon = df_ev[df_ev['Planet']=='Moon'].iloc[0]
                rahu = df_ev[df_ev['Planet']=='Rahu'].iloc[0]
                local_dt = curr + timedelta(hours=3)
                
                # Анализ самбандхи АК-AmK
                rel_info = get_mutual_relation(ak_p['Lon'], amk_p['Lon'])
                
                # Лунная накшатра и ее поведение
                m_nak = NAKSHATRAS[int(moon['Lon'] / (360/27)) % 27]
                m_prof = NAK_XAU_PROFILE.get(m_nak, {"type": "-", "behavior": "-"})
                
                # Объединенный блок даты и времени
                dt_block = f"""
                <div style="font-size:0.95em; line-height:1.2;">
                    <b style="color:#ffffff;">{local_dt.strftime("%d.%m.%Y")}</b><br>
                    <span style="color:#94a3b8; font-size:0.85em;">{days_ru[local_dt.weekday()]}</span><br>
                    <span style="color:#38bdf8; font-weight:700; font-size:1.1em;">{local_dt.strftime("%H:%M")}</span>
                </div>
                """
                
                # Блок вектора XAUUSD
                rel_block = f"""
                <div style="font-size:0.88em; line-height:1.3;">
                    <span style="background:#7c3aed; color:white; padding:2px 5px; border-radius:4px; font-weight:bold; font-size:0.8em;">{rel_info['badge']}</span><br>
                    <b style="color:#f1f5f9; font-size:0.9em;">{rel_info['title']}</b><br>
                    <span style="color:#cbd5e1; font-size:0.82em;">{rel_info['market']}</span>
                </div>
                """
                
                results.append({
                    "⏱️ Дата / Время": dt_block,
                    "🎯 Вектор XAUUSD (АК ↔ AmK)": rel_block,
                    "💎 АК": format_cell(ak_p),
                    "🥈 AmK": format_cell(amk_p),
                    "☀️ Солнце": format_cell(sun),
                    "🌙 Луна": format_cell(moon),
                    "🐉 Раху": format_cell(rahu),
                    "_raw_ak_planet": ak_p['Planet'],
                    "_raw_ak_lon": ak_p['Lon'],
                    "_raw_amk_planet": amk_p['Planet'],
                    "_raw_amk_lon": amk_p['Lon'],
                    "_raw_sun_lon": sun['Lon'],
                    "_raw_moon_lon": moon['Lon'],
                    "_raw_rahu_lon": rahu['Lon'],
                    "_raw_rahu_role": rahu.get('Role', '-'),
                    "_dt_iso": local_dt.isoformat()
                })
                last_p = new_p
            
            curr += timedelta(minutes=step_min)
            current_step += 1
            if current_step % 20 == 0 or current_step == total_steps:
                p_bar.progress(min(current_step / total_steps, 1.0))
                
        status_text.empty()
        p_bar.empty()
        
        # Сканирование графика смены накшатры Луны на весь период
        nak_timeline = scan_nakshatras_in_range(s_u, e_u)
        st.session_state['planner_results'] = results
        st.session_state['nak_timeline'] = nak_timeline

        if results:
            df_res = pd.DataFrame(results)
            display_cols = [c for c in df_res.columns if not c.startswith('_raw_') and not c.startswith('_dt_')]
            df_disp = df_res[display_cols]
            
            # Генерация таблицы накшатры для печати
            nak_rows_html = ""
            for item in nak_timeline:
                nak_rows_html += f"""
                <tr>
                    <td style="font-weight:bold; color:#0284c7;">{item['dt'].strftime('%d.%m.%Y %H:%M')}</td>
                    <td><b>{item['nakshatra']}</b></td>
                    <td>{item['lord']}</td>
                    <td style="color:#b45309; font-weight:600;">{item['profile']['type']}</td>
                    <td>{item['profile']['behavior']}</td>
                </tr>
                """
                
            guide_rel_rows_html = ""
            for k, v in MUTUAL_RELATIONS_GUIDE.items():
                guide_rel_rows_html += f"""
                <tr>
                    <td><b>{v['title']}</b></td>
                    <td style="font-weight:600; color:#4338ca;">{v['badge']}</td>
                    <td>{v['market']}</td>
                </tr>
                """

            table_main_html = df_disp.to_html(escape=False, index=False).replace('\n', '')
            
            print_all_html = f"""
            <script>
            function printFullReport() {{
                const win = window.open('', '_blank');
                win.document.write(`<html><head><title>Квантовый отчет XAUUSD</title>
                <style>
                    @page {{ size: landscape; margin: 8mm; }}
                    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; padding: 15px; color: #0f172a; font-size: 10px; }}
                    h2, h3 {{ color: #0369a1; margin-top: 15px; margin-bottom: 8px; text-transform: uppercase; }}
                    table {{ border-collapse: collapse; width: 100%; margin-bottom: 25px; page-break-inside: auto; }}
                    th, td {{ border: 1px solid #cbd5e1; padding: 6px; text-align: left; vertical-align: top; }}
                    th {{ background-color: #f1f5f9; color: #334155; font-size: 10px; font-weight: 700; }}
                    tr {{ page-break-inside: avoid; }}
                    .section-break {{ page-break-before: always; }}
                </style>
                </head><body>
                    <h2>📊 График ротаций и взаимных положений карак (XAUUSD)</h2>
                    <div style="margin-bottom:10px; color:#64748b; font-weight:600;">Диапазон: {ds.strftime('%d.%m.%Y')} — {de.strftime('%d.%m.%Y')}</div>
                    {table_main_html}
                    
                    <div class="section-break"></div>
                    <h3>🌙 Хронология смены лунных накшатр и поведение Золота</h3>
                    <table>
                        <thead>
                            <tr>
                                <th style="width:18%;">Дата и время ингрессии (МСК)</th>
                                <th style="width:15%;">Накшатра Луны</th>
                                <th style="width:12%;">Управитель</th>
                                <th style="width:20%;">Тип движения</th>
                                <th style="width:35%;">Паттерн поведения XAUUSD</th>
                            </tr>
                        </thead>
                        <tbody>{nak_rows_html}</tbody>
                    </table>

                    <h3>📚 Справочник взаимных аспектов (Самбандха) для торгового журнала</h3>
                    <table>
                        <thead>
                            <tr>
                                <th style="width:20%;">Позиция</th>
                                <th style="width:25%;">Классификация</th>
                                <th style="width:55%;">Поведение ликвидности и характер XAUUSD</th>
                            </tr>
                        </thead>
                        <tbody>{guide_rel_rows_html}</tbody>
                    </table>
                </body></html>`);
                win.document.close();
                setTimeout(() => {{ win.print(); }}, 600);
            }}
            </script>
            <button onclick="printFullReport()" style="width:100%; padding:14px; background:#0284c7; color:white; border:none; border-radius:8px; cursor:pointer; font-weight:bold; font-size:15px; box-shadow:0 4px 10px rgba(0,0,0,0.2); margin-bottom:15px;">🖨️ ПЕЧАТЬ ПОЛНОГО КВАНТОВОГО ОТЧЕТА СО ВСЕМИ СПРАВОЧНИКАМИ (АЛЬБОМНЫЙ ФОРМАТ)</button>
            """
            components.html(print_all_html, height=65)
            st.write(df_disp.to_html(escape=False, index=False), unsafe_allow_html=True)
            
            # Отображение хронологии накшатр прямо в интерфейсе
            with st.expander("🌙 Посмотреть хронологический график смены Лунных накшатр на период"):
                df_nak_screen = pd.DataFrame(nak_timeline)
                df_nak_screen['Время (МСК)'] = df_nak_screen['dt'].dt.strftime('%d.%m.%Y %H:%M')
                df_nak_screen['Тип импульса'] = df_nak_screen['profile'].apply(lambda x: x['type'])
                df_nak_screen['Поведение XAUUSD'] = df_nak_screen['profile'].apply(lambda x: x['behavior'])
                st.dataframe(df_nak_screen[['Время (МСК)', 'nakshatra', 'lord', 'Тип импульса', 'Поведение XAUUSD']], use_container_width=True)

    # ИИ-прогноз под конкретную ротацию из сетки
    if 'planner_results' in st.session_state and len(st.session_state['planner_results']) > 0:
        st.markdown("---")
        st.subheader("🤖 Целевой ИИ-прогноз для будущей точки графика")
        
        opts = {f"{r['_dt_iso'][:16].replace('T', ' ')} | АК: {r['_raw_ak_planet']} | AmK: {r['_raw_amk_planet']}": r for r in st.session_state['planner_results']}
        choice = st.selectbox("Выберите ротацию из таблицы:", list(opts.keys()))
        
        if st.button("🧠 Рассчитать квантовый сценарий на эту точку"):
            row = opts[choice]
            ak_info = f"{row['_raw_ak_planet']} в градусе {deg_to_dms(row['_raw_ak_lon'] % 30)}"
            amk_info = f"{row['_raw_amk_planet']} в градусе {deg_to_dms(row['_raw_amk_lon'] % 30)}"
            rel_plan = get_mutual_relation(row['_raw_ak_lon'], row['_raw_amk_lon'])
            
            if not GOOGLE_API_KEY:
                st.error("⚠️ На сервере не настроен GOOGLE_API_KEY!")
            else:
                with st.spinner("Формирую целевой аудит..."):
                    try:
                        genai.configure(api_key=GOOGLE_API_KEY)
                        model = genai.GenerativeModel('gemini-2.5-flash')
                        
                        prompt_f = f"""
Ты — профессиональный финансовый астролог и трейдер XAUUSD.
Подготовь сухой аналитический отчет для будущей смены ротации карак: {choice}.

Параметры:
- АК: {ak_info}
- AmK: {amk_info}
- Взаимная Самбандха (АК-AmK): {rel_plan['title']} ({rel_plan['badge']}). Эффект: {rel_plan['market']}
- Солнце (Золото): долгота {deg_to_dms(row['_raw_sun_lon'] % 30)}
- Луна: долгота {deg_to_dms(row['_raw_moon_lon'] % 30)}
- Раху: статус {row['_raw_rahu_role']}

Дай краткие тезисы:
1. Ожидаемая реакция Золота на аспект {rel_plan['title']}.
2. Механика набора ликвидности (истинный пробой или ловушка).
3. Тактический план для позиции трейдера.
"""
                        resp = model.generate_content(prompt_f)
                        st.session_state['future_ai_forecast'] = resp.text
                        st.info(resp.text)
                    except Exception as e:
                        st.error(f"Ошибка ИИ: {e}")


with t3:
    st.subheader("⚡ Мониторинг Гандант (Диапазон дат)")
    st.markdown("<p style='color: #cbd5e1; font-size: 0.95rem;'>Критические зоны слома ликвидности и аномальной волатильности на Золоте (4-я пада Рыб, Рака, Скорпиона).</p>", unsafe_allow_html=True)

    col_g1, col_g2 = st.columns(2)
    with col_g1: g_start_date = st.date_input("Дата НАЧАЛА", datetime.now(), key="g_start")
    with col_g2: g_end_date = st.date_input("Дата ОКОНЧАНИЯ", datetime.now() + timedelta(days=7), key="g_end")

    if st.button("🚀 СКАНИРОВАТЬ ДИАПАЗОН НА ГАНДАНТЫ", use_container_width=True):
        s_dt = datetime.combine(g_start_date, time(0, 0)) - timedelta(hours=3)
        e_dt = datetime.combine(g_end_date, time(23, 59)) - timedelta(hours=3)
        
        with st.spinner("Сканирование эфемерид..."):
            g_events = scan_gandanta_range(s_dt, e_dt, step_hours=1)
        # --- БЛОК ЭКСПОРТА ДЛЯ MAX PRO TRADER HUB ---
        if g_events:
            export_list = []
            for item in g_events:
                duration_hours = round((item['end_dt'] - item['start_dt']).total_seconds() / 3600, 2)
                export_list.append({
                    "planet": item['planet'],
                    "role": item['role'],
                    "sign": item['sign'],
                    "nakshatra": item['nakshatra'],
                    "pada": item['pada'],
                    "start_time_iso": item['start_dt'].isoformat(),
                    "end_time_iso": item['end_dt'].isoformat(),
                    "start_timestamp": int(item['start_dt'].timestamp()),
                    "end_timestamp": int(item['end_dt'].timestamp()),
                    "duration_hours": duration_hours,
                    "start_deg": round(item['start_deg'], 4),
                    "end_deg": round(item['end_deg'], 4)
                })

            df_export = pd.DataFrame(export_list)
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.subheader("📥 Экспорт данных для Max Pro Trader Hub")
            
            col_csv, col_json = st.columns(2)
            with col_csv:
                csv_bytes = df_export.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📄 Скачать CSV (Max Pro Hub)",
                    data=csv_bytes,
                    file_name=f"gandanta_{g_start_date.strftime('%Y%m%d')}_{g_end_date.strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            with col_json:
                json_bytes = json.dumps(export_list, ensure_ascii=False, indent=4).encode('utf-8')
                st.download_button(
                    label="📦 Скачать JSON (Max Pro Hub)",
                    data=json_bytes,
                    file_name=f"gandanta_{g_start_date.strftime('%Y%m%d')}_{g_end_date.strftime('%Y%m%d')}.json",
                    mime="application/json",
                    use_container_width=True
                )
        if not g_events:
            st.success("✅ За выбранный период планет в критических зонах Ганданты не обнаружено.")
        else:
            st.warning(f"🚨 Найдено периодов Ганданты: **{len(g_events)}**. Высокий риск слома тренда по XAUUSD!")

            html_g_table = """
            <table style="width:100%; border-collapse:collapse; background-color:#111827; border-radius:10px; overflow:hidden; margin-top:15px; font-family:'Montserrat', sans-serif;">
                <thead>
                    <tr style="background-color:#1e293b; color:#94a3b8; font-size:0.8rem; text-align:left;">
                        <th style="padding:12px; width:22%;">ПЕРИОД (С — ПО)</th>
                        <th style="padding:12px; width:12%;">ОБЪЕКТ</th>
                        <th style="padding:12px; width:12%;">РОЛЬ</th>
                        <th style="padding:12px; width:22%;">ПОЛОЖЕНИЕ В ЗОДИАКЕ</th>
                        <th style="padding:12px; width:20%;">НАКШАТРА & ПАДА</th>
                        <th style="padding:12px; width:12%;">СТАТУС</th>
                    </tr>
                </thead>
                <tbody>
            """

            for item in g_events:
                p_icon = P_ICONS.get(item['planet'], item['planet'])
                z_icon = Z_ICONS.get(item['sign'], item['sign'])
                time_str = f"{item['start_dt'].strftime('%d.%m.%Y %H:%M')} — {item['end_dt'].strftime('%d.%m.%Y %H:%M')}"
                deg_str = f"{deg_to_dms(item['start_deg'])} → {deg_to_dms(item['end_deg'])}"

                html_g_table += f"""
                <tr style="border-bottom:1px solid #1e293b; font-size:0.85rem; background-color: rgba(185, 28, 28, 0.15);">
                    <td style="padding:12px; font-weight:bold; color:#fca5a5;">{time_str}</td>
                    <td style="padding:12px;"><b style="color:#ffffff; font-size:0.95rem;">{p_icon}</b></td>
                    <td style="padding:12px;"><span style="background:#7c3aed; color:white; padding:2px 6px; border-radius:4px; font-size:0.75em; font-weight:bold;">{item['role']}</span></td>
                    <td style="padding:12px; color:#f1f5f9;"><b>{z_icon}</b> <span style="font-family:monospace; color:#38bdf8; font-weight:600;">{deg_str}</span></td>
                    <td style="padding:12px; color:#cbd5e1;"><b>{item['nakshatra']}</b> (Пада {item['pada']})</td>
                    <td style="padding:12px;"><span style="background-color:#b91c1c; color:#ffffff; font-size:0.75rem; padding:4px 8px; border-radius:4px; font-weight:bold;">🔥 ГАНДАНТА</span></td>
                </tr>
                """

            html_g_table += "</tbody></table>"
            st.write(html_g_table.replace('\n', ''), unsafe_allow_html=True)