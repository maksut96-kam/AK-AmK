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
# ⛔ БЛОК 1: КОНФИГУРАЦИЯ И СТИЛИ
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

try:
    ts, eph = init_engine()
    ENGINE_READY = True
except Exception as e:
    ts, eph = None, None
    ENGINE_READY = False
    st.error(f"⚠️ Ошибка загрузки эфемерид de421.bsp: {e}")

# ============================================================
# 📚 БЛОК СПРАВОЧНИКОВ: НАКШАТРЫ, САМБАНДХА И ЗОЛОТО
# ============================================================
ZODIAC_SIGNS = ["Овен", "Телец", "Близнецы", "Рак", "Лев", "Дева", "Весы", "Скорпион", "Стрелец", "Козерог", "Водолей", "Рыбы"]

SIGN_RULERS = {
    'Sun': [4],         # Лев
    'Moon': [3],        # Рак
    'Mars': [0, 7],     # Овен, Скорпион
    'Mercury': [2, 5],  # Близнецы, Дева
    'Jupiter': [8, 11], # Стрелец, Рыбы
    'Venus': [1, 6],    # Телец, Весы
    'Saturn': [9, 10]   # Козерог, Водолей
}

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
    "Мула": {"type": "⚡ Слом структуры / Глубинный слив", "behavior": "Агрессивные разворотные импульсы, слом многодневных трендов, панические движения."},
    "Пурва-Ашадха": {"type": "🌊 Волна ликвидности", "behavior": "Нарастание торговых объемов, сильное направленное волновое движение."},
    "Уттара-Ашадха": {"type": "🏆 Фиксация победы тренда", "behavior": "Окончательное закрепление выше/ниже ключевого психологического круглого уровня."},
    "Шравана": {"type": "👂 Реакция на макроданные", "behavior": "Рынок слушает новости (ФРС, инфляция, ставки), отработка заявлений спикеров."},
    "Дханишта": {"type": "🥁 Ритмичный импульс", "behavior": "Серия уверенных однонаправленных свечей, идеальная работа импульсных стратегий."},
    "Шатабхиша": {"type": "🌀 Скрытые ордера / Аномалии", "behavior": "Работа айсберг-заявок, неожиданные остановки цены в воздухе, сложный для чтения флэт."},
    "Пурва-Бхадрапада": {"type": "⚡ Экстремальный взрыв волатильности", "behavior": "Очень резкие, драматические свечи на XAUUSD, сильные двухсторонние выносы."},
    "Уттара-Бхадрапада": {"type": "🌊 Глубокая ликвидность", "behavior": "Спокойное, мощное глубинное удержание позиций фондами, защита ключевых минимумов."},
    "Ревати": {"type": "🏁 Экспирация / Завершение цикла", "behavior": "Закрытие позиций перед выходными/новым циклом, медленное затухание в рендж."}
}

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

STATIONARY_THRESHOLDS = {
    swe.MERCURY: 0.015,
    swe.VENUS: 0.010,
    swe.MARS: 0.008,
    swe.JUPITER: 0.004,
    swe.SATURN: 0.003
}

# ============================================================
# 🪐 СЛОЙ ПЛАНЕТ ЮЛИ (XAUUSD) + НАВАМША (D9) + БРИФИНГ 4 ШАГА
# ============================================================
PLANET_XAU_PROFILES = {
    "Sun": {
        "ru_name": "Солнце",
        "function": "Системный вектор USD и статус актива. Задаёт «официальную» линию рынка и уважение к старшим уровням.",
        "candles_liq": "Широкие, уверенные направленные свечи в ключевые сессии (Лондон / Нью-Йорк).",
        "d9_weakness": "Утрата лидерства тренда: уровень выглядит сильным на старшем ТФ, но не удерживает пробой."
    },
    "Moon": {
        "ru_name": "Луна",
        "function": "Поток розничной и краткосрочной ликвидности, смена настроений, реакция на заголовки.",
        "candles_liq": "Быстрые эмоциональные волны, чувствительность к смене торговых сессий.",
        "d9_weakness": "Резкая смена сентимента, «пустые» панические проливы и быстрые V-образные выкупы."
    },
    "Mars": {
        "ru_name": "Марс",
        "function": "Агрессивный маркет-ордер, пробойный импульс, защита и атака экстремумов.",
        "candles_liq": "Длинные импульсные тела свечей, резкий снос стопов, минимальные паузы.",
        "d9_weakness": "Фальстарт: агрессивный выстрел захлёбывается в лимитной стене и резко вкатывает обратно."
    },
    "Mercury": {
        "ru_name": "Меркурий",
        "function": "Внутридневная спекуляция, скальпинг, арбитраж, реакция на макростатистику и словесные интервенции.",
        "candles_liq": "Рваная двусторонняя амплитуда, быстрые переключения, частые ретесты мелких уровней.",
        "d9_weakness": "Информационный шум и «пила»: множество ложных технических сигналов без развития тренда."
    },
    "Jupiter": {
        "ru_name": "Юпитер",
        "function": "Природный драйвер золота (XAU): институциональный спрос, расширение диапазона, аппетит к масштабу.",
        "candles_liq": "Плавный, объёмный тренд с последовательным обновлением диапазона.",
        "d9_weakness": "Перегрев ожиданий: цена уходит слишком далеко от справедливой стоимости и резко сдувается."
    },
    "Venus": {
        "ru_name": "Венера",
        "function": "Баланс, ликвидность, техническая «красота» паттернов, приток капитала в комфортные зоны.",
        "candles_liq": "Ровные каналы, аккуратные откаты к уровням, плавное перераспределение объёма.",
        "d9_weakness": "Обманчивый комфорт: идеальная графическая фигура ломается из-за недооценки риска."
    },
    "Saturn": {
        "ru_name": "Сатурн",
        "function": "Давление, сжатие диапазона, длительное накопление/распределение, жёсткая дисциплина структуры.",
        "candles_liq": "Медленные, тяжёлые движения, долгие проторговки, упорное выдавливание цены.",
        "d9_weakness": "Вязкий тупик: затяжное изматывание позиций и болезненные ложные выходы из узкого флэта."
    },
    "Rahu": {
        "ru_name": "Раху (фильтр искажений)",
        "function": "Аномальная волатильность, алгоритмический дисбаланс, перекос позиционирования толпы.",
        "candles_liq": "Шпильки, разрывы ликвидности, вынос «очевидных» уровней против консенсуса.",
        "d9_weakness": "Оценивается по диспозитору в D9: чем слабее управитель знака Раху в D9, тем хаотичнее и глубже выносы стопов."
    }
}

ZODIAC_SIGN_LORDS = [
    "Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
    "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"
]

# Глубокий ритм/механика накшатр для сверки связки АК (вектор) + AmK (механизм реализации)
NAKSHATRA_RHYTHM_MAP = {
    "Ашвини": ("impulse", "быстрый прорывной старт"),
    "Бхарани": ("pressure", "давление и зачистка экстремумов"),
    "Криттика": ("impulse", "острый пробойный импульс"),
    "Рохини": ("structure", "устойчивый набор позиции"),
    "Мригашира": ("tactical", "поисковый тест границ диапазона"),
    "Ардра": ("distortion", "штормовая волатильность и сквизы"),
    "Пунарвасу": ("tactical", "возврат к балансу и ретест"),
    "Пушья": ("structure", "институциональное удержание структуры"),
    "Ашлеша": ("distortion", "манипулятивные ловушки и ложные выносы"),
    "Магха": ("impulse", "масштабный объёмный импульс"),
    "Пурва-Пхалгуни": ("tactical", "фиксация и коррекционный откат"),
    "Уттара-Пхалгуни": ("structure", "структурный трендовый ход"),
    "Хаста": ("tactical", "быстрая внутридневная перестройка"),
    "Читра": ("tactical", "точная отработка уровней и ретестов"),
    "Свати": ("distortion", "расширение диапазона и смена ветра"),
    "Вишакха": ("impulse", "целевой пробой к магниту ликвидности"),
    "Анурадха": ("structure", "плавный управляемый канал"),
    "Джьешта": ("distortion", "кульминация и проверка стопов перед разворотом"),
    "Мула": ("distortion", "глубинный слом структуры"),
    "Пурва-Ашадха": ("impulse", "волновой разгон объёма"),
    "Уттара-Ашадха": ("structure", "закрепление за ключевым уровнем"),
    "Шравана": ("tactical", "чувствительность к макрофону и заголовкам"),
    "Дханишта": ("impulse", "ритмичный направленный импульс"),
    "Шатабхиша": ("distortion", "скрытые ордера и аномальные остановки"),
    "Пурва-Бхадрапада": ("distortion", "резкий выброс волатильности"),
    "Уттара-Бхадрапада": ("structure", "глубинная ликвидность и вязкая защита уровней"),
    "Ревати": ("tactical", "затухание цикла и переход в рендж")
}

def get_d9_info(lon):
    """Переводит сидерическую долготу (0..360) в знак Навамши (D9) и находит диспозитора знака в D9."""
    lon_norm = lon % 360.0
    nav_total = int((lon_norm * 9.0) / 30.0)
    d9_sign_idx = nav_total % 12
    pada = (nav_total % 4) + 1
    d9_sign = ZODIAC_SIGNS[d9_sign_idx]
    d9_lord = ZODIAC_SIGN_LORDS[d9_sign_idx]
    return {
        "nav_total": nav_total,
        "d9_sign_idx": d9_sign_idx,
        "d9_sign": d9_sign,
        "d9_lord": d9_lord,
        "pada": pada
    }

def evaluate_d9_layer(df_planets, ak_name, amk_name):
    """Анализирует D9: положение АК/AmK в D9, узлы АК+Раху / Луна+Раху в одном знаке D9 и диспозитора Раху."""
    d9_map = {}
    for _, row in df_planets.iterrows():
        d9_map[row["Planet"]] = get_d9_info(row["Lon"])

    ak_d9 = d9_map.get(ak_name, {})
    amk_d9 = d9_map.get(amk_name, {})
    moon_d9 = d9_map.get("Moon", {})
    rahu_d9 = d9_map.get("Rahu", {})

    rahu_d9_lord = rahu_d9.get("d9_lord", "-")
    rahu_lord_d9_info = d9_map.get(rahu_d9_lord, {})

    ak_rahu_same_d9 = (ak_d9.get("d9_sign_idx") == rahu_d9.get("d9_sign_idx"))
    moon_rahu_same_d9 = (moon_d9.get("d9_sign_idx") == rahu_d9.get("d9_sign_idx"))

    return {
        "d9_map": d9_map,
        "ak_d9": ak_d9,
        "amk_d9": amk_d9,
        "moon_d9": moon_d9,
        "rahu_d9": rahu_d9,
        "rahu_d9_lord": rahu_d9_lord,
        "rahu_lord_d9_info": rahu_lord_d9_info,
        "ak_rahu_same_d9": ak_rahu_same_d9,
        "moon_rahu_same_d9": moon_rahu_same_d9
    }

def build_xau_briefing_4steps(df_planets, ak_row, amk_row, rel_info, is_parivartana=False, is_yuddha=False, dyn_info=None):
    """Собирает брифинг по 4 шагам Юли (D1 + D9) с углублённой сверкой АК+AmK и практическими правилами."""
    d9_res = evaluate_d9_layer(df_planets, ak_row["Planet"], amk_row["Planet"])
    ak_prof = PLANET_XAU_PROFILES.get(ak_row["Planet"], {})
    amk_prof = PLANET_XAU_PROFILES.get(amk_row["Planet"], {})
    rahu_prof = PLANET_XAU_PROFILES.get("Rahu", {})

    n_deg = 360.0 / 27.0
    nak_ak = NAKSHATRAS[int(ak_row["Lon"] / n_deg) % 27]
    pada_ak = int((ak_row["Lon"] % n_deg) / (n_deg / 4.0)) + 1
    nak_amk = NAKSHATRAS[int(amk_row["Lon"] / n_deg) % 27]
    pada_amk = int((amk_row["Lon"] % n_deg) / (n_deg / 4.0)) + 1

    ak_rhythm, ak_rhythm_desc = NAKSHATRA_RHYTHM_MAP.get(nak_ak, ("structure", "базовый ритм"))
    amk_rhythm, amk_rhythm_desc = NAKSHATRA_RHYTHM_MAP.get(nak_amk, ("structure", "базовый ритм"))

    # Шаг 1: Чистота сигнала АК (D1 -> D9)
    step1 = (
        f"АК {ak_prof.get('ru_name', ak_row['Planet'])} в {nak_ak} (пада {pada_ak}) → "
        f"в D9 знак {d9_res['ak_d9'].get('d9_sign', '-')} (диспозитор в D9: {d9_res['ak_d9'].get('d9_lord', '-')}). "
        f"Функция: {ak_prof.get('function', '')}"
    )

    # Шаг 2: Углублённая сверка связки АК (вектор) + AmK (механизм реализации) + Самбандха / скорости
    rel_key = rel_info.get("key", "")
    has_friction = (
        is_yuddha
        or rel_key in ["6/8", "2/12", "1/7"]
        or (ak_rhythm == "impulse" and amk_rhythm in ["distortion", "pressure"])
        or amk_row.get("SpeedCode") in ["R", "SR", "SD"]
        or (dyn_info and dyn_info.get("code") in ["HEAD_ON", "EXHAUSTION"])
    )

    if is_parivartana and not has_friction:
        step2 = (
            f"Согласованная связка с Карака-Паривартханой: вектор АК ({nak_ak} — {ak_rhythm_desc}) "
            f"поддержан ресурсом AmK ({amk_prof.get('ru_name', amk_row['Planet'])} в {nak_amk} — {amk_rhythm_desc})."
        )
        entry_cond = "Вход по тренду на пробое с подтверждением или на первом аккуратном откате"
    elif has_friction:
        step2 = (
            f"Двухфазный сценарий АК ({nak_ak}: {ak_rhythm_desc}) ↔ AmK ({nak_amk}: {amk_rhythm_desc}, {rel_info.get('title', '')}): "
            f"между вектором и механизмом исполнения есть трение — первый импульс часто проверяет ликвидность/стопы перед основным ходом."
        )
        entry_cond = "Ретест уровня или работа после снятия стопов (не входить в догонку на первой свече)"
    else:
        step2 = (
            f"Рабочая связка АК ({nak_ak} — {ak_rhythm_desc}) + AmK ({nak_amk} — {amk_rhythm_desc}) через {rel_info.get('title', '')}: "
            f"реализация поддерживает основной вектор при подтверждении объёмом сессии."
        )
        entry_cond = "Подтверждённый импульс / ретест после закрепления за уровнем"

    # Шаг 3: Скрытые узлы в D9 + диспозитор Раху в D9
    d9_notes = []
    if d9_res["ak_rahu_same_d9"]:
        d9_notes.append(f"Узел в D9: АК + Раху в одном знаке ({d9_res['rahu_d9'].get('d9_sign')}) — повышенный риск резких выносов и искажений")
    if d9_res["moon_rahu_same_d9"]:
        d9_notes.append(f"Узел в D9: Луна + Раху в одном знаке ({d9_res['rahu_d9'].get('d9_sign')}) — повышенный риск эмоциональных проливов и шпилек")

    disp_lord = d9_res["rahu_d9_lord"]
    disp_lord_ru = PLANET_XAU_PROFILES.get(disp_lord, {}).get("ru_name", disp_lord)
    disp_sign = d9_res["rahu_lord_d9_info"].get("d9_sign", "-")
    step3 = (
        f"Раху в D9: {d9_res['rahu_d9'].get('d9_sign', '-')} (диспозитор в D9: {disp_lord_ru}, сам в D9 в знаке {disp_sign}). "
        + (" | ".join(d9_notes) if d9_notes else "Прямого совпадения АК/Луны с Раху в одном знаке D9 нет — проверять уровни в штатном режиме.")
    )

    # Шаг 4: Итог в 3 строки + практическое правило по кинематике/стационару
    practical_rule = ""
    if dyn_info:
        if dyn_info.get("code") == "HEAD_ON":
            practical_rule = "Таран/сквиз: не входить по рынку на 1-й свече пробоя; ждать закрытия H1 и реакции на снятие ликвидности."
        elif dyn_info.get("code") == "EXHAUSTION":
            practical_rule = "Сдача статуса/затухание: не ждать тренда по инерции, фиксировать часть прибыли ближе к целям, работать от границ диапазона."
        else:
            practical_rule = "Директный ход: работать по подтверждённому импульсу с опорой на структуру сессии."

    if ak_row.get("SpeedCode") in ["SR", "SD"] or amk_row.get("SpeedCode") in ["SR", "SD"]:
        practical_rule += " Стационар (S): использовать только рядом с сильным уровнем/экстремумом после слома микроструктуры."

    if d9_res["ak_rahu_same_d9"] or d9_res["moon_rahu_same_d9"] or is_yuddha:
        regime = f"Сбор стопов / повышенная волатильность (АК: {ak_prof.get('ru_name', ak_row['Planet'])})"
        mistake = f"Торопиться со входом в узел D9 ({', '.join(d9_notes) if d9_notes else 'Karaka Yuddha'}) при диспозиторе Раху {disp_lord_ru}"
    elif has_friction:
        regime = f"Двухфазный диапазон / ретест (АК: {ak_prof.get('ru_name', ak_row['Planet'])} ↔ AmK: {amk_prof.get('ru_name', amk_row['Planet'])})"
        mistake = f"Гнаться за первым пробоем в {nak_ak}, игнорируя трение с AmK ({nak_amk}) и риск слабости в D9"
    else:
        regime = f"Направленный структурный тренд (АК: {ak_prof.get('ru_name', ak_row['Planet'])})"
        mistake = f"Игнорировать риск слабости в D9: {ak_prof.get('d9_weakness', rahu_prof.get('d9_weakness', ''))}"

    return {
        "d9_res": d9_res,
        "nak_ak": nak_ak,
        "pada_ak": pada_ak,
        "nak_amk": nak_amk,
        "pada_amk": pada_amk,
        "step1": step1,
        "step2": step2,
        "step3": step3,
        "practical_rule": practical_rule,
        "three_lines": {
            "regime": regime,
            "entry": entry_cond,
            "mistake": mistake
        }
    }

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

def check_karaka_parivartana(ak_planet, ak_lon, amk_planet, amk_lon):
    if ak_planet not in SIGN_RULERS or amk_planet not in SIGN_RULERS:
        return False
    sign_ak = int(ak_lon / 30) % 12
    sign_amk = int(amk_lon / 30) % 12
    return (sign_ak in SIGN_RULERS[amk_planet]) and (sign_amk in SIGN_RULERS[ak_planet])

def check_karaka_yuddha(ak_deg, amk_deg, orb_deg=5.0/60.0):
    diff = abs(ak_deg - amk_deg)
    return (diff <= orb_deg), diff

def classify_rotation_dynamics(planet_new, speed_new, planet_old, speed_old):
    v_rel = abs(speed_new - speed_old)
    if (speed_new > 0 and speed_old < 0) or v_rel >= 0.50:
        return {
            "code": "HEAD_ON",
            "badge": "⚡ ТАРАН / СКВИЗ",
            "color": "#ef4444",
            "print_color": "#991b1b",
            "bg_rgba": "rgba(239, 68, 68, 0.14)",
            "print_bg": "#fef2f2",
            "title": f"Лобовое схождение ({planet_new} {speed_new:+.2f}°/сут ↔️ {planet_old} {speed_old:+.2f}°/сут | Vсближ = {v_rel:.2f}°/сут)",
            "desc": "Резкий вынос ликвидности, шпилька, риск ложного пробоя и быстрого возврата в диапазон. Тактика: не входить по рынку в момент пробоя; ждать закрытия H1."
        }
    elif speed_old < 0 and (abs(speed_new) <= 0.08 or v_rel < 0.15):
        return {
            "code": "EXHAUSTION",
            "badge": "🥀 СДАЧА / ИСТОЩЕНИЕ",
            "color": "#f59e0b",
            "print_color": "#92400e",
            "bg_rgba": "rgba(245, 158, 11, 0.14)",
            "print_bg": "#fffbeb",
            "title": f"Сдача статуса ({planet_old} {speed_old:+.2f}°/сут уступает {planet_new} {speed_new:+.2f}°/сут | Vсближ = {v_rel:.2f}°/сут)",
            "desc": "Истощение импульса, уход институционального объема, затухание движения в пилообразный боковик."
        }
    else:
        return {
            "code": "DIRECT_DRIVE",
            "badge": "🚀 ИСТИННЫЙ ИМПУЛЬС",
            "color": "#10b981",
            "print_color": "#065f46",
            "bg_rgba": "rgba(16, 185, 129, 0.14)",
            "print_bg": "#ecfdf5",
            "title": f"Директный перехват ({planet_new} {speed_new:+.2f}°/сут обгоняет {planet_old} {speed_old:+.2f}°/сут | Vсближ = {v_rel:.2f}°/сут)",
            "desc": "Органичный направленный импульс с подтверждением торговым объемом по тренду."
        }

def get_planet_speed_data(t_ut, obj_id, flags):
    flags_with_speed = flags | swe.FLG_SPEED
    pos, _ = swe.calc_ut(t_ut, obj_id, flags_with_speed)
    lon = pos[0]
    speed = pos[3]
    
    if obj_id in [swe.SUN, swe.MOON]:
        st_code = "D"
        st_label = "Директ"
        st_badge = "<span style='background:#10b981; color:white; padding:1px 6px; border-radius:3px; font-size:0.75em; font-weight:bold;'>▶️ ДИРЕКТ</span>"
        return lon, speed, st_code, st_label, st_badge

    th = STATIONARY_THRESHOLDS.get(obj_id, 0.004)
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
    s_idx = int(lon / 30) % 12; n_deg = 360/27; n_idx = int(lon / n_deg) % 27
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
        extra_str = f" <br><span class='cell-sub-warn' style='color:#fca5a5; font-size:0.85em;'>(Прямые: {norm_d}°{norm_m:02d}')</span>"
    else:
        deg_str = deg_to_dms(deg_in_sign)

    return f"""<div style='font-size:1.12em; line-height:1.35; {bg_style}'><b>{P_ICONS.get(row['Planet'], row['Planet'])}</b> {speed_badge} | {Z_ICONS[ZODIAC_SIGNS[s_idx]]} {deg_str}{role_mark}{gandanta_mark}{extra_str}<br><span class='cell-nak' style='color:#38bdf8; font-weight:700; font-size:1.02em;'>{NAKSHATRAS[n_idx]}</span> ({NAK_LORDS[n_idx]})<br><span class='cell-sym' style='font-size:0.82em; color:#94a3b8;'>{NAK_TEXT_SYMBOLS[n_idx]}</span><br><span class='cell-pada' style='color:#64748b; font-size:0.82em; font-weight:600;'>Пада {pada} | Упр: {PADA_LORDS_MAP[nav_idx]}</span></div>"""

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
    illum_now = (1 - math.cos(math.radians(now_diff))) / 2 * 100
    t_next_h = ts.utc(t_now.utc_datetime() + timedelta(hours=1))
    illum_next = (1 - math.cos(math.radians(get_diff(t_next_h)))) / 2 * 100
    is_waxing = illum_next >= illum_now

    m_lon = (earth.at(t_now).observe(eph['moon']).ecliptic_latlon()[1].degrees - ayan) % 360
    nak_name = NAKSHATRAS[int(m_lon/(360/27))%27]
    return {
        "tithi": math.ceil(now_diff / 12) or 1, 
        "phase_icon": ["🌑","🌒","🌓","🌔","🌕","🌖","🌗","🌘"][int(((now_diff + 22.5) % 360) / 45)], 
        "illum": illum_now,
        "is_waxing": is_waxing,
        "sign": ZODIAC_SIGNS[int(m_lon / 30) % 12], 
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

def scan_stationarity_in_range(start_utc, end_utc):
    """
    Сканирует планеты на предмет попадания в зону стационарности (|V| <= порог)
    внутри выбранного диапазона и вычисляет точное окно начала, окончания и длительности.
    """
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SIDEREAL | swe.FLG_SWIEPH | swe.FLG_SPEED
    planets = [
        ("Mercury (Меркурий)", swe.MERCURY),
        ("Venus (Венера)", swe.VENUS),
        ("Mars (Марс)", swe.MARS),
        ("Jupiter (Юпитер)", swe.JUPITER),
        ("Saturn (Сатурн)", swe.SATURN)
    ]
    events = []
    search_start = start_utc - timedelta(days=10)
    search_end = end_utc + timedelta(days=10)
    coarse_step = timedelta(hours=3)

    for p_label, obj_id in planets:
        th = STATIONARY_THRESHOLDS[obj_id]
        in_stat = False
        st_start = None
        v_before = 0.0
        prev_dt = search_start

        curr = search_start
        while curr <= search_end:
            t_ev = ts.utc(curr.year, curr.month, curr.day, curr.hour, curr.minute)
            pos, _ = swe.calc_ut(t_ev.ut1, obj_id, flags)
            spd = pos[3]

            if abs(spd) <= th and not in_stat:
                # Уточняем момент входа в стационар с шагом 1 час
                probe = prev_dt + timedelta(hours=1)
                entry_dt = curr
                while probe <= curr:
                    t_p = ts.utc(probe.year, probe.month, probe.day, probe.hour, probe.minute)
                    p_pos, _ = swe.calc_ut(t_p.ut1, obj_id, flags)
                    if abs(p_pos[3]) <= th:
                        entry_dt = probe
                        break
                    v_before = p_pos[3]
                    probe += timedelta(hours=1)
                in_stat = True
                st_start = entry_dt
            elif abs(spd) > th and in_stat:
                # Уточняем момент выхода из стационара с шагом 1 час
                probe = prev_dt + timedelta(hours=1)
                exit_dt = curr
                exit_spd = spd
                while probe <= curr:
                    t_p = ts.utc(probe.year, probe.month, probe.day, probe.hour, probe.minute)
                    p_pos, _ = swe.calc_ut(t_p.ut1, obj_id, flags)
                    if abs(p_pos[3]) > th:
                        exit_dt = probe
                        exit_spd = p_pos[3]
                        break
                    probe += timedelta(hours=1)

                in_stat = False
                st_end = exit_dt
                if st_end >= start_utc and st_start <= end_utc:
                    if v_before > 0 and exit_spd < 0:
                        turn_dir = "D ➔ R (Разворот в ретро)"
                    elif v_before < 0 and exit_spd > 0:
                        turn_dir = "R ➔ D (Выход в директ)"
                    else:
                        turn_dir = "Остановка вектора"

                    dur_hours = (st_end - st_start).total_seconds() / 3600.0
                    dur_str = f"~{dur_hours:.1f} ч ({dur_hours/24:.1f} дн)" if dur_hours >= 48 else f"~{dur_hours:.1f} ч"

                    events.append({
                        "planet": p_label,
                        "direction": turn_dir,
                        "start_local": st_start + timedelta(hours=3),
                        "end_local": st_end + timedelta(hours=3),
                        "duration": dur_str,
                        "comment": "Возможен абсолютный экстремум (хай/лоу недели) по золоту"
                    })
                st_start = None
                v_before = exit_spd

            if not in_stat:
                v_before = spd
            prev_dt = curr
            curr += coarse_step

    events.sort(key=lambda x: x["start_local"])
    return events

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
    
    nak_change_str = "Расчет ингрессии..."
    if next_nak:
        rem_min = int((next_nak['dt_local'] - (now_u + timedelta(hours=3))).total_seconds() / 60)
        hours_rem = rem_min // 60
        mins_rem = rem_min % 60
        nak_change_str = f"<b>{next_nak['dt_local'].strftime('%d.%m %H:%M')} МСК</b> (через {hours_rem} ч {mins_rem} мин) ➔ <b style='color:#38bdf8;'>{next_nak['next_nak']}</b> (Упр: {next_nak['next_lord']})"

    if l['is_waxing']:
        illum_arrow_html = "<span style='color:#10b981; font-weight:700;'>📈 Освещённость растёт (фаза экспансии / набор позиций)</span>"
        bar_gradient = "linear-gradient(90deg, #0284c7, #38bdf8, #10b981)"
    else:
        illum_arrow_html = "<span style='color:#f59e0b; font-weight:700;'>📉 Освещённость уменьшается (фаза дистрибуции / фиксация прибыли)</span>"
        bar_gradient = "linear-gradient(90deg, #f59e0b, #38bdf8, #64748b)"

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
<div style="margin-top:16px;">
<div style="display:flex; justify-content:space-between; align-items:center; font-size:0.9em; margin-bottom:6px;">
<span>{illum_arrow_html}</span>
<span style="color:#38bdf8; font-weight:700;">{int(l['illum'])}%</span>
</div>
<div style="background: rgba(255,255,255,0.12); height: 14px; border-radius: 7px; overflow: hidden;">
<div style="background: {bar_gradient}; width: {l['illum']}%; height: 14px; border-radius: 7px; box-shadow: 0 0 15px rgba(56, 189, 248, 0.6);"></div>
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

    # Взаимное положение АК и AmK прямо сейчас + Паривартхана + Karaka Yuddha
    ak_now = df_n.iloc[0]
    amk_now = df_n.iloc[1]
    rel_now = get_mutual_relation(ak_now['Lon'], amk_now['Lon'])
    is_parivartana_now = check_karaka_parivartana(ak_now['Planet'], ak_now['Lon'], amk_now['Planet'], amk_now['Lon'])
    is_yuddha_now, yuddha_diff_now = check_karaka_yuddha(ak_now['Deg'], amk_now['Deg'])

    parivartana_block = ""
    if is_parivartana_now:
        parivartana_block = """<div style="margin-top:10px; padding:10px; background:rgba(16, 185, 129, 0.14); border-left:4px solid #10b981; border-radius:6px;">
<span style="background:#10b981; color:#000; padding:2px 6px; border-radius:4px; font-weight:800; font-size:0.8em;">👑 КАРАКА-ПАРИВАРТХАНА</span>
<div style="font-size:0.9em; color:#f1f5f9; margin-top:4px;">Указывает на период согласованного, безоткатного направленного движения цены без затяжных консолидаций (сила замысла АК поддержана ресурсом AmK).</div>
</div>"""

    yuddha_block = ""
    if is_yuddha_now:
        yuddha_block = f"""<div style="margin-top:10px; padding:10px; background:rgba(239, 68, 68, 0.16); border-left:4px solid #ef4444; border-radius:6px;">
<span style="background:#ef4444; color:#fff; padding:2px 6px; border-radius:4px; font-weight:800; font-size:0.8em;">⚔️ KARAKA YUDDHA (Δ {deg_to_dms(yuddha_diff_now)})</span>
<div style="font-size:0.9em; color:#fca5a5; margin-top:4px;">Пилообразная волатильность с выносом стопов в обе стороны.</div>
</div>"""

    sambandha_html = f"""<div class="custom-metric-box" style="border-left:5px solid #8b5cf6; margin-bottom:20px;">
<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
<div class="widget-title" style="margin:0;">📐 ВЗАИМНАЯ САМБАНДХА (АК ↔ AmK): {rel_now['badge']}</div>
<div style="color:#8b5cf6; font-weight:bold; font-size:1.1em;">{rel_now['title']}</div>
</div>
<div style="font-size:0.95em; color:#cbd5e1; margin-top:8px;"><b>Влияние на Золото (XAUUSD):</b> {rel_now['market']}</div>
{parivartana_block}
{yuddha_block}
</div>"""
    st.markdown(sambandha_html.replace('\n', ''), unsafe_allow_html=True)

    # Брифинг Юли (D1 + D9 за 4 шага -> 3 строки для трейдера)
    rots_for_ai = find_rotations(now_u)
    dyn_now_proxy = classify_rotation_dynamics(ak_now['Planet'], ak_now['Speed'], amk_now['Planet'], amk_now['Speed'])
    brief_now = build_xau_briefing_4steps(df_n, ak_now, amk_now, rel_now, is_parivartana_now, is_yuddha_now, dyn_now_proxy)
    b3 = brief_now['three_lines']
    d9_now = brief_now['d9_res']

    brief_card_html = f"""<div class="custom-metric-box" style="border-left:5px solid #10b981; margin-bottom:14px;">
<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; margin-bottom:8px;">
<div class="widget-title" style="margin:0; color:#10b981 !important;">🧭 XAUUSD БРИФИНГ (D1 + D9 • МЕТОДИКА ЮЛИ)</div>
<span style="color:#94a3b8; font-size:0.85em; font-weight:600;">D9 АК: <b style="color:#38bdf8;">{d9_now['ak_d9'].get('d9_sign','-')}</b> | D9 AmK: <b style="color:#38bdf8;">{d9_now['amk_d9'].get('d9_sign','-')}</b> | D9 Раху: <b style="color:#fca5a5;">{d9_now['rahu_d9'].get('d9_sign','-')}</b> (дисп. {d9_now['rahu_d9_lord']})</span>
</div>
<div style="font-size:0.95em; line-height:1.55; color:#f1f5f9;">
<div><b>1. Режим движения:</b> {b3['regime']}</div>
<div><b>2. Условие входа:</b> {b3['entry']}</div>
<div><b>3. Главная ошибка периода:</b> <span style="color:#fca5a5;">{b3['mistake']}</span></div>
</div>
<div style="margin-top:10px; padding:8px 12px; background:rgba(255,255,255,0.05); border-left:3px solid #f59e0b; border-radius:6px; font-size:0.86em; color:#cbd5e1;">
<b>Практическое правило:</b> {brief_now['practical_rule']}
</div>
</div>"""
    st.markdown(brief_card_html.replace('\n', ''), unsafe_allow_html=True)

    with st.expander("🔍 Разбор 4 шагов брифинга (D1 → D9, связка АК+AmK, узлы D9 и профили планет)"):
        st.markdown(f"""
* **Шаг 1 (Чистота сигнала АК D1 → D9):** {brief_now['step1']}
* **Шаг 2 (Сверка связки АК + AmK):** {brief_now['step2']}
* **Шаг 3 (Скрытые узлы в D9 и диспозитор Раху):** {brief_now['step3']}
* **Шаг 4 (Сводка в 3 строки):** Режим — *{b3['regime']}* | Вход — *{b3['entry']}* | Ошибка — *{b3['mistake']}*
        """)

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

    st.markdown("<br>", unsafe_allow_html=True)

    # Восстановленный отдел Раху (True Node)
    st.subheader("🐉 Раху (True Node)")
    ra_val = df_n[df_n['Planet'] == 'Rahu'].iloc[0]
    wr1, wr2 = st.columns([1, 2])
    with wr1:
        st.markdown(f'<div class="custom-metric-box" style="border-color:#ff4b4b;"><div class="widget-title">ТЕКУЩИЙ РАХУ</div>{format_cell(ra_val)}</div>', unsafe_allow_html=True)
    with wr2:
        st.markdown("""<div class="custom-metric-box" style="border-color:rgba(255,75,75,0.45); line-height:1.6;"><div class="widget-title" style="color:#fca5a5 !important;">ТОЧКА АНОМАЛИЙ И СПЕКУЛЯЦИЙ</div><b>Ингрессии Раху (Фактор золота и спекуляций):</b><br>• Рыбы: до 18.05.2025<br>• <b style='color:#38bdf8;'>Водолей: с 18.05.2025 по 05.12.2026</b><br>• Козерог: с 05.12.2026<br><span style="font-size:0.88em; color:#cbd5e1;">Если Раху выше АК/AmK по обратному градусу — рынок склонен к резким новостным шпилькам и ложным выносам уровней.</span></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.subheader("👑 Основные Караки и Статусы")
    c1, c2 = st.columns(2)
    with c1: st.markdown(f'<div class="custom-metric-box"><div class="widget-title">💎 ATMAKARAKA (АК)</div>{format_cell(df_n.iloc[0])}</div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="custom-metric-box"><div class="widget-title">🥈 AMATYAKARAKA (AmK)</div>{format_cell(df_n.iloc[1])}</div>', unsafe_allow_html=True)

    # Восстановленный блок предыдущей и следующей ротации
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("🔄 Ближайшие смены ротаций")
    rc1, rc2 = st.columns(2)
    now_local = now_u + timedelta(hours=3)
    for r in rots_for_ai:
        is_past = (r['type'] == "Прошлая")
        diff_mins = int(abs((r['dt'] - now_local).total_seconds()) / 60)
        d_h = diff_mins // 60
        d_m = diff_mins % 60
        time_badge = f"{d_h} ч {d_m} мин назад" if is_past else f"через {d_h} ч {d_m} мин"
        
        kin_badge_html = ""
        if not is_past:
            dyn_next = classify_rotation_dynamics(r['ak']['Planet'], r['ak']['Speed'], ak_now['Planet'], ak_now['Speed'])
            kin_badge_html = f"<div style='margin-bottom:10px;'><span style='background:{dyn_next['color']}; color:#fff; padding:2px 7px; border-radius:4px; font-size:0.78em; font-weight:700;'>{dyn_next['badge']}</span> <span style='font-size:0.82em; color:#cbd5e1;'>{dyn_next['title']}</span></div>"

        rot_card = f"""<div class="custom-metric-box">
<div style="display:flex; justify-content:space-between; align-items:center;">
<div class="widget-title" style="margin:0;">{r['type'].upper()} ({r['dt'].strftime('%H:%M')} МСК)</div>
<span style="color:#38bdf8; font-weight:700; font-size:0.9em;">{time_badge}</span>
</div>
<div style="color:#94a3b8; font-weight:bold; margin-top:4px; margin-bottom:10px;">{r['dt'].strftime('%d.%m.%Y')}</div>
{kin_badge_html}
<div style="display:grid; grid-template-columns: 1fr 1fr; gap:15px;">
<div><small style="color:#94a3b8; font-weight:700;">АК</small><br>{format_cell(r['ak'])}</div>
<div><small style="color:#94a3b8; font-weight:700;">AmK</small><br>{format_cell(r['amk'])}</div>
</div>
</div>"""
        with (rc1 if is_past else rc2):
            st.markdown(rot_card.replace('\n', ''), unsafe_allow_html=True)

    st.subheader("📋 Таблица статусов и скоростей планет")
    df_v = df_n.copy()
    df_v['Детализация'] = df_v.apply(format_cell, axis=1)
    st.write(df_v[['Role', 'Planet', 'SpeedLabel', 'Deg', 'Детализация']].to_html(escape=False, index=False).replace('\n', ''), unsafe_allow_html=True)


with t2:
    st.subheader("⚙️ Сетка планирования ротаций и XAUUSD-диагностика")
    cx, cy, cz = st.columns([1, 1, 1.3])
    with cx: ds = st.date_input("Начало", datetime.now()); ts_i = st.time_input("Старт", time(0, 0))
    with cy: de = st.date_input("Конец", datetime.now() + timedelta(days=2)); te_i = st.time_input("Финиш", time(23, 59))
    with cz:
        print_variant = st.selectbox(
            "🖨️ Формат печатной версии (PDF / А4 Альбом)",
            [
                "Вид 1: Рабочие карточки ротаций + 3 строки брифинга (Рекомендуемый)",
                "Вид 2: Укрупнённая сетка ротаций + сквозной брифинг и заметки",
                "Вид 3: Двухстраничный Battle-Plan (сначала торги, в конце приложения)"
            ]
        )
    
    if st.button("🚀 ПОСТРОИТЬ ТАБЛИЦУ РОТАЦИЙ И СГЕНЕРИРОВАТЬ ОТЧЕТ"):
        status_text = st.empty()
        p_bar = st.empty()
        status_text.markdown("⏳ **Синхронизация с эфемеридами, расчет самбандх, кинематики, стационаров и накшатр...**")
        
        s_u = datetime.combine(ds, ts_i) - timedelta(hours=3)
        e_u = datetime.combine(de, te_i) - timedelta(hours=3)
        results = []; curr = s_u; last_p = ""; prev_ak_row = None
        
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
                
                # Анализ самбандхи АК-AmK + Паривартхана + Karaka Yuddha
                rel_info = get_mutual_relation(ak_p['Lon'], amk_p['Lon'])
                is_pari = check_karaka_parivartana(ak_p['Planet'], ak_p['Lon'], amk_p['Planet'], amk_p['Lon'])
                is_yud, yud_diff = check_karaka_yuddha(ak_p['Deg'], amk_p['Deg'])

                # Кинематика смены ротации
                if prev_ak_row is not None:
                    dyn_info = classify_rotation_dynamics(ak_p['Planet'], ak_p['Speed'], prev_ak_row['Planet'], prev_ak_row['Speed'])
                    is_transition = True
                else:
                    dyn_info = classify_rotation_dynamics(ak_p['Planet'], ak_p['Speed'], amk_p['Planet'], amk_p['Speed'])
                    is_transition = False
                
                # Компактный объединенный блок даты и времени
                dt_block = f"""<div style="font-size:0.9em; line-height:1.2; white-space:nowrap;"><b class="dt-date" style="color:#ffffff;">{local_dt.strftime("%d.%m.%Y")}</b><br><span class="dt-day" style="color:#94a3b8; font-size:0.85em;">{days_ru[local_dt.weekday()]}</span> <b class="dt-time" style="color:#38bdf8; font-size:1.05em;">{local_dt.strftime("%H:%M")}</b></div>"""
                
                pari_html = ""
                if is_pari:
                    pari_html = """<div style="margin-top:4px; padding:3px 5px; background:rgba(16,185,129,0.18); border-left:3px solid #10b981; border-radius:3px;"><span style="background:#10b981; color:#000; padding:1px 4px; border-radius:3px; font-weight:800; font-size:0.74em;">👑 ПАРИВАРТХАНА</span><br><span class="vec-desc" style="font-size:0.78em; color:#e2e8f0;">Согласованный безоткатный тренд (замысел АК поддержан ресурсом AmK).</span></div>"""

                yud_html = ""
                if is_yud:
                    yud_html = f"""<div style="margin-top:4px; padding:3px 5px; background:rgba(239,68,68,0.2); border-left:3px solid #ef4444; border-radius:3px;"><span style="background:#ef4444; color:#fff; padding:1px 4px; border-radius:3px; font-weight:800; font-size:0.74em;">⚔️ KARAKA YUDDHA (Δ {deg_to_dms(yud_diff)})</span><br><span class="vec-desc" style="font-size:0.78em; color:#fca5a5;">Пилообразная волатильность с выносом стопов в обе стороны.</span></div>"""

                brief_step = build_xau_briefing_4steps(df_ev, ak_p, amk_p, rel_info, is_pari, is_yud, dyn_info)
                rel_block = f"""<div style="font-size:0.86em; line-height:1.28;"><span style="background:#7c3aed; color:white; padding:2px 5px; border-radius:4px; font-weight:bold; font-size:0.78em;">{rel_info['badge']}</span> <b class="vec-title" style="color:#f1f5f9;">{rel_info['title']}</b><br><span class="vec-desc" style="color:#cbd5e1; font-size:0.82em;">{rel_info['market']}</span>{pari_html}{yud_html}</div>"""
                
                results.append({
                    "⏱️ Дата / Время": dt_block,
                    "🎯 Вектор XAUUSD (АК ↔ AmK)": rel_block,
                    "💎 АК": format_cell(ak_p),
                    "🥈 AmK": format_cell(amk_p),
                    "☀️ Солнце": format_cell(sun),
                    "🌙 Луна": format_cell(moon),
                    "🐉 Раху": format_cell(rahu),
                    "_is_transition": is_transition,
                    "_dyn_info": dyn_info,
                    "_briefing": brief_step,
                    "_dt_str": f"{local_dt.strftime('%d.%m.%Y')} ({days_ru[local_dt.weekday()]}) • {local_dt.strftime('%H:%M')} МСК",
                    "_prev_ak_name": prev_ak_row['Planet'] if prev_ak_row is not None else "",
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
                prev_ak_row = ak_p
            
            curr += timedelta(minutes=step_min)
            current_step += 1
            if current_step % 20 == 0 or current_step == total_steps:
                p_bar.progress(min(current_step / total_steps, 1.0))
                
        status_text.empty()
        p_bar.empty()
        
        nak_timeline = scan_nakshatras_in_range(s_u, e_u)
        stat_timeline = scan_stationarity_in_range(s_u, e_u)
        st.session_state['planner_results'] = results
        st.session_state['nak_timeline'] = nak_timeline
        st.session_state['stat_timeline'] = stat_timeline

        if results:
            screen_rows = ""
            print_v2_rows = ""
            print_v1_cards = ""
            print_v3_cards = ""

            for r in results:
                dyn = r['_dyn_info']
                br = r['_briefing']
                b3 = br['three_lines']
                d9_i = br['d9_res']

                # 1. Экранная таблица (веб-версия)
                if r['_is_transition']:
                    screen_rows += f"""<tr style="background:{dyn['bg_rgba']}; border-left:4px solid {dyn['color']};"><td colspan="7" style="padding:10px; font-size:0.86rem; color:#f8fafc;"><b style="color:{dyn['color']};">{dyn['badge']}</b> | <b>Точка ротации ({r['_prev_ak_name']} ➔ {r['_raw_ak_planet']}):</b> практически всегда происходит кульминация объема: срыв локального диапазона, ложный вынос ликвидности или разворот внутридневного тренда.<br><span style="color:#cbd5e1; font-size:0.82rem;"><b>Механика:</b> {dyn['title']} — {dyn['desc']}</span><br><span style="color:#6ee7b7; font-size:0.82rem;"><b>🧭 Брифинг (D1+D9):</b> <b>Режим:</b> {b3['regime']} | <b>Вход:</b> {b3['entry']} | <b>Ошибка:</b> {b3['mistake']}</span></td></tr>"""
                else:
                    screen_rows += f"""<tr style="background:rgba(56,189,248,0.10); border-left:4px solid #38bdf8;"><td colspan="7" style="padding:8px 10px; font-size:0.84rem; color:#f8fafc;"><b style="color:#38bdf8;">📍 СТАРТОВЫЙ СРЕЗ ПЕРИОДА</b> | {dyn['title']}<br><span style="color:#6ee7b7; font-size:0.82rem;"><b>🧭 Брифинг (D1+D9):</b> <b>Режим:</b> {b3['regime']} | <b>Вход:</b> {b3['entry']} | <b>Ошибка:</b> {b3['mistake']}</span></td></tr>"""

                row_cells = f"""<td class="col-dt" style="width:78px; white-space:nowrap;">{r['⏱️ Дата / Время']}</td><td class="col-vec">{r['🎯 Вектор XAUUSD (АК ↔ AmK)']}</td><td>{r['💎 АК']}</td><td>{r['🥈 AmK']}</td><td>{r['☀️ Солнце']}</td><td>{r['🌙 Луна']}</td><td>{r['🐉 Раху']}</td>"""
                screen_rows += f"""<tr style="border-bottom:1px solid rgba(255,255,255,0.12);">{row_cells}</tr>"""

                # 2. Печать — Вид 2 (Укрупнённая таблица + сквозной брифинг Юли + заметки)
                if r['_is_transition']:
                    print_v2_rows += f"""<tr style="background:{dyn['print_bg']}; border-left:4px solid {dyn['print_color']};"><td colspan="7"><b style="color:{dyn['print_color']};">{dyn['badge']}</b> | <b>Точка ротации ({r['_prev_ak_name']} ➔ {r['_raw_ak_planet']}):</b> кульминация объема, срыв диапазона, ложный вынос ликвидности или разворот тренда. <b>Механика:</b> {dyn['title']}</td></tr>"""
                else:
                    print_v2_rows += f"""<tr style="background:#f0f9ff; border-left:4px solid #0369a1;"><td colspan="7"><b style="color:#0369a1;">📍 СТАРТОВЫЙ СРЕЗ ПЕРИОДА</b> | {dyn['title']}</td></tr>"""
                print_v2_rows += f"""<tr>{row_cells}</tr>"""
                print_v2_rows += f"""<tr style="background:#f8fafc;"><td colspan="7"><b>🧭 Брифинг (D1+D9):</b> <b>Режим:</b> {b3['regime']} &nbsp;|&nbsp; <b>Вход:</b> {b3['entry']} &nbsp;|&nbsp; <b>Ошибка:</b> {b3['mistake']} &nbsp;|&nbsp; <b>D9 Раху:</b> {d9_i['rahu_d9'].get('d9_sign','-')} (дисп. {d9_i['rahu_d9_lord']})</td></tr>"""
                print_v2_rows += """<tr><td colspan="7" style="height:42px; border-bottom:1.5px dashed #475569; vertical-align:bottom;">✍️ Заметки / Уровни XAUUSD:</td></tr>"""

                # 3. Печать — Вид 1 (Рабочие карточки ротаций + 3 строки брифинга)
                rot_label = f"{dyn['badge']} ({r['_prev_ak_name']} ➔ {r['_raw_ak_planet']})" if r['_is_transition'] else "📍 СТАРТОВЫЙ СРЕЗ ПЕРИОДА"
                print_v1_cards += f"""
                <div class="v1-card">
                    <div class="v1-top">
                        <span>{r['_dt_str']} &nbsp;|&nbsp; {rot_label}</span>
                        <span>D9 АК: {d9_i['ak_d9'].get('d9_sign','-')} • D9 AmK: {d9_i['amk_d9'].get('d9_sign','-')} • D9 Раху: {d9_i['rahu_d9'].get('d9_sign','-')} (дисп. {d9_i['rahu_d9_lord']})</span>
                    </div>
                    <div class="v1-grid">
                        <div class="v1-left">
                            <div style="margin-bottom:5px;">{r['🎯 Вектор XAUUSD (АК ↔ AmK)']}</div>
                            <div style="display:grid; grid-template-columns:1fr 1fr; gap:6px; margin-top:4px;">
                                <div><b>АК:</b> {r['💎 АК']}</div>
                                <div><b>AmK:</b> {r['🥈 AmK']}</div>
                            </div>
                            <div style="margin-top:4px;"><b>Раху:</b> {r['🐉 Раху']}</div>
                        </div>
                        <div class="v1-right">
                            <div class="b-line"><b>1. Режим:</b> {b3['regime']}</div>
                            <div class="b-line"><b>2. Вход:</b> {b3['entry']}</div>
                            <div class="b-line"><b>3. Ошибка:</b> {b3['mistake']}</div>
                            <div class="r-box"><b>Правило:</b> {br['practical_rule']}</div>
                        </div>
                    </div>
                    <div class="note-box">✍️ Уровни XAUUSD / сессии / ручные пометки:</div>
                </div>"""

                # 4. Печать — Вид 3 (Двухстраничный Battle-Plan: крупные листы для торгов + приложения с новой страницы)
                print_v3_cards += f"""
                <div class="v3-card">
                    <div class="v3-title">{r['_dt_str']} &nbsp;|&nbsp; {rot_label} &nbsp;|&nbsp; АК: {r['_raw_ak_planet']} → AmK: {r['_raw_amk_planet']} • D9 Раху: {d9_i['rahu_d9'].get('d9_sign','-')} (дисп. {d9_i['rahu_d9_lord']})</div>
                    <div class="v3-3lines">
                        <div><b>1. Режим движения:</b> {b3['regime']}</div>
                        <div><b>2. Условие входа:</b> {b3['entry']}</div>
                        <div><b>3. Главная ошибка периода:</b> {b3['mistake']}</div>
                        <div style="margin-top:4px;"><b>Практическое правило:</b> {br['practical_rule']}</div>
                    </div>
                    <div class="v3-handwrite">✍️ Уровни XAUUSD / сессии / ручные пометки:</div>
                </div>"""

            table_header = """<thead><tr><th style="width:78px;">⏱️ Дата / Время</th><th>🎯 Вектор XAUUSD (АК ↔ AmK)</th><th>💎 АК</th><th>🥈 AmK</th><th>☀️ Солнце</th><th>🌙 Луна</th><th>🐉 Раху</th></tr></thead>"""
            screen_table_html = f"""<table style="width:100%; border-collapse:collapse; background:rgba(15,23,42,0.45); backdrop-filter:blur(10px);">{table_header}<tbody>{screen_rows}</tbody></table>"""
            print_v2_table_html = f"""<table>{table_header}<tbody>{print_v2_rows}</tbody></table>"""

            # Таблица стационарных планет в конце печатного отчёта
            stat_rows_html = ""
            if stat_timeline:
                for st_item in stat_timeline:
                    stat_rows_html += f"""<tr><td><b>{st_item['planet']}</b></td><td style="color:#92400e; font-weight:700;">{st_item['direction']}</td><td style="font-weight:700; color:#0369a1;">{st_item['start_local'].strftime('%d.%m.%Y %H:%M')}</td><td style="font-weight:700; color:#0369a1;">{st_item['end_local'].strftime('%d.%m.%Y %H:%M')}</td><td><b>{st_item['duration']}</b></td><td style="color:#991b1b; font-weight:600;">{st_item['comment']} (использовать рядом с сильным уровнем после слома микроструктуры)</td></tr>"""
            else:
                stat_rows_html = """<tr><td colspan="6" style="text-align:center; color:#475569;">В выбранном диапазоне стационарных точек планет не зафиксировано.</td></tr>"""

            nak_rows_html = ""
            for item in nak_timeline:
                nak_rows_html += f"""<tr><td style="font-weight:bold; color:#0369a1;">{item['dt'].strftime('%d.%m.%Y %H:%M')}</td><td><b>{item['nakshatra']}</b></td><td>{item['lord']}</td><td style="color:#92400e; font-weight:600;">{item['profile']['type']}</td><td>{item['profile']['behavior']}</td></tr>"""
                
            guide_rel_rows_html = ""
            for k, v in MUTUAL_RELATIONS_GUIDE.items():
                guide_rel_rows_html += f"""<tr><td><b>{v['title']}</b></td><td style="font-weight:600; color:#3730a3;">{v['badge']}</td><td>{v['market']}</td></tr>"""

            planets_yulia_rows_html = ""
            for p_key, p_val in PLANET_XAU_PROFILES.items():
                planets_yulia_rows_html += f"""<tr><td><b>{p_val['ru_name']}</b></td><td>{p_val['function']}</td><td>{p_val['candles_liq']}</td><td>{p_val['d9_weakness']}</td></tr>"""

            appendices_html = f"""
                <div class="section-break"></div>
                <h3>⏸️ График стационарности планет за период</h3>
                <table>
                    <thead>
                        <tr>
                            <th style="width:16%;">Планета</th>
                            <th style="width:18%;">Вектор разворота</th>
                            <th style="width:15%;">Начало (МСК)</th>
                            <th style="width:15%;">Окончание (МСК)</th>
                            <th style="width:12%;">Длительность</th>
                            <th style="width:24%;">Торговый комментарий</th>
                        </tr>
                    </thead>
                    <tbody>{stat_rows_html}</tbody>
                </table>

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

                <h3>🪐 Функциональный слой планет Юли (XAUUSD) и слабость в D9</h3>
                <table>
                    <thead>
                        <tr>
                            <th style="width:15%;">Планета / Узел</th>
                            <th style="width:28%;">Рыночный профиль на XAUUSD</th>
                            <th style="width:27%;">Характер свечей и ликвидности</th>
                            <th style="width:30%;">Эффект слабости / поражения в D9</th>
                        </tr>
                    </thead>
                    <tbody>{planets_yulia_rows_html}</tbody>
                </table>

                <h3>📚 Справочник взаимных аспектов (Самбандха) и кинематики встреч</h3>
                <table>
                    <thead>
                        <tr>
                            <th style="width:20%;">Позиция / Сценарий</th>
                            <th style="width:25%;">Классификация</th>
                            <th style="width:55%;">Поведение ликвидности, характер XAUUSD и практические правила</th>
                        </tr>
                    </thead>
                    <tbody>
                        {guide_rel_rows_html}
                        <tr><td><b>Лобовое схождение</b></td><td style="font-weight:600; color:#991b1b;">⚡ ТАРАН / СКВИЗ</td><td>Встречное движение (+V и -V или Vсближ ≥ 0.50°/сут). <b>Правило:</b> не входить по рынку на 1-й свече пробоя; ждать закрытия H1 и реакции на снятие ликвидности.</td></tr>
                        <tr><td><b>Сдача статуса</b></td><td style="font-weight:600; color:#92400e;">🥀 СДАЧА / ИСТОЩЕНИЕ</td><td>Ретро-лидер (-V) падает сквозь медленную/стационарную планету. <b>Правило:</b> не ждать тренда «по инерции», фиксировать прибыль ближе к целям, работать от границ диапазона.</td></tr>
                        <tr><td><b>Директный перехват</b></td><td style="font-weight:600; color:#065f46;">🚀 ИСТИННЫЙ ИМПУЛЬС</td><td>Классический прямой обгон (+V). <b>Правило:</b> работать по подтверждённому импульсу с опорой на структуру сессии.</td></tr>
                    </tbody>
                </table>
            """

            if print_variant.startswith("Вид 1"):
                main_print_body = f"""
                    <h2>📊 XAUUSD BATTLE-PLAN — ВИД 1 (КАРТОЧКИ РОТАЦИЙ + 3 СТРОКИ БРИФИНГА ЮЛИ)</h2>
                    <div style="margin-bottom:10px; color:#1e293b; font-weight:700; font-size:11pt;">Диапазон: {ds.strftime('%d.%m.%Y')} — {de.strftime('%d.%m.%Y')}</div>
                    {print_v1_cards}
                    {appendices_html}
                """
            elif print_variant.startswith("Вид 2"):
                main_print_body = f"""
                    <h2>📊 XAUUSD BATTLE-PLAN — ВИД 2 (УКРУПНЁННАЯ ТАБЛИЦА + БРИФИНГ ЮЛИ)</h2>
                    <div style="margin-bottom:10px; color:#1e293b; font-weight:700; font-size:11pt;">Диапазон: {ds.strftime('%d.%m.%Y')} — {de.strftime('%d.%m.%Y')}</div>
                    {print_v2_table_html}
                    {appendices_html}
                """
            else:
                main_print_body = f"""
                    <h2>📊 XAUUSD BATTLE-PLAN — ВИД 3 (РАБОЧИЕ ЛИСТЫ ДЛЯ ТОРГОВ + ПРИЛОЖЕНИЯ В КОНЦЕ)</h2>
                    <div style="margin-bottom:10px; color:#1e293b; font-weight:700; font-size:11pt;">Диапазон: {ds.strftime('%d.%m.%Y')} — {de.strftime('%d.%m.%Y')}</div>
                    {print_v3_cards}
                    {appendices_html}
                """

            print_all_html = f"""
            <script>
            function printFullReport() {{
                const win = window.open('', '_blank');
                win.document.write(`<html><head><title>XAUUSD Battle-Plan (Печать / PDF)</title>
                <style>
                    @page {{ size: A4 landscape; margin: 8mm; }}
                    * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
                    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif; padding: 6px; color: #0f172a; background: #ffffff; font-size: 11pt; line-height: 1.35; }}
                    h2 {{ color: #0f172a; font-size: 15pt; margin: 0 0 6px 0; border-bottom: 2px solid #0f172a; padding-bottom: 4px; text-transform: uppercase; }}
                    h3 {{ color: #0369a1; font-size: 13pt; margin-top: 14px; margin-bottom: 6px; text-transform: uppercase; }}
                    table {{ border-collapse: collapse; width: 100%; margin-bottom: 16px; page-break-inside: auto; }}
                    th, td {{ border: 1px solid #475569; padding: 6px 7px; text-align: left; vertical-align: top; color: #0f172a !important; font-size: 10.5pt !important; }}
                    th {{ background-color: #e2e8f0 !important; color: #0f172a !important; font-size: 11pt !important; font-weight: 800; }}
                    tr {{ page-break-inside: avoid; }}
                    td div, td p {{ color: #0f172a !important; font-size: 10.5pt !important; line-height: 1.3 !important; }}
                    td b {{ color: #000000 !important; }}
                    td .dt-date {{ color: #000000 !important; font-size: 11pt !important; }}
                    td .dt-day {{ color: #334155 !important; font-weight: 600 !important; }}
                    td .dt-time {{ color: #0369a1 !important; font-size: 11.5pt !important; }}
                    td .cell-nak {{ color: #0369a1 !important; font-weight: 800 !important; }}
                    td .cell-sym {{ color: #334155 !important; font-size: 9.5pt !important; }}
                    td .cell-pada {{ color: #1e293b !important; font-weight: 600 !important; font-size: 9.5pt !important; }}
                    td .cell-sub-warn {{ color: #991b1b !important; font-weight: 700 !important; }}
                    td .vec-title {{ color: #000000 !important; font-weight: 800 !important; }}
                    td .vec-desc {{ color: #1e293b !important; font-weight: 500 !important; }}
                    span[style*="background"] {{ color: #ffffff !important; padding: 2px 5px !important; font-size: 9pt !important; border-radius: 3px; }}
                    span[style*="background:#f59e0b"], span[style*="background:#10b981"] {{ color: #000000 !important; }}

                    /* Вид 1 — Карточки */
                    .v1-card {{ border: 1.5px solid #334155; border-radius: 6px; margin-bottom: 10px; break-inside: avoid; }}
                    .v1-top {{ background: #f1f5f9; padding: 7px 10px; border-bottom: 1px solid #cbd5e1; display: flex; justify-content: space-between; font-size: 11.5pt; font-weight: 700; flex-wrap: wrap; }}
                    .v1-grid {{ display: grid; grid-template-columns: 1.15fr 1fr; }}
                    .v1-left {{ padding: 8px 10px; border-right: 1px solid #cbd5e1; font-size: 10.5pt; }}
                    .v1-left div {{ color: #0f172a !important; font-size: 10.5pt !important; }}
                    .v1-right {{ padding: 8px 10px; background: #fafafa; font-size: 11pt; }}
                    .b-line {{ margin-bottom: 4px; color: #0f172a !important; }}
                    .r-box {{ margin-top: 6px; padding: 5px 8px; border-left: 3px solid #0f172a; background: #fff; font-size: 10.5pt; color: #0f172a !important; }}
                    .note-box {{ padding: 7px 10px; border-top: 1px dashed #64748b; min-height: 40px; font-size: 10.5pt; color: #334155; }}

                    /* Вид 3 — Battle-Plan */
                    .v3-card {{ border: 1.5px solid #0f172a; border-radius: 6px; padding: 10px 12px; margin-bottom: 12px; break-inside: avoid; }}
                    .v3-title {{ font-size: 12pt; font-weight: 700; margin-bottom: 6px; color: #0f172a; }}
                    .v3-3lines {{ background: #f8fafc; border: 1px solid #cbd5e1; padding: 8px 10px; font-size: 11.5pt; color: #0f172a; }}
                    .v3-handwrite {{ border: 1.5px dashed #475569; height: 54px; padding: 6px 8px; color: #334155; font-size: 11pt; margin-top: 6px; }}

                    .section-break {{ page-break-before: always; }}
                </style>
                </head><body>
                    {main_print_body}
                </body></html>`);
                win.document.close();
                setTimeout(() => {{ win.print(); }}, 600);
            }}
            </script>
            <button onclick="printFullReport()" style="width:100%; padding:14px; background:#0284c7; color:white; border:none; border-radius:8px; cursor:pointer; font-weight:bold; font-size:15px; box-shadow:0 4px 10px rgba(0,0,0,0.2); margin-bottom:15px;">🖨️ ПЕЧАТЬ / СОХРАНИТЬ В PDF ({print_variant.split(':')[0].upper()})</button>
            """
            components.html(print_all_html, height=65)
            st.write(screen_table_html, unsafe_allow_html=True)
            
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