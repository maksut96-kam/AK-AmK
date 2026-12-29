import swisseph as swe
import streamlit as st
from skyfield.api import load
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit.components.v1 as components
import math
import base64
import os
import json
import html as _html
import urllib.request
import urllib.parse
import google.generativeai as genai

PROFILES_DB_PATH = "trader_profiles.json"
TRANSITS_HISTORY_PATH = "trader_transits_history.json"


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

try:
    GOOGLE_API_KEY = st.secrets.get("GOOGLE_API_KEY", "")
except Exception:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")


@st.cache_resource
def _load_video_b64(video_path="space_background.mp4"):
    with open(video_path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def add_video_background(video_path="space_background.mp4"):
    try:
        b64_video = _load_video_b64(video_path)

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

            /* Основной текст (исключаем иконки Streamlit Material Symbols, чтобы не вылезал текст arrow) */
            div, p, small, span:not([data-testid="stIconMaterial"]):not([translate="no"]):not([class*="material"]) {{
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
            
            .stButton > button, [data-testid="stFormSubmitButton"] > button {{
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
            .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {{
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
    try:
        ts = load.timescale()
        eph = load('de421.bsp')
        return ts, eph, True, ""
    except Exception as e:
        return None, None, False, str(e)


ts, eph, ENGINE_READY, ENGINE_ERR = init_engine()
if not ENGINE_READY:
    st.error(f"⚠️ Ошибка загрузки эфемерид de421.bsp: {ENGINE_ERR}")
    st.stop()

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

    step1 = (
        f"АК {ak_prof.get('ru_name', ak_row['Planet'])} в {nak_ak} (пада {pada_ak}) → "
        f"в D9 знак {d9_res['ak_d9'].get('d9_sign', '-')} (диспозитор в D9: {d9_res['ak_d9'].get('d9_lord', '-')}). "
        f"Функция: {ak_prof.get('function', '')}"
    )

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
    total_min = int(round(decimal_deg * 60))
    d, m = divmod(total_min, 60)
    return f"{d}° {m:02d}'"


def deg_to_dms_full(decimal_deg):
    d = int(decimal_deg)
    rem = (decimal_deg - d) * 60
    m = int(rem)
    s = int(round((rem - m) * 60))
    if s == 60:
        m += 1
        s = 0
    if m == 60:
        d += 1
        m = 0
    return f"{d}° {m:02d}' {s:02d}\""


def check_gandanta(lon):
    deg_in_sign = lon % 30
    sign_idx = int(lon / 30) % 12
    if sign_idx in [3, 7, 11] and deg_in_sign >= (26 + 40 / 60.0):
        return True
    return False


def check_karaka_parivartana(ak_planet, ak_lon, amk_planet, amk_lon):
    if ak_planet not in SIGN_RULERS or amk_planet not in SIGN_RULERS:
        return False
    sign_ak = int(ak_lon / 30) % 12
    sign_amk = int(amk_lon / 30) % 12
    return (sign_ak in SIGN_RULERS[amk_planet]) and (sign_amk in SIGN_RULERS[ak_planet])


def check_karaka_yuddha(ak_deg, amk_deg, orb_deg=5.0 / 60.0):
    diff = abs(ak_deg - amk_deg)
    return (diff <= orb_deg), diff


def classify_rotation_dynamics(planet_new, speed_new, planet_old, speed_old, code_new="D", code_old="D"):
    p_ru = {
        "Sun": "Солнце", "Moon": "Луна", "Mars": "Марс", "Mercury": "Меркурий",
        "Jupiter": "Юпитер", "Venus": "Венера", "Saturn": "Сатурн", "Rahu": "Раху"
    }
    p_new_ru = p_ru.get(planet_new, planet_new)
    p_old_ru = p_ru.get(planet_old, planet_old)
    is_stat = (code_new in ("SR", "SD")) or (code_old in ("SR", "SD"))
    is_head_on_retro = (speed_new > 0 and speed_old < 0) or (speed_new < 0 and speed_old > 0)

    if is_stat:
        return {
            "code": "STATIONARY",
            "badge": "⏸️ РОТАЦИЯ В СТАЦИОНАРЕ",
            "color": "#f59e0b",
            "print_color": "#92400e",
            "bg_rgba": "rgba(245, 158, 11, 0.14)",
            "print_bg": "#fffbeb",
            "title": f"{p_old_ru} ({speed_old:+.2f}°/сут) ➔ {p_new_ru} ({speed_new:+.2f}°/сут) — участие стационарной планеты",
            "desc": "Одна из карак в момент смены лидера находится в точке остановки скорости."
        }
    elif is_head_on_retro:
        return {
            "code": "HEAD_ON_RETRO",
            "badge": "⚠️ ВСТРЕЧНЫЙ РЕТРО-ПЕРЕХВАТ",
            "color": "#ef4444",
            "print_color": "#991b1b",
            "bg_rgba": "rgba(239, 68, 68, 0.14)",
            "print_bg": "#fef2f2",
            "title": f"{p_old_ru} ({speed_old:+.2f}°/сут) ➔ {p_new_ru} ({speed_new:+.2f}°/сут) — встречное движение (директ ↔ ретро)",
            "desc": "Редкая встречная передача статуса между директной и ретроградной планетами."
        }
    else:
        return {
            "code": "NORMAL",
            "badge": "🔄 СМЕНА ЛИДЕРА (АК)",
            "color": "#38bdf8",
            "print_color": "#0369a1",
            "bg_rgba": "rgba(56, 189, 248, 0.10)",
            "print_bg": "#f0f9ff",
            "title": f"{p_old_ru} ({speed_old:+.2f}°/сут) ➔ {p_new_ru} ({speed_new:+.2f}°/сут)",
            "desc": ""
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
    sign_a = int(lon_a / 30) % 12
    sign_b = int(lon_b / 30) % 12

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
    df['Role'] = (roles + ['-'] * 5)[:len(df)]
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


def format_cell(row, stat_windows=None):
    lon = row.get('Lon', 0)
    s_idx = int(lon / 30) % 12
    n_deg = 360 / 27
    n_idx = int(lon / n_deg) % 27
    p_deg = n_deg / 4
    pada = int((lon % n_deg) / p_deg) + 1
    nav_idx = int((lon * 9) / 30) % 12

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
        if inv_m == 60:
            inv_d += 1
            inv_m = 0
        deg_str = f"{inv_d}° {inv_m:02d}'"

        norm_d = int(deg_in_sign)
        norm_m = int(round((deg_in_sign - norm_d) * 60))
        if norm_m == 60:
            norm_d += 1
            norm_m = 0
        extra_str = f" <br><span class='cell-sub-warn' style='color:#fca5a5; font-size:0.85em;'>(Прямые: {norm_d}°{norm_m:02d}')</span>"
    else:
        deg_str = deg_to_dms(deg_in_sign)

    stat_dur_badge = ""
    if row.get('SpeedCode') in ["SR", "SD"] and stat_windows:
        for w in stat_windows:
            if row.get('Planet', '') in w.get('planet', ''):
                stat_dur_badge = (
                    f"<br><span class='cell-stat' style='color:#fbbf24; font-size:0.82em; font-weight:700;'>"
                    f"⏸️ СТАЦИОНАР | {w['duration']} — возможен абсолютный экстремум (хай/лоу недели) по золоту"
                    f"</span>"
                )
                break

    return f"""<div style='font-size:1.12em; line-height:1.35; {bg_style}'><b>{P_ICONS.get(row['Planet'], row['Planet'])}</b> {speed_badge} | {Z_ICONS[ZODIAC_SIGNS[s_idx]]} {deg_str}{role_mark}{gandanta_mark}{extra_str}{stat_dur_badge}<br><span class='cell-nak' style='color:#38bdf8; font-weight:700; font-size:1.02em;'>{NAKSHATRAS[n_idx]}</span> ({NAK_LORDS[n_idx]})<br><span class='cell-sym' style='font-size:0.82em; color:#94a3b8;'>{NAK_TEXT_SYMBOLS[n_idx]}</span><br><span class='cell-pada' style='color:#64748b; font-size:0.82em; font-weight:600;'>Пада {pada} | D9: <b class='cell-d9' style='color:#e2e8f0;'>{Z_ICONS[ZODIAC_SIGNS[nav_idx]]}</b> ({PADA_LORDS_MAP[nav_idx]})</span></div>"""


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
                    if abs((get_diff(precise_t) - target + 180) % 360 - 180) < 0.1:
                        return precise_t.utc_datetime()
        return curr

    f_dt = find_nearest(180)
    n_dt = find_nearest(0)
    now_diff = get_diff(t_now)
    ayan = get_dynamic_ayanamsa(t_now)
    illum_now = (1 - math.cos(math.radians(now_diff))) / 2 * 100
    t_next_h = ts.utc(t_now.utc_datetime() + timedelta(hours=1))
    illum_next = (1 - math.cos(math.radians(get_diff(t_next_h)))) / 2 * 100
    is_waxing = illum_next >= illum_now

    m_lon = (earth.at(t_now).observe(eph['moon']).ecliptic_latlon()[1].degrees - ayan) % 360
    nak_name = NAKSHATRAS[int(m_lon / (360 / 27)) % 27]
    return {
        "tithi": math.ceil(now_diff / 12) or 1,
        "phase_icon": ["🌑", "🌒", "🌓", "🌔", "🌕", "🌖", "🌗", "🌘"][int(((now_diff + 22.5) % 360) / 45)],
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
    df_now = get_planet_data(t_start)
    current_pair = f"{df_now.iloc[0]['Planet']}-{df_now.iloc[1]['Planet']}"

    for i in range(1, 20160, 3):
        t_check_dt = start_dt - timedelta(minutes=i)
        df_p = get_planet_data(ts.utc(t_check_dt.year, t_check_dt.month, t_check_dt.day, t_check_dt.hour, t_check_dt.minute))
        if f"{df_p.iloc[0]['Planet']}-{df_p.iloc[1]['Planet']}" != current_pair:
            events.append({"type": "Прошлая", "dt": t_check_dt + timedelta(hours=3), "ak": df_p.iloc[0], "amk": df_p.iloc[1]})
            break

    for i in range(1, 20160, 3):
        t_check_dt = start_dt + timedelta(minutes=i)
        df_f = get_planet_data(ts.utc(t_check_dt.year, t_check_dt.month, t_check_dt.day, t_check_dt.hour, t_check_dt.minute))
        if f"{df_f.iloc[0]['Planet']}-{df_f.iloc[1]['Planet']}" != current_pair:
            events.append({"type": "Следующая", "dt": t_check_dt + timedelta(hours=3), "ak": df_f.iloc[0], "amk": df_f.iloc[1]})
            break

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
        v_before = None
        prev_dt = search_start

        curr = search_start
        while curr <= search_end:
            t_ev = ts.utc(curr.year, curr.month, curr.day, curr.hour, curr.minute)
            pos, _ = swe.calc_ut(t_ev.ut1, obj_id, flags)
            spd = pos[3]

            if abs(spd) <= th and not in_stat:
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
                    if v_before is not None and v_before > 0 and exit_spd < 0:
                        turn_dir = "D ➔ R (Разворот в ретро)"
                    elif v_before is not None and v_before < 0 and exit_spd > 0:
                        turn_dir = "R ➔ D (Выход в директ)"
                    else:
                        turn_dir = "Остановка вектора"

                    dur_hours = (st_end - st_start).total_seconds() / 3600.0
                    dur_str = f"~{dur_hours:.1f} ч ({dur_hours / 24:.1f} дн)" if dur_hours >= 48 else f"~{dur_hours:.1f} ч"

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
                s_idx = int(lon / 30) % 12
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

# --- МОДУЛЬ ПРОФИЛЕЙ ТРЕЙДЕРОВ И ТРАНЗИТОВ (ДЖЙОТИШ / ЛАХИРИ) ---
SIGNS_RU = [
    "Овен", "Телец", "Близнецы", "Рак", "Лев", "Дева",
    "Весы", "Скорпион", "Стрелец", "Козерог", "Водолей", "Рыбы"
]

NAKSHATRAS_RU = [
    "Ашвини", "Бхарани", "Криттика", "Рохини", "Мригашира", "Ардра",
    "Пунарвасу", "Пушья", "Ашлеша", "Магха", "Пурва Пхалгуни", "Уттара Пхалгуни",
    "Хаста", "Читра", "Свати", "Вишакха", "Анурадха", "Джьештха",
    "Мула", "Пурва Ашадха", "Уттара Ашадха", "Шравана", "Дхаништха", "Шатабхиша",
    "Пурва Бхадрапада", "Уттара Бхадрапада", "Ревати"
]

PLANET_NAMES_RU = {
    "Sun": "Солнце",
    "Moon": "Луна",
    "Mars": "Марс",
    "Mercury": "Меркурий",
    "Jupiter": "Юпитер",
    "Venus": "Венера",
    "Saturn": "Сатурн",
    "Rahu": "Раху",
    "Ketu": "Кету",
    "Lagna": "Лагна (Асц)"
}


def _load_json_list(path):
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_json_list(path, items):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


COMMON_TIMEZONES = [
    "Europe/Moscow",
    "Europe/Kaliningrad",
    "Europe/Samara",
    "Asia/Yekaterinburg",
    "Asia/Omsk",
    "Asia/Novosibirsk",
    "Asia/Krasnoyarsk",
    "Asia/Irkutsk",
    "Asia/Vladivostok",
    "Europe/Minsk",
    "Europe/Kyiv",
    "Asia/Almaty",
    "Asia/Tashkent",
    "Europe/Berlin",
    "Europe/London",
    "Asia/Dubai",
    "America/New_York",
    "Вручную (UTC±)"
]


@st.cache_data(ttl=86400, show_spinner=False)
def geocode_city_open_meteo(query_text):
    """Ищет город через Open-Meteo Geocoding API и возвращает список совпадений (координаты + IANA-таймзона)."""
    clean_q = query_text.strip()
    if clean_q.lower().startswith("г."):
        clean_q = clean_q[2:].strip()
    if not clean_q:
        return [], "Введи название города."

    last_err = ""
    for lang in ("ru", "en"):
        try:
            url = (
                "https://geocoding-api.open-meteo.com/v1/search?"
                f"name={urllib.parse.quote(clean_q)}&count=10&language={lang}&format=json"
            )
            req = urllib.request.Request(url, headers={"User-Agent": "JAAC-Center/1.0"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            results = data.get("results") or []
            if results:
                candidates = []
                for item in results:
                    label_parts = []
                    for f in (item.get("name"), item.get("admin1"), item.get("country")):
                        if f and f not in label_parts:
                            label_parts.append(f)

                    disp_parts = []
                    for f in (item.get("name"), item.get("admin2"), item.get("admin1"), item.get("country")):
                        if f and f not in disp_parts:
                            disp_parts.append(f)

                    tz_val = item.get("timezone") or ""
                    if tz_val:
                        try:
                            ZoneInfo(tz_val)
                        except Exception:
                            tz_val = ""

                    lat_v = float(item["latitude"])
                    lon_v = float(item["longitude"])
                    label_str = ", ".join(label_parts) if label_parts else clean_q
                    disp_str = (
                        f"{', '.join(disp_parts) if disp_parts else label_str} "
                        f"({lat_v:.2f}, {lon_v:.2f} • {tz_val or 'UTC вручную'})"
                    )
                    candidates.append({
                        "label": label_str,
                        "display": disp_str,
                        "lat": lat_v,
                        "lon": lon_v,
                        "tz_name": tz_val
                    })
                return candidates, ""
        except Exception as exc:
            last_err = f"Сервис геокодинга временно недоступен ({exc}). Введите координаты вручную."

    if last_err:
        return [], last_err
    return [], f"Город «{clean_q}» не найден. Уточните написание или введите координаты вручную."


def _apply_geo_candidate(cand):
    """Подставляет координаты и IANA-таймзону выбранного города в поля формы профиля."""
    st.session_state["tr_p_city"] = cand["label"]
    st.session_state["tr_p_lat"] = round(float(cand["lat"]), 4)
    st.session_state["tr_p_lon"] = round(float(cand["lon"]), 4)
    if cand.get("tz_name"):
        st.session_state["tr_p_tz_name"] = cand["tz_name"]
    st.session_state["tr_geo_status"] = (
        f"✅ Выбран город: **{cand['label']}** — "
        f"Lat `{cand['lat']:.4f}`, Lon `{cand['lon']:.4f}`, пояс `{cand['tz_name'] or 'вручную'}`"
    )


def _on_geo_candidate_change():
    """Обновляет поля формы при выборе другого города в выпадающем списке совпадений."""
    cands = st.session_state.get("tr_geo_candidates") or []
    idx = st.session_state.get("tr_geo_sel_idx", 0)
    if 0 <= idx < len(cands):
        _apply_geo_candidate(cands[idx])


def _resolve_tz_offset(date_str, time_str, tz_name, fallback_offset=3.0):
    """Определяет точное историческое смещение от UTC (в часах) на дату/время через IANA zoneinfo."""
    if tz_name and tz_name != "Вручную (UTC±)":
        try:
            dt_naive = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            offset = dt_naive.replace(tzinfo=ZoneInfo(tz_name)).utcoffset()
            if offset is not None:
                return offset.total_seconds() / 3600.0
        except Exception:
            pass
    return float(fallback_offset)


def _load_all_profiles():
    """Объединяет постоянные профили из st.secrets и локальные профили из JSON."""
    combined = []
    seen = {}

    try:
        secret_items = st.secrets.get("trader_profiles", [])
    except Exception:
        secret_items = []

    for item in secret_items:
        try:
            prof = calculate_jyotish_natal(
                name=str(item.get("name", "")).strip(),
                birth_date_str=str(item.get("birth_date", "1985-04-16")).strip(),
                birth_time_str=str(item.get("birth_time", "12:00")).strip(),
                tz_offset=float(item.get("tz_offset", 3.0)),
                lat=float(item.get("lat", 55.7558)),
                lon_geo=float(item.get("lon_geo", 37.6173)),
                city_label=str(item.get("city_label", "")).strip(),
                tz_name=str(item.get("tz_name", "Europe/Moscow")).strip()
            )
            prof["from_secrets"] = True
            seen[prof["name"].lower()] = len(combined)
            combined.append(prof)
        except Exception:
            continue

    for lp in _load_json_list(PROFILES_DB_PATH):
        key = str(lp.get("name", "")).strip().lower()
        if not key:
            continue
        lp["from_secrets"] = False
        if key in seen:
            combined[seen[key]] = lp
        else:
            seen[key] = len(combined)
            combined.append(lp)

    return combined


def _deg_to_dms_str(deg_in_sign):
    d = int(deg_in_sign)
    m_full = (deg_in_sign - d) * 60.0
    m = int(m_full)
    s = int(round((m_full - m) * 60.0))
    if s == 60:
        s = 0
        m += 1
    if m == 60:
        m = 0
        d += 1
    return f"{d:02d}°{m:02d}'{s:02d}\""


def _get_nakshatra_pada(sid_lon):
    lon = sid_lon % 360.0
    nak_len = 360.0 / 27.0
    pada_len = nak_len / 4.0
    nak_idx = int(lon // nak_len)
    pada = int((lon % nak_len) // pada_len) + 1
    return NAKSHATRAS_RU[nak_idx], pada


def calculate_jyotish_natal(name, birth_date_str, birth_time_str, tz_offset, lat, lon_geo, city_label="", tz_name=""):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED

    actual_tz_offset = _resolve_tz_offset(birth_date_str, birth_time_str, tz_name, tz_offset)
    y, m, d = map(int, birth_date_str.split("-"))
    hh, mm = map(int, birth_time_str.split(":"))
    utc_hour = (hh + mm / 60.0) - float(actual_tz_offset)
    t_ut = swe.julday(y, m, d, utc_hour)

    # Расчёт Лагны (сидерический Асцендент)
    cusps, ascmc = swe.houses_ex(t_ut, float(lat), float(lon_geo), b'P', flags)
    lagna_lon = ascmc[0] % 360.0
    lagna_sign_idx = int(lagna_lon // 30)
    lagna_deg = lagna_lon % 30.0
    lagna_nak, lagna_pada = _get_nakshatra_pada(lagna_lon)

    bodies = [
        ("Sun", swe.SUN),
        ("Moon", swe.MOON),
        ("Mars", swe.MARS),
        ("Mercury", swe.MERCURY),
        ("Jupiter", swe.JUPITER),
        ("Venus", swe.VENUS),
        ("Saturn", swe.SATURN),
        ("Rahu", swe.TRUE_NODE),
    ]

    planets = {
        "Lagna": {
            "planet": "Lagna",
            "planet_ru": "Лагна (Асц)",
            "lon": round(lagna_lon, 6),
            "sign_idx": lagna_sign_idx,
            "sign": SIGNS_RU[lagna_sign_idx],
            "deg_in_sign": round(lagna_deg, 6),
            "dms": _deg_to_dms_str(lagna_deg),
            "nakshatra": lagna_nak,
            "pada": lagna_pada,
            "house_from_lagna": 1,
            "speed": 0.0,
            "retro": False
        }
    }

    karaka_pool = []
    for code, swe_id in bodies:
        pos, _ = swe.calc_ut(t_ut, swe_id, flags)
        p_lon = pos[0] % 360.0
        p_speed = pos[3]
        s_idx = int(p_lon // 30)
        deg_s = p_lon % 30.0
        nak, pada = _get_nakshatra_pada(p_lon)
        house_lagna = ((s_idx - lagna_sign_idx) % 12) + 1

        planets[code] = {
            "planet": code,
            "planet_ru": PLANET_NAMES_RU[code],
            "lon": round(p_lon, 6),
            "sign_idx": s_idx,
            "sign": SIGNS_RU[s_idx],
            "deg_in_sign": round(deg_s, 6),
            "dms": _deg_to_dms_str(deg_s),
            "nakshatra": nak,
            "pada": pada,
            "house_from_lagna": house_lagna,
            "speed": round(p_speed, 5),
            "retro": (p_speed < 0) if code != "Rahu" else True
        }

        if code == "Rahu":
            eff_deg = 30.0 - deg_s
            karaka_pool.append((eff_deg, code))
        else:
            karaka_pool.append((deg_s, code))

    # Кету (строгая оппозиция 180° к Раху)
    rahu_lon = planets["Rahu"]["lon"]
    ketu_lon = (rahu_lon + 180.0) % 360.0
    k_s_idx = int(ketu_lon // 30)
    k_deg_s = ketu_lon % 30.0
    k_nak, k_pada = _get_nakshatra_pada(ketu_lon)
    planets["Ketu"] = {
        "planet": "Ketu",
        "planet_ru": "Кету",
        "lon": round(ketu_lon, 6),
        "sign_idx": k_s_idx,
        "sign": SIGNS_RU[k_s_idx],
        "deg_in_sign": round(k_deg_s, 6),
        "dms": _deg_to_dms_str(k_deg_s),
        "nakshatra": k_nak,
        "pada": k_pada,
        "house_from_lagna": ((k_s_idx - lagna_sign_idx) % 12) + 1,
        "speed": planets["Rahu"]["speed"],
        "retro": True
    }

    # Ранжирование 8 Джаймини-карак натала
    karaka_pool.sort(key=lambda x: x[0], reverse=True)
    karaka_labels = ["AK", "AmK", "BK", "MK", "PiK", "PK", "GK", "DK"]
    natal_karakas = {}
    for idx, (_, p_code) in enumerate(karaka_pool):
        if idx < len(karaka_labels):
            natal_karakas[karaka_labels[idx]] = p_code

    return {
        "id": f"{name.strip()}_{birth_date_str}_{birth_time_str}".replace(" ", "_"),
        "name": name.strip(),
        "birth_date": birth_date_str,
        "birth_time": birth_time_str,
        "tz_offset": float(actual_tz_offset),
        "tz_name": tz_name.strip() if tz_name else "",
        "lat": float(lat),
        "lon_geo": float(lon_geo),
        "city_label": city_label.strip(),
        "planets": planets,
        "natal_karakas": natal_karakas
    }


KARAKA_RU_SHORT = {
    "AK": "АК", "AmK": "AmK", "BK": "БК", "MK": "МК",
    "PiK": "ПиК", "PK": "ПК", "GK": "ГК", "DK": "ДК"
}
EXALTATION_SIGNS = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
DEBILITATION_SIGNS = {"Sun": 6, "Moon": 7, "Mars": 3, "Mercury": 11, "Jupiter": 9, "Venus": 5, "Saturn": 0}

HOUSE_MEANINGS_RU = {
    1: "Личность, тело, путь",
    2: "Ресурсы, речь, семья",
    3: "Усилия, навыки, связи",
    4: "Дом, психика, комфорт",
    5: "Интеллект, творчество, дети",
    6: "Труд, вызовы, здоровье",
    7: "Партнёрство, сделки, союз",
    8: "Трансформация, кризисы, тайны",
    9: "Удача, дхарма, наставники",
    10: "Карьера, статус, реализация",
    11: "Доходы, цели, окружение",
    12: "Уединение, траты, освобождение"
}

PLANET_SIGNIFICATIONS_RU = {
    "Lagna": "Точка отсчёта, воплощение",
    "Sun": "Эго, воля, статус",
    "Moon": "Психика, ум, эмоции",
    "Mars": "Энергия, действие, логика",
    "Mercury": "Интеллект, речь, сделки",
    "Jupiter": "Мудрость, рост, удача",
    "Venus": "Ценности, комфорт, гармония",
    "Saturn": "Дисциплина, карма, время",
    "Rahu": "Амбиции, масштаб, тренды",
    "Ketu": "Интуиция, опыт, отсечение"
}

KARAKA_MEANINGS_RU = {
    "AK": "АК — Душа, главная задача",
    "AmK": "AmK — Карьера, реализация",
    "BK": "БК — Наставники, опора",
    "MK": "МК — Ум, дом, сердце",
    "PiK": "ПиК — Отец, авторитет",
    "PK": "ПК — Интеллект, проекты",
    "GK": "ГК — Вызовы, конкуренция",
    "DK": "ДК — Партнёр, союзы"
}


def _build_natal_table_rows(profile):
    """Формирует строки натальной карты: Лагна -> Чара-караки по порядку -> Кету, с D9 и краткими значениями."""
    planets = profile["planets"]
    natal_karakas = profile.get("natal_karakas", {})

    planet_to_karaka = {p_code: k_code for k_code, p_code in natal_karakas.items()}

    ordered_codes = ["Lagna"]
    for k_code in ["AK", "AmK", "BK", "MK", "PiK", "PK", "GK", "DK"]:
        p_code = natal_karakas.get(k_code)
        if p_code and p_code in planets and p_code not in ordered_codes:
            ordered_codes.append(p_code)
    for fallback_code in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
        if fallback_code in planets and fallback_code not in ordered_codes:
            ordered_codes.append(fallback_code)

    rows = []
    for code in ordered_codes:
        p = planets[code]
        r_mark = " (R)" if p.get("retro") else ""
        h_num = p.get("house_from_lagna", 1)
        d9_sign = get_d9_info(p["lon"])["d9_sign"]

        if code == "Lagna":
            karaka_str = "Лагна (Асцендент)"
        elif code == "Ketu":
            karaka_str = "Мокша-карака — Итог, глубина"
        else:
            k_code = planet_to_karaka.get(code, "")
            karaka_str = KARAKA_MEANINGS_RU.get(k_code, "—")

        rows.append({
            "Точка": f"{p['planet_ru']}{r_mark}",
            "Карака / Роль": karaka_str,
            "Функция планеты": PLANET_SIGNIFICATIONS_RU.get(code, "—"),
            "Знак (D1)": p["sign"],
            "Градус": p["dms"],
            "Навамша (D9)": d9_sign,
            "Дом": f"{h_num} — {HOUSE_MEANINGS_RU.get(h_num, '')}",
            "Накшатра": p["nakshatra"],
            "Пада": p["pada"]
        })
    return rows


def _angular_diff(lon1, lon2):
    d = abs((lon1 - lon2) % 360.0)
    return 360.0 - d if d > 180.0 else d


def _is_master_gandanta(lon):
    """Master Trigger: критический коридор 28°30' Рака (118.5°) — 02°00' Льва (122.0°)."""
    lon_n = lon % 360.0
    return 118.5 <= lon_n <= 122.0


def _build_natal_point_role(profile, n_code):
    """Формирует полный статус натальной точки: Чара-карака • Управление домами (Экзальт./Паден./Обитель R)."""
    if n_code == "Lagna":
        return "Асцендент (1 дом)"

    natal_planets = profile["planets"]
    lagna_sign = natal_planets["Lagna"]["sign_idx"]
    n_data = natal_planets[n_code]

    karaka_tag = ""
    for k_code, p_code in profile.get("natal_karakas", {}).items():
        if p_code == n_code:
            karaka_tag = KARAKA_RU_SHORT.get(k_code, k_code)
            break

    ruled_signs = SIGN_RULERS.get(n_code, [])
    houses = sorted([((s_i - lagna_sign) % 12) + 1 for s_i in ruled_signs])
    if houses:
        lords_str = f"Упр. {', '.join(map(str, houses))}"
    elif n_code in ["Rahu", "Ketu"]:
        lords_str = "Узел"
    else:
        lords_str = ""

    dignity_parts = []
    s_idx = n_data.get("sign_idx", -1)
    if EXALTATION_SIGNS.get(n_code) == s_idx:
        dignity_parts.append("Экзальт.")
    elif DEBILITATION_SIGNS.get(n_code) == s_idx:
        dignity_parts.append("Паден.")
    elif s_idx in ruled_signs:
        dignity_parts.append("Обитель")

    if n_data.get("retro") and n_code not in ["Rahu", "Ketu"]:
        dignity_parts.append("R")

    dignity_str = f" ({' '.join(dignity_parts)})" if dignity_parts else ""
    parts = [p for p in [karaka_tag, lords_str] if p]
    return (" • ".join(parts) + dignity_str).strip() or "—"


def _jd_to_msk_dt(jd):
    y, m, d, h_f = swe.revjul(jd)
    dt_utc = datetime(y, m, d) + timedelta(seconds=int(round(h_f * 3600)))
    try:
        return dt_utc.replace(tzinfo=ZoneInfo("UTC")).astimezone(ZoneInfo("Europe/Moscow")).replace(tzinfo=None)
    except Exception:
        return dt_utc + timedelta(hours=3)


def _calc_transit_lon_ut(jd, code, flags):
    code_map = {
        "Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS,
        "Mercury": swe.MERCURY, "Jupiter": swe.JUPITER,
        "Venus": swe.VENUS, "Saturn": swe.SATURN, "Rahu": swe.TRUE_NODE
    }
    if code == "Ketu":
        pos, _ = swe.calc_ut(jd, swe.TRUE_NODE, flags)
        return (pos[0] + 180.0) % 360.0
    pos, _ = swe.calc_ut(jd, code_map[code], flags)
    return pos[0] % 360.0


def _calc_transit_vector(t_ut, code, p_lon, p_speed, target_lon, flags):
    """Определяет вектор аспекта: → Схождение, ← Расхождение или ⏸ Стационар."""
    stat_ids = {
        "Mercury": swe.MERCURY, "Venus": swe.VENUS, "Mars": swe.MARS,
        "Jupiter": swe.JUPITER, "Saturn": swe.SATURN
    }
    if code in stat_ids and abs(p_speed) <= STATIONARY_THRESHOLDS.get(stat_ids[code], 0.004):
        return "⏸ Стационар"

    dt_step = 0.005 if code == "Moon" else 0.05
    curr_orb = _angular_diff(p_lon, target_lon)
    next_lon = _calc_transit_lon_ut(t_ut + dt_step, code, flags)
    next_orb = _angular_diff(next_lon, target_lon)
    return "→ Схождение" if next_orb < curr_orb else "← Расхождение"


def _calc_transit_period(t_ut, code, target_lon, orb_limit, flags):
    """Рассчитывает точный коридор входа/выхода из орбиса и пики (с учётом ретроградных петель)."""
    cfg_map = {
        "Moon":    (1.0 / 24.0, 3.0,   0.0,   False),
        "Sun":     (0.25,       15.0,  0.0,   False),
        "Mercury": (0.5,        90.0,  45.0,  True),
        "Venus":   (0.5,        140.0, 65.0,  True),
        "Mars":    (1.0,        260.0, 120.0, True),
        "Jupiter": (1.0,        380.0, 180.0, True),
        "Saturn":  (1.0,        420.0, 210.0, True),
        "Rahu":    (1.0,        250.0, 40.0,  True),
        "Ketu":    (1.0,        250.0, 40.0,  True),
    }
    step, horizon, bridge_days, can_loop = cfg_map.get(code, (1.0, 120.0, 45.0, True))
    n_steps = int(round(horizon / step))
    jds = [t_ut + k * step for k in range(-n_steps, n_steps + 1)]
    orbs = [_angular_diff(_calc_transit_lon_ut(jd, code, flags), target_lon) for jd in jds]

    segs = []
    in_seg = False
    s_idx = 0
    for i, val in enumerate(orbs):
        if val <= orb_limit and not in_seg:
            in_seg = True
            s_idx = i
        elif val > orb_limit and in_seg:
            in_seg = False
            segs.append((s_idx, i - 1))
    if in_seg:
        segs.append((s_idx, len(orbs) - 1))

    center_idx = n_steps
    cur_seg = None
    for idx_s, (a, b) in enumerate(segs):
        if a <= center_idx <= b:
            cur_seg = idx_s
            break
    if cur_seg is None:
        return "—"

    seg_left = cur_seg
    seg_right = cur_seg
    if can_loop:
        while seg_left > 0:
            prev_end = segs[seg_left - 1][1]
            cur_start = segs[seg_left][0]
            if (jds[cur_start] - jds[prev_end]) <= bridge_days and max(orbs[prev_end:cur_start + 1]) <= 20.0:
                seg_left -= 1
            else:
                break
        while seg_right < len(segs) - 1:
            cur_end = segs[seg_right][1]
            next_start = segs[seg_right + 1][0]
            if (jds[next_start] - jds[cur_end]) <= bridge_days and max(orbs[cur_end:next_start + 1]) <= 20.0:
                seg_right += 1
            else:
                break

    idx_start = segs[seg_left][0]
    idx_end = segs[seg_right][1]

    # Поиск точных пиков внутри коридора (включая множественные проходы при петле)
    raw_peaks = []
    for i in range(idx_start, idx_end + 1):
        if orbs[i] <= orb_limit:
            left_ok = (i == idx_start) or (orbs[i] <= orbs[i - 1])
            right_ok = (i == idx_end) or (orbs[i] < orbs[i + 1])
            if left_ok and right_ok:
                raw_peaks.append((jds[i], orbs[i]))

    min_sep = 0.2 if code == "Moon" else 15.0
    exact_peaks = []
    for p_jd, p_orb in raw_peaks:
        if p_orb <= 0.40:
            if exact_peaks and (p_jd - exact_peaks[-1][0]) < min_sep:
                if p_orb < exact_peaks[-1][1]:
                    exact_peaks[-1] = (p_jd, p_orb)
            else:
                exact_peaks.append((p_jd, p_orb))

    if not exact_peaks:
        best_i = min(range(idx_start, idx_end + 1), key=lambda k: orbs[k])
        exact_peaks = [(jds[best_i], orbs[best_i])]

    dt_start = _jd_to_msk_dt(jds[idx_start])
    dt_end = _jd_to_msk_dt(jds[idx_end])
    dt_peaks = [_jd_to_msk_dt(p[0]) for p in exact_peaks]

    if code == "Moon":
        return f"{dt_start.strftime('%d.%m.%Y %H:%M')} — {dt_end.strftime('%d.%m.%Y %H:%M')} (Пик: {dt_peaks[0].strftime('%d.%m %H:%M')})"

    s_str = dt_start.strftime("%d.%m.%Y")
    e_str = dt_end.strftime("%d.%m.%Y")
    if len(dt_peaks) == 1:
        return f"{s_str} — {e_str} (Пик: {dt_peaks[0].strftime('%d.%m.%Y')})"
    peaks_str = ", ".join(p.strftime("%d.%m.%Y") for p in dt_peaks)
    return f"{s_str} — {e_str} (Петля 🔄 • Пики: {peaks_str})"


def _calc_sign_transit_period(t_ut, code, current_sign_idx, flags):
    """Рассчитывает период прохождения транзитной планеты по текущему знаку/дому (с учётом ретро-возвратов)."""
    cfg_map = {
        "Moon":    (1.0 / 24.0, 4.0,    0.0,   False),
        "Sun":     (0.5,        42.0,   0.0,   False),
        "Mercury": (0.5,        120.0,  42.0,  True),
        "Venus":   (0.5,        180.0,  75.0,  True),
        "Mars":    (1.0,        280.0,  150.0, True),
        "Jupiter": (2.0,        650.0,  220.0, True),
        "Saturn":  (3.0,        1250.0, 260.0, True),
        "Rahu":    (2.0,        680.0,  65.0,  True),
        "Ketu":    (2.0,        680.0,  65.0,  True),
    }
    step, horizon, bridge_days, can_loop = cfg_map.get(code, (1.0, 180.0, 60.0, True))
    n_steps = int(round(horizon / step))
    jds = [t_ut + k * step for k in range(-n_steps, n_steps + 1)]
    in_sign = [int(_calc_transit_lon_ut(jd, code, flags) // 30) == current_sign_idx for jd in jds]

    segs = []
    active = False
    s_i = 0
    for i, flag in enumerate(in_sign):
        if flag and not active:
            active = True
            s_i = i
        elif not flag and active:
            active = False
            segs.append((s_i, i - 1))
    if active:
        segs.append((s_i, len(in_sign) - 1))

    center_idx = n_steps
    cur_seg = None
    for idx_s, (a, b) in enumerate(segs):
        if a <= center_idx <= b:
            cur_seg = idx_s
            break
    if cur_seg is None:
        return "—"

    seg_left = cur_seg
    seg_right = cur_seg
    if can_loop:
        while seg_left > 0:
            prev_end = segs[seg_left - 1][1]
            cur_start = segs[seg_left][0]
            if (jds[cur_start] - jds[prev_end]) <= bridge_days:
                seg_left -= 1
            else:
                break
        while seg_right < len(segs) - 1:
            cur_end = segs[seg_right][1]
            next_start = segs[seg_right + 1][0]
            if (jds[next_start] - jds[cur_end]) <= bridge_days:
                seg_right += 1
            else:
                break

    fine_step = (10.0 / 1440.0) if code == "Moon" else (0.25 if step <= 0.5 else 0.5)
    pass_strs = []

    for s_idx_seg in range(seg_left, seg_right + 1):
        jd_start = jds[segs[s_idx_seg][0]]
        jd_end = jds[segs[s_idx_seg][1]]

        probe = jd_start - fine_step
        while probe >= jd_start - step and int(_calc_transit_lon_ut(probe, code, flags) // 30) == current_sign_idx:
            jd_start = probe
            probe -= fine_step

        probe = jd_end + fine_step
        while probe <= jd_end + step and int(_calc_transit_lon_ut(probe, code, flags) // 30) == current_sign_idx:
            jd_end = probe
            probe += fine_step

        dt_start = _jd_to_msk_dt(jd_start)
        dt_end = _jd_to_msk_dt(jd_end)

        if code == "Moon":
            pass_strs.append(f"{dt_start.strftime('%d.%m.%Y %H:%M')} — {dt_end.strftime('%d.%m.%Y %H:%M')}")
        else:
            pass_strs.append(f"{dt_start.strftime('%d.%m.%Y')}–{dt_end.strftime('%d.%m.%Y')}")

    if len(pass_strs) == 1:
        return pass_strs[0].replace("–", " — ") if code != "Moon" else pass_strs[0]

    n_p = len(pass_strs)
    word = "захода" if 2 <= n_p <= 4 else "заходов"
    return f"🔄 {n_p} {word}: " + "; ".join(pass_strs)


VIMSHOTTARI_ORDER = [
    ("Ketu", 7.0),
    ("Venus", 20.0),
    ("Sun", 6.0),
    ("Moon", 10.0),
    ("Mars", 7.0),
    ("Rahu", 18.0),
    ("Jupiter", 16.0),
    ("Saturn", 19.0),
    ("Mercury", 17.0),
]
VIMSHOTTARI_YEAR_DAYS = 365.2425

VIMSHOTTARI_DESC_MOON = (
    "Чандра-Вимшоттари (от Луны) — классика Джйотиш. Показывает внутренний фон, "
    "психологический настрой, мотивацию и то, как человек проживает события."
)
VIMSHOTTARI_DESC_LAGNA = (
    "Лагна-Вимшоттари (от Асцендента) — жёстко привязана к точному времени и месту рождения. "
    "Она показывает внешние, физические и материальные реализации, а при разборе прошлых дат "
    "служит отличным инструментом проверки точности времени рождения (ректификации): "
    "реальные поворотные события в жизни часто попадают точно на смену AD или PD от Лагны."
)
VIMSHOTTARI_FIRST_MD_NOTE = (
    "Важный нюанс для первой (неполной) MD при рождении: AD и PD считаются от полной виртуальной даты "
    "начала этой MD (до рождения), а затем отсекаются по дате рождения — так периоды в детстве считаются "
    "строго по классике, без искажений."
)


def _fmt_utc_to_msk_date(dt_utc):
    try:
        return dt_utc.replace(tzinfo=ZoneInfo("UTC")).astimezone(ZoneInfo("Europe/Moscow")).strftime("%d.%m.%Y")
    except Exception:
        return (dt_utc + timedelta(hours=3)).strftime("%d.%m.%Y")


def _fmt_duration_ymd(total_days):
    total_days = max(0.0, float(total_days))
    years = int(total_days // VIMSHOTTARI_YEAR_DAYS)
    rem_y = total_days - years * VIMSHOTTARI_YEAR_DAYS
    avg_month = VIMSHOTTARI_YEAR_DAYS / 12.0
    months = int(rem_y // avg_month)
    days = int(round(rem_y - months * avg_month))
    if days >= 30:
        months += 1
        days = 0
    if months >= 12:
        years += 1
        months -= 12
    return f"{years} г. {months} мес. {days} дн."


def _dasha_planet_role(profile, code):
    h_num = profile["planets"].get(code, {}).get("house_from_lagna", "")
    base_role = _build_natal_point_role(profile, code)
    if h_num:
        return f"в {h_num} д. • {base_role}"
    return base_role


def calculate_vimshottari_single(profile, target_dt_msk, base_point="Moon"):
    """Рассчитывает Вимшоттари Даша (MD / AD / PD) от Луны или от Лагны на выбранную дату (МСК)."""
    p_base = profile["planets"][base_point]
    base_lon = float(p_base["lon"]) % 360.0
    nak_len = 360.0 / 27.0
    nak_idx = int(base_lon // nak_len) % 27
    passed_frac = (base_lon % nak_len) / nak_len
    rem_frac = 1.0 - passed_frac
    start_lord_idx = nak_idx % 9

    dt_birth_local = datetime.strptime(f"{profile['birth_date']} {profile['birth_time']}", "%Y-%m-%d %H:%M")
    dt_birth_utc = dt_birth_local - timedelta(hours=float(profile.get("tz_offset", 3.0)))

    msk_offset = _resolve_tz_offset(
        target_dt_msk.strftime("%Y-%m-%d"),
        target_dt_msk.strftime("%H:%M"),
        "Europe/Moscow",
        3.0
    )
    dt_target_utc = target_dt_msk - timedelta(hours=msk_offset)

    first_lord, first_years = VIMSHOTTARI_ORDER[start_lord_idx]
    first_full_days = first_years * VIMSHOTTARI_YEAR_DAYS
    virtual_start_0 = dt_birth_utc - timedelta(days=passed_frac * first_full_days)
    balance_str = _fmt_duration_ymd(rem_frac * first_full_days)

    base_meta = {
        "base_point": base_point,
        "base_label": "Чандра-Вимшоттари (от Луны)" if base_point == "Moon" else "Лагна-Вимшоттари (от Асцендента)",
        "base_pos": f"{p_base['sign']} {p_base['dms']} • {p_base['nakshatra']} (п.{p_base['pada']})",
        "start_lord": PLANET_NAMES_RU.get(first_lord, first_lord),
        "birth_balance": balance_str,
        "before_birth": dt_target_utc < dt_birth_utc,
        "active_md": None,
        "active_ad": None,
        "active_pd": None,
        "next_ad": None,
        "next_pd": None,
        "md_list": [],
        "ad_list": [],
        "pd_list": []
    }

    # Строим 12 Махадаш (~140+ лет) для полного покрытия дат
    md_raw = []
    cur_v_start = virtual_start_0
    for k in range(12):
        l_idx = (start_lord_idx + k) % 9
        lord_code, lord_years = VIMSHOTTARI_ORDER[l_idx]
        md_days = lord_years * VIMSHOTTARI_YEAR_DAYS
        md_end = cur_v_start + timedelta(days=md_days)
        disp_start = dt_birth_utc if cur_v_start < dt_birth_utc else cur_v_start
        md_raw.append({
            "lord_idx": l_idx,
            "code": lord_code,
            "planet_ru": PLANET_NAMES_RU.get(lord_code, lord_code),
            "years": lord_years,
            "days": md_days,
            "v_start": cur_v_start,
            "disp_start": disp_start,
            "end": md_end,
            "role": _dasha_planet_role(profile, lord_code)
        })
        cur_v_start = md_end

    active_md_i = None
    if not base_meta["before_birth"]:
        for i, m in enumerate(md_raw):
            if m["disp_start"] <= dt_target_utc < m["end"]:
                active_md_i = i
                break

    for i, m in enumerate(md_raw):
        base_meta["md_list"].append({
            "code": m["code"],
            "planet_ru": m["planet_ru"],
            "start": _fmt_utc_to_msk_date(m["disp_start"]),
            "end": _fmt_utc_to_msk_date(m["end"]),
            "years": int(m["years"]),
            "role": m["role"],
            "is_active": (i == active_md_i)
        })

    if active_md_i is None:
        return base_meta

    act_md = md_raw[active_md_i]
    base_meta["active_md"] = base_meta["md_list"][active_md_i]

    # Антардаши (AD) от полной виртуальной даты начала MD с отсечением по дате рождения
    ad_raw = []
    cur_ad_v = act_md["v_start"]
    for j in range(9):
        a_idx = (act_md["lord_idx"] + j) % 9
        a_code, a_years = VIMSHOTTARI_ORDER[a_idx]
        a_days = (act_md["years"] * a_years / 120.0) * VIMSHOTTARI_YEAR_DAYS
        a_end = cur_ad_v + timedelta(days=a_days)
        if a_end > dt_birth_utc:
            a_disp_start = dt_birth_utc if cur_ad_v < dt_birth_utc else cur_ad_v
            ad_raw.append({
                "lord_idx": a_idx,
                "code": a_code,
                "planet_ru": PLANET_NAMES_RU.get(a_code, a_code),
                "days": a_days,
                "v_start": cur_ad_v,
                "disp_start": a_disp_start,
                "end": a_end,
                "role": _dasha_planet_role(profile, a_code)
            })
        cur_ad_v = a_end

    active_ad_i = None
    for i, a in enumerate(ad_raw):
        if a["disp_start"] <= dt_target_utc < a["end"]:
            active_ad_i = i
            break
    if active_ad_i is None and ad_raw:
        active_ad_i = len(ad_raw) - 1

    for i, a in enumerate(ad_raw):
        base_meta["ad_list"].append({
            "code": a["code"],
            "planet_ru": a["planet_ru"],
            "start": _fmt_utc_to_msk_date(a["disp_start"]),
            "end": _fmt_utc_to_msk_date(a["end"]),
            "role": a["role"],
            "is_active": (i == active_ad_i)
        })

    if active_ad_i is None:
        return base_meta

    act_ad = ad_raw[active_ad_i]
    base_meta["active_ad"] = base_meta["ad_list"][active_ad_i]

    # Следующая AD
    if active_ad_i + 1 < len(ad_raw):
        nxt_a = ad_raw[active_ad_i + 1]
        base_meta["next_ad"] = {
            "planet_ru": nxt_a["planet_ru"],
            "start": _fmt_utc_to_msk_date(nxt_a["disp_start"]),
            "md_ru": act_md["planet_ru"]
        }
    elif active_md_i + 1 < len(md_raw):
        nxt_m = md_raw[active_md_i + 1]
        base_meta["next_ad"] = {
            "planet_ru": nxt_m["planet_ru"],
            "start": _fmt_utc_to_msk_date(nxt_m["disp_start"]),
            "md_ru": nxt_m["planet_ru"]
        }

    # Пратьянтардаши (PD) от полной виртуальной даты начала AD с отсечением по дате рождения
    pd_raw = []
    cur_pd_v = act_ad["v_start"]
    for m_i in range(9):
        p_idx = (act_ad["lord_idx"] + m_i) % 9
        p_code, p_years = VIMSHOTTARI_ORDER[p_idx]
        p_days = act_ad["days"] * (p_years / 120.0)
        p_end = cur_pd_v + timedelta(days=p_days)
        if p_end > dt_birth_utc:
            p_disp_start = dt_birth_utc if cur_pd_v < dt_birth_utc else cur_pd_v
            pd_raw.append({
                "lord_idx": p_idx,
                "code": p_code,
                "planet_ru": PLANET_NAMES_RU.get(p_code, p_code),
                "days": p_days,
                "disp_start": p_disp_start,
                "end": p_end,
                "role": _dasha_planet_role(profile, p_code)
            })
        cur_pd_v = p_end

    active_pd_i = None
    for i, p_item in enumerate(pd_raw):
        if p_item["disp_start"] <= dt_target_utc < p_item["end"]:
            active_pd_i = i
            break
    if active_pd_i is None and pd_raw:
        active_pd_i = len(pd_raw) - 1

    for i, p_item in enumerate(pd_raw):
        base_meta["pd_list"].append({
            "code": p_item["code"],
            "planet_ru": p_item["planet_ru"],
            "start": _fmt_utc_to_msk_date(p_item["disp_start"]),
            "end": _fmt_utc_to_msk_date(p_item["end"]),
            "role": p_item["role"],
            "is_active": (i == active_pd_i)
        })

    if active_pd_i is not None:
        base_meta["active_pd"] = base_meta["pd_list"][active_pd_i]
        if active_pd_i + 1 < len(pd_raw):
            nxt_p = pd_raw[active_pd_i + 1]
            base_meta["next_pd"] = {
                "planet_ru": nxt_p["planet_ru"],
                "start": _fmt_utc_to_msk_date(nxt_p["disp_start"])
            }
        elif base_meta["next_ad"]:
            base_meta["next_pd"] = {
                "planet_ru": base_meta["next_ad"]["planet_ru"],
                "start": base_meta["next_ad"]["start"]
            }

    return base_meta


def calculate_profile_vimshottari_both(profile, target_dt_msk):
    """Возвращает обе базы Вимшоттари Даша (от Луны и от Лагны) на выбранный момент (МСК)."""
    return {
        "moon": calculate_vimshottari_single(profile, target_dt_msk, "Moon"),
        "lagna": calculate_vimshottari_single(profile, target_dt_msk, "Lagna"),
    }


def _get_vimshottari_for_result(profile, transit_res):
    """Возвращает Вимшоттари из результата среза или досчитывает для старых архивных записей."""
    vim = transit_res.get("vimshottari")
    if isinstance(vim, dict) and "moon" in vim and "lagna" in vim:
        return vim
    try:
        dt_msk = datetime.strptime(transit_res["timestamp_msk"], "%Y-%m-%d %H:%M")
        return calculate_profile_vimshottari_both(profile, dt_msk)
    except Exception:
        return None


def calculate_trader_transits(profile, target_dt_msk, orb_conj=3.0, orb_opp=3.0):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED

    msk_offset = _resolve_tz_offset(
        target_dt_msk.strftime("%Y-%m-%d"),
        target_dt_msk.strftime("%H:%M"),
        "Europe/Moscow",
        3.0
    )
    utc_hour = (target_dt_msk.hour + target_dt_msk.minute / 60.0 + target_dt_msk.second / 3600.0) - msk_offset
    t_ut = swe.julday(target_dt_msk.year, target_dt_msk.month, target_dt_msk.day, utc_hour)

    natal_planets = profile["planets"]
    natal_lagna_sign = natal_planets["Lagna"]["sign_idx"]
    natal_moon_sign = natal_planets["Moon"]["sign_idx"]
    natal_ak = profile["natal_karakas"].get("AK", "")
    natal_amk = profile["natal_karakas"].get("AmK", "")

    bodies = [
        ("Sun", swe.SUN),
        ("Moon", swe.MOON),
        ("Mars", swe.MARS),
        ("Mercury", swe.MERCURY),
        ("Jupiter", swe.JUPITER),
        ("Venus", swe.VENUS),
        ("Saturn", swe.SATURN),
        ("Rahu", swe.TRUE_NODE),
    ]

    transit_rows = []
    transit_raw = {}

    for code, swe_id in bodies:
        pos, _ = swe.calc_ut(t_ut, swe_id, flags)
        p_lon = pos[0] % 360.0
        p_speed = pos[3]
        s_idx = int(p_lon // 30)
        deg_s = p_lon % 30.0
        nak, pada = _get_nakshatra_pada(p_lon)
        transit_raw[code] = (p_lon, p_speed, s_idx, deg_s, nak, pada)

    # Добавляем Кету
    r_lon, r_spd, _, _, _, _ = transit_raw["Rahu"]
    k_lon = (r_lon + 180.0) % 360.0
    k_s_idx = int(k_lon // 30)
    k_deg_s = k_lon % 30.0
    k_nak, k_pada = _get_nakshatra_pada(k_lon)
    transit_raw["Ketu"] = (k_lon, r_spd, k_s_idx, k_deg_s, k_nak, k_pada)

    # Текущие рыночные АК и AmK на выбранный момент
    mkt_pool = []
    for code in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"]:
        _, _, _, deg_s, _, _ = transit_raw[code]
        mkt_pool.append((30.0 - deg_s if code == "Rahu" else deg_s, code))
    mkt_pool.sort(key=lambda x: x[0], reverse=True)
    market_ak = mkt_pool[0][1]
    market_amk = mkt_pool[1][1]

    bodies_dict = dict(bodies)
    hits = []
    for code in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
        p_lon, p_speed, s_idx, deg_s, nak, pada = transit_raw[code]
        h_lagna = ((s_idx - natal_lagna_sign) % 12) + 1
        h_moon = ((s_idx - natal_moon_sign) % 12) + 1
        is_gandanta = (s_idx in [3, 7, 11]) and (deg_s >= 26.6667)
        is_master_gand = _is_master_gandanta(p_lon)

        if code in ["Sun", "Moon"]:
            motion = "Директ"
        elif code in ["Rahu", "Ketu"]:
            motion = "Ретро"
        elif abs(p_speed) <= STATIONARY_THRESHOLDS.get(bodies_dict.get(code), 0.004):
            motion = "Стационар"
        elif p_speed < 0:
            motion = "Ретро"
        else:
            motion = "Директ"

        d9_tr = get_d9_info(p_lon)
        transit_rows.append({
            "planet": code,
            "planet_ru": PLANET_NAMES_RU[code],
            "lon": round(p_lon, 6),
            "sign": SIGNS_RU[s_idx],
            "dms": _deg_to_dms_str(deg_s),
            "nakshatra": nak,
            "pada": pada,
            "d9_sign": d9_tr["d9_sign"],
            "d9_lord_ru": PLANET_NAMES_RU.get(d9_tr["d9_lord"], d9_tr["d9_lord"]),
            "house_lagna": h_lagna,
            "house_moon": h_moon,
            "speed": round(p_speed, 4),
            "motion": motion,
            "gandanta": is_gandanta,
            "master_gandanta": is_master_gand,
            "sign_period": _calc_sign_transit_period(t_ut, code, s_idx, flags),
            "market_role": "АК рынка" if code == market_ak else ("AmK рынка" if code == market_amk else "")
        })

        # Сверка точных аспектов/соединений к натальным точкам
        for n_code, n_data in natal_planets.items():
            diff = _angular_diff(p_lon, n_data["lon"])
            matched_aspect = None
            aspect_orb = None
            target_lon = None
            orb_lim = orb_conj

            if diff <= orb_conj:
                matched_aspect = "Соединение (0°)"
                aspect_orb = diff
                target_lon = n_data["lon"]
                orb_lim = orb_conj
            elif abs(diff - 180.0) <= orb_opp:
                matched_aspect = "Оппозиция (180°)"
                aspect_orb = abs(diff - 180.0)
                target_lon = (n_data["lon"] + 180.0) % 360.0
                orb_lim = orb_opp

            if matched_aspect:
                natal_role = _build_natal_point_role(profile, n_code)
                extra_tags = []
                if code == market_ak:
                    extra_tags.append("АК рынка")
                elif code == market_amk:
                    extra_tags.append("AmK рынка")
                if is_master_gand or _is_master_gandanta(n_data["lon"]):
                    extra_tags.append("🔥 Ганданта Рак–Лев")

                full_role = natal_role + (f" | {', '.join(extra_tags)}" if extra_tags else "")
                phase_tag = "🔥 Триггер" if aspect_orb <= 1.5 else ("⚡ Близко" if aspect_orb <= 2.0 else "Фон")
                vector = _calc_transit_vector(t_ut, code, p_lon, p_speed, target_lon, flags)
                period_str = _calc_transit_period(t_ut, code, target_lon, orb_lim, flags)

                hits.append({
                    "transit_planet": PLANET_NAMES_RU[code],
                    "aspect": matched_aspect,
                    "natal_point": PLANET_NAMES_RU[n_code],
                    "orb": round(aspect_orb, 2),
                    "phase": phase_tag,
                    "vector": vector,
                    "period": period_str,
                    "natal_house": n_data["house_from_lagna"],
                    "tags": full_role
                })

    hits.sort(key=lambda x: x["orb"])
    return {
        "profile_id": profile["id"],
        "profile_name": profile["name"],
        "timestamp_msk": target_dt_msk.strftime("%Y-%m-%d %H:%M"),
        "orb_limit": orb_conj,
        "market_ak": PLANET_NAMES_RU[market_ak],
        "market_amk": PLANET_NAMES_RU[market_amk],
        "natal_ak": PLANET_NAMES_RU.get(natal_ak, natal_ak),
        "natal_amk": PLANET_NAMES_RU.get(natal_amk, natal_amk),
        "transit_rows": transit_rows,
        "hits": hits,
        "vimshottari": calculate_profile_vimshottari_both(profile, target_dt_msk)
    }


def build_ai_facts_summary(profile, transit_res):
    lines = [
        f"ПРОФИЛЬ: {profile['name']}",
        f"ДАТА/ВРЕМЯ РОЖДЕНИЯ: {profile['birth_date']} {profile['birth_time']} (UTC{profile['tz_offset']:+g}), координаты: {profile['lat']}, {profile['lon_geo']} ({profile.get('city_label', '')})",
        "СИСТЕМА РАСЧЁТА: Джйотиш, сидерический зодиак (Аянамша Лахири), Истинный узел (True Node)",
        f"НАТАЛЬНАЯ ЛАГНА: {profile['planets']['Lagna']['sign']} {profile['planets']['Lagna']['dms']} ({profile['planets']['Lagna']['nakshatra']}, пада {profile['planets']['Lagna']['pada']})",
        f"НАТАЛЬНЫЕ КАРАКИ: AK = {PLANET_NAMES_RU.get(profile['natal_karakas'].get('AK', ''), '')}, AmK = {PLANET_NAMES_RU.get(profile['natal_karakas'].get('AmK', ''), '')}, BK = {PLANET_NAMES_RU.get(profile['natal_karakas'].get('BK', ''), '')}, MK = {PLANET_NAMES_RU.get(profile['natal_karakas'].get('MK', ''), '')}, DK = {PLANET_NAMES_RU.get(profile['natal_karakas'].get('DK', ''), '')}",
        "",
        "НАТАЛЬНЫЕ ПОЛОЖЕНИЯ ПЛАНЕТ:"
    ]
    for code in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
        p = profile["planets"][code]
        r_mark = " [R]" if p["retro"] else ""
        lines.append(f"- {p['planet_ru']}{r_mark}: {p['sign']} {p['dms']} | Дом от Лагны: {p['house_from_lagna']} | {p['nakshatra']} (пада {p['pada']})")

    lines.extend([
        "",
        f"ДАТА/ВРЕМЯ ТРАНЗИТОВ (МСК): {transit_res['timestamp_msk']}",
        f"ТЕКУЩИЕ КАРАКИ РЫНКА: AK рынка = {transit_res['market_ak']}, AmK рынка = {transit_res['market_amk']}",
        "",
        "ТРАНЗИТНЫЕ ПОЛОЖЕНИЯ НА ВЫБРАННЫЙ МОМЕНТ:"
    ])
    for r in transit_res["transit_rows"]:
        extra = []
        if r["market_role"]:
            extra.append(r["market_role"])
        if r.get("master_gandanta"):
            extra.append("MASTER ГАНДАНТА (Рак–Лев)")
        elif r["gandanta"]:
            extra.append("ГАНДАНТА")
        extra_str = f" | {', '.join(extra)}" if extra else ""
        period_str = f" | Период в знаке: {r['sign_period']}" if r.get("sign_period") else ""
        lines.append(
            f"- {r['planet_ru']} ({r['motion']}, {r['speed']:+.4f}°/сут): {r['sign']} {r['dms']} | Дом от Лагны: {r['house_lagna']}, от Луны: {r['house_moon']} | {r['nakshatra']} (пада {r['pada']}){period_str}{extra_str}"
        )

    orb_lim = transit_res.get("orb_limit", 3.0)
    lines.append("")
    lines.append(f"ТОЧНЫЕ ТРАНЗИТНЫЕ СОЕДИНЕНИЯ И ОППОЗИЦИИ К НАТАЛЬНЫМ ТОЧКАМ (ОРБ <= {orb_lim:g}°):")
    if transit_res["hits"]:
        for h in transit_res["hits"]:
            tag_str = f" | Роль: {h['tags']}" if h.get("tags") else ""
            vec_str = f" | {h['vector']}" if h.get("vector") else ""
            per_str = f" | Период: {h['period']}" if h.get("period") else ""
            ph_str = f", {h['phase']}" if h.get("phase") else ""
            lines.append(
                f"- Транзит {h['transit_planet']} — {h['aspect']} к Натал {h['natal_point']} (дом {h['natal_house']}, орб {h['orb']}°{ph_str}){vec_str}{per_str}{tag_str}"
            )
    else:
        lines.append(f"- Точных соединений/оппозиций в пределах {orb_lim:g}° нет.")

    vim_data = _get_vimshottari_for_result(profile, transit_res)
    if vim_data:
        lines.append("")
        lines.append("ПЕРИОДЫ ВИМШОТТАРИ ДАША НА ДАТУ СРЕЗА (стандарт 365.2425 дн.):")
        for v_key, v_title in [
            ("moon", "Чандра-Вимшоттари (от Луны — внутренний фон, психика, мотивация, проживание событий)"),
            ("lagna", "Лагна-Вимшоттари (от Асцендента — внешние реализации, материальные события, ректификация)")
        ]:
            vd = vim_data.get(v_key) or {}
            lines.append(f"[{v_title}]:")
            lines.append(f"- База: {vd.get('base_pos', '—')} | Стартовая MD: {vd.get('start_lord', '—')} (остаток при рождении: {vd.get('birth_balance', '—')})")
            if vd.get("before_birth") or not vd.get("active_md"):
                lines.append("- Дата расчёта раньше даты рождения или вне расчётного горизонта.")
            else:
                md = vd["active_md"]
                ad = vd.get("active_ad")
                pd_i = vd.get("active_pd")
                lines.append(f"- Махадаша (MD): {md['planet_ru']} ({md['start']} — {md['end']}) | {md['role']}")
                if ad:
                    lines.append(f"- Антардаша (AD): {ad['planet_ru']} ({ad['start']} — {ad['end']}) | {ad['role']}")
                if pd_i:
                    lines.append(f"- Пратьянтардаша (PD): {pd_i['planet_ru']} ({pd_i['start']} — {pd_i['end']}) | {pd_i['role']}")
                nxt_parts = []
                if vd.get("next_pd"):
                    nxt_parts.append(f"смена PD → {vd['next_pd']['planet_ru']} с {vd['next_pd']['start']}")
                if vd.get("next_ad"):
                    nxt_parts.append(f"смена AD → {vd['next_ad']['md_ru']}/{vd['next_ad']['planet_ru']} с {vd['next_ad']['start']}")
                if nxt_parts:
                    lines.append(f"- Ближайшие переходы: {' | '.join(nxt_parts)}")

    return "\n".join(lines)


def render_trader_transit_print_button(profile, transit_res):
    safe_name = _html.escape(str(profile.get('name', '')))
    safe_city = _html.escape(str(profile.get('city_label', '')))
    natal_rows_html = ""
    for nr in _build_natal_table_rows(profile):
        natal_rows_html += f"""
        <tr>
            <td><b>{nr['Точка']}</b><br><span style="font-size:7.6pt; color:#475569;">{nr['Функция планеты']}</span></td>
            <td>{nr['Карака / Роль']}</td>
            <td>{nr['Знак (D1)']}</td>
            <td style="white-space:nowrap;">{nr['Градус']}</td>
            <td><b>{nr['Навамша (D9)']}</b></td>
            <td>{nr['Дом']}</td>
            <td>{nr['Накшатра']}</td>
            <td style="text-align:center;">{nr['Пада']}</td>
        </tr>"""

    tr_rows_html = ""
    for r in transit_res["transit_rows"]:
        p_code = r.get("planet", "")
        p_func = PLANET_SIGNIFICATIONS_RU.get(p_code, "")
        h_lagna = r["house_lagna"]
        h_moon = r["house_moon"]
        h_lagna_desc = HOUSE_MEANINGS_RU.get(h_lagna, "")
        h_moon_desc = HOUSE_MEANINGS_RU.get(h_moon, "")

        if r.get("d9_sign"):
            d9_sign = r["d9_sign"]
            d9_lord_ru = r.get("d9_lord_ru", "—")
        elif "lon" in r:
            d9_tmp = get_d9_info(r["lon"])
            d9_sign = d9_tmp["d9_sign"]
            d9_lord_ru = PLANET_NAMES_RU.get(d9_tmp["d9_lord"], d9_tmp["d9_lord"])
        else:
            d9_sign, d9_lord_ru = "—", "—"

        flags_txt = []
        if r.get("market_role"):
            flags_txt.append(f"<span style='color:#0369a1; font-weight:bold;'>{r['market_role']}</span>")
        if r.get("master_gandanta"):
            flags_txt.append("<span style='color:#991b1b; font-weight:bold;'>🔥 MASTER ГАНДАНТА (Рак–Лев)</span>")
        elif r.get("gandanta"):
            flags_txt.append("<span style='color:#b45309; font-weight:bold;'>⚠️ ГАНДАНТА</span>")

        period_raw = str(r.get("sign_period", "—"))
        period_html = period_raw.replace(": ", ":<br>").replace("; ", "<br>")
        markers_html = f"<div style='margin-top:4px; font-size:7.8pt;'>{' • '.join(flags_txt)}</div>" if flags_txt else ""

        tr_rows_html += f"""
        <tr>
            <td style="width:19%;">
                <b style="font-size:9.3pt;">{r['planet_ru']}</b><br>
                <span style="font-size:7.8pt; color:#0369a1; font-weight:600;">{r['motion']} ({r['speed']:+.3f}°/сут)</span><br>
                <span style="font-size:7.6pt; color:#475569;">{p_func}</span>
            </td>
            <td style="width:9%; font-weight:bold;">{r['sign']}</td>
            <td style="width:10%; white-space:nowrap; font-family:monospace; font-size:8.6pt;">{r['dms']}</td>
            <td style="width:12%;"><b>{r['nakshatra']}</b></td>
            <td style="width:12%;">
                <b>Пада {r['pada']}</b><br>
                <span style="font-size:7.7pt; color:#475569;">D9: {d9_sign}<br>Упр.: {d9_lord_ru}</span>
            </td>
            <td style="width:22%; line-height:1.35;">
                <div><b>От Лагны:</b> {h_lagna} дом — <span style="color:#334155;">{h_lagna_desc}</span></div>
                <div style="margin-top:3px;"><b>От Луны:</b> {h_moon} дом — <span style="color:#334155;">{h_moon_desc}</span></div>
            </td>
            <td style="width:16%; line-height:1.32;">
                <div>{period_html}</div>
                {markers_html}
            </td>
        </tr>"""

    orb_lim_print = transit_res.get("orb_limit", 3.0)
    hits_rows_html = ""
    if transit_res["hits"]:
        for h in transit_res["hits"]:
            orb_cell = f"{h['orb']}°" + (f"<br><small>{h['phase']}</small>" if h.get("phase") else "")
            hits_rows_html += f"""
            <tr>
                <td><b>{h['transit_planet']}</b></td>
                <td>{h['aspect']}</td>
                <td><b>{h['natal_point']}</b> ({h['natal_house']} д.)</td>
                <td>{orb_cell}</td>
                <td>{h.get('vector', '—')}</td>
                <td>{h.get('period', '—')}</td>
                <td>{h['tags'] if h.get('tags') else '—'}</td>
            </tr>"""
    else:
        hits_rows_html = f'<tr><td colspan="7">Точных соединений и оппозиций в орбе {orb_lim_print:g}° не зафиксировано.</td></tr>'

    vim_data = _get_vimshottari_for_result(profile, transit_res)
    vim_print_rows_html = ""
    if vim_data:
        for v_key, v_icon, v_desc in [
            ("moon", "🌙", VIMSHOTTARI_DESC_MOON),
            ("lagna", "⬆️", VIMSHOTTARI_DESC_LAGNA)
        ]:
            vd = vim_data.get(v_key) or {}
            if vd.get("before_birth") or not vd.get("active_md"):
                body_str = "Выбранная дата расчёта раньше даты рождения или вне расчётного горизонта."
                nxt_str = "—"
            else:
                md = vd["active_md"]
                ad = vd.get("active_ad")
                pd_i = vd.get("active_pd")
                body_str = (
                    f"<b>MD:</b> {md['planet_ru']} ({md['start']} — {md['end']}) <span style='color:#475569;'>[{md['role']}]</span><br>"
                    + (f"<b>AD:</b> {ad['planet_ru']} ({ad['start']} — {ad['end']}) <span style='color:#475569;'>[{ad['role']}]</span><br>" if ad else "")
                    + (f"<b>PD:</b> {pd_i['planet_ru']} ({pd_i['start']} — {pd_i['end']}) <span style='color:#475569;'>[{pd_i['role']}]</span>" if pd_i else "")
                )
                nxt_items = []
                if vd.get("next_pd"):
                    nxt_items.append(f"<b>PD → {vd['next_pd']['planet_ru']}</b><br>с {vd['next_pd']['start']}")
                if vd.get("next_ad"):
                    nxt_items.append(f"<b>AD → {vd['next_ad']['planet_ru']}</b><br>с {vd['next_ad']['start']}")
                nxt_str = "<br>".join(nxt_items) if nxt_items else "—"

            vim_print_rows_html += f"""
            <tr>
                <td style="width:31%;">
                    <b>{v_icon} {vd.get('base_label', '')}</b><br>
                    <span style="font-size:7.6pt; color:#334155;">База: {vd.get('base_pos', '—')} • Баланс при рожд.: {vd.get('start_lord', '—')} ({vd.get('birth_balance', '—')})</span><br>
                    <span style="font-size:7.6pt; color:#475569; display:block; margin-top:3px;">{v_desc}</span>
                </td>
                <td style="width:51%;">{body_str}</td>
                <td style="width:18%;">{nxt_str}</td>
            </tr>"""

    vim_print_section_html = ""
    if vim_print_rows_html:
        vim_print_section_html = f"""
        <h2>2. Периоды Вимшоттари Даша на {transit_res['timestamp_msk']} МСК (стандарт 365.2425 дн.)</h2>
        <table style="font-size: 8.3pt;">
            <thead><tr><th>База расчёта и смысл</th><th>Активные периоды (MD → AD → PD) и натальные роли</th><th>Ближайшие смены</th></tr></thead>
            <tbody>{vim_print_rows_html}</tbody>
        </table>
        <div style="font-size: 8pt; color: #475569; margin: -4px 0 10px 0;">
            <b>Примечание по расчёту:</b> {VIMSHOTTARI_FIRST_MD_NOTE}
        </div>
        """

    print_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <title>Транзиты Джйотиш — {safe_name}</title>
    <style>
        @page {{
            size: A4 portrait;
            margin: 12mm 12mm 16mm 12mm;
            @bottom-left {{
                content: "JAAC Center • Карта транзитов (Джйотиш / Лахири)";
                font-family: Arial, sans-serif;
                font-size: 8pt;
                color: #64748b;
            }}
            @bottom-right {{
                content: "Стр. " counter(page) " из " counter(pages);
                font-family: Arial, sans-serif;
                font-size: 8.5pt;
                font-weight: bold;
                color: #334155;
            }}
        }}
        body {{ font-family: Arial, sans-serif; color: #0f172a; background: #ffffff; font-size: 10.5pt; line-height: 1.35; }}
        h1 {{ font-size: 15pt; margin: 0 0 4px 0; color: #0f172a; }}
        h2 {{ font-size: 11.5pt; margin: 14px 0 6px 0; color: #0369a1; border-bottom: 1px solid #cbd5e1; padding-bottom: 3px; }}
        .meta {{ font-size: 9.5pt; color: #334155; margin-bottom: 10px; }}
        table {{ width: 100%; border-collapse: collapse; margin-bottom: 10px; font-size: 9.5pt; }}
        th {{ background: #f1f5f9; color: #0f172a; font-weight: bold; text-align: left; padding: 5px 6px; border: 1px solid #94a3b8; }}
        td {{ padding: 5px 6px; border: 1px solid #cbd5e1; color: #0f172a; vertical-align: top; }}
        tr {{ page-break-inside: avoid; }}
        .transit-wide-table td {{ padding: 6px 6px; }}
        .notes-line {{ height: 28px; border-bottom: 1px dashed #64748b; margin-bottom: 4px; }}
    </style>
    </head>
    <body>
        <h1>JAAC CENTER — КАРТА ТРАНЗИТОВ (ДЖЙОТИШ / ЛАХИРИ)</h1>
        <div class="meta">
            <b>Профиль:</b> {safe_name} | <b>Рождение:</b> {profile['birth_date']} {profile['birth_time']} (UTC{profile['tz_offset']:+g}) {safe_city}<br>
            <b>Дата/время транзитов (МСК):</b> {transit_res['timestamp_msk']} | <b>Натальные караки:</b> АК = {transit_res['natal_ak']}, AmK = {transit_res['natal_amk']} | <b>Рыночные караки:</b> АК = {transit_res['market_ak']}, AmK = {transit_res['market_amk']}
        </div>

        <h2>1. Точные транзитные резонансы к натальной карте (орб ≤ {orb_lim_print:g}°)</h2>
        <table style="font-size: 8.6pt;">
            <thead><tr><th>Транзит</th><th>Аспект</th><th>Натальная точка</th><th>Орб</th><th>Вектор</th><th>Период действия</th><th>Статус / Роль</th></tr></thead>
            <tbody>{hits_rows_html}</tbody>
        </table>
        <div style="font-size: 8pt; color: #475569; margin: -4px 0 10px 0;">
            <b>Что значит «Петля 🔄 • Пики»:</b> из-за ретроградного разворота планета проходит по одной и той же натальной точке несколько раз (обычно вперёд → назад → снова вперёд). Указаны первый вход в орб, окончательный выход и точные даты каждого пика.
        </div>

        {vim_print_section_html}

        <h2>3. Текущие транзиты планет на {transit_res['timestamp_msk']} МСК</h2>
        <table class="transit-wide-table" style="font-size: 8.4pt;">
            <thead><tr><th>Планета / Функция / Ход</th><th>Знак</th><th>Градус</th><th>Накшатра</th><th>Пада и D9 (Упр.)</th><th>Дома (Лагна / Луна) и сферы влияния</th><th>Период в знаке / Маркеры</th></tr></thead>
            <tbody>{tr_rows_html}</tbody>
        </table>
        <div style="font-size: 8pt; color: #475569; margin: -4px 0 10px 0;">
            <b>Что значит «🔄 2–3 захода» в периоде по знаку:</b> из-за ретроградного движения планета временно откатывается в предыдущий знак, а затем возвращается обратно — поэтому указаны конкретные отрезки её пребывания именно в этом знаке и доме. Для Луны выводятся дата и время (точность ~10 мин), для остальных планет — даты.
        </div>

        <h2>4. Натальная карта (D1 Раши + D9 Навамша, Лахири)</h2>
        <table style="font-size: 8.2pt;">
            <thead><tr><th>Точка / Функция</th><th>Карака / Роль</th><th>Знак D1</th><th>Градус</th><th>D9</th><th>Дом (Сфера)</th><th>Накшатра</th><th>Пада</th></tr></thead>
            <tbody>{natal_rows_html}</tbody>
        </table>

        <h2>5. Поле для ручных заметок</h2>
        <div class="notes-line"></div>
        <div class="notes-line"></div>
        <div class="notes-line"></div>
        <div class="notes-line"></div>
    </body>
    </html>
    """

    b64 = base64.b64encode(print_html.encode("utf-8")).decode("utf-8")
    btn_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        html, body {{ margin: 0; padding: 2px 2px 6px 2px; background: transparent; overflow: hidden; }}
        .jaac-print-btn {{
            width: 100%;
            height: 48px;
            box-sizing: border-box;
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9));
            color: #38bdf8;
            border: 1px solid rgba(56, 189, 248, 0.4);
            border-radius: 10px;
            padding: 0 20px;
            font-family: 'Montserrat', -apple-system, BlinkMacSystemFont, sans-serif;
            font-size: 0.95rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease-in-out;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .jaac-print-btn:hover {{
            background: linear-gradient(135deg, rgba(56, 189, 248, 0.25), rgba(30, 41, 59, 0.9));
            color: #ffffff;
            border-color: #38bdf8;
            box-shadow: 0 0 20px rgba(56, 189, 248, 0.6);
            transform: translateY(-2px);
        }}
    </style>
    </head>
    <body>
        <button class="jaac-print-btn" onclick="openTransitPrint()">🖨️ Печать разбора транзитов (A4)</button>
        <script>
        function openTransitPrint() {{
            var win = window.open('', '_blank');
            win.document.write(decodeURIComponent(escape(window.atob('{b64}'))));
            win.document.close();
            win.focus();
            setTimeout(function(){{ win.print(); }}, 350);
        }}
        </script>
    </body>
    </html>
    """
    components.html(btn_html, height=58)


# ============================================================
# 🔭 МОДУЛЬ «СТАРШИЙ КОНТЕКСТ D1 / H4» (XAUUSD)
# ============================================================
SENIOR_SWE_MAP = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
    "Rahu": swe.TRUE_NODE,
}


def _signed_angle_diff(angle_deg, target_deg):
    return ((angle_deg - target_deg + 180.0) % 360.0) - 180.0


def _mundane_aspect_orb_ut(jd, p1, p2, target_angle, flags):
    lon1 = _calc_transit_lon_ut(jd, p1, flags)
    lon2 = _calc_transit_lon_ut(jd, p2, flags)
    if target_angle in (0.0, 180.0):
        diff = _angular_diff(lon1, lon2)
        return diff if target_angle == 0.0 else abs(diff - 180.0)
    sep = (lon2 - lon1) % 360.0
    return abs(_signed_angle_diff(sep, target_angle))


def _calc_mundane_aspect_period(t_ut, p1, p2, target_angle, orb_limit, is_fast_h4, flags):
    """Определяет окно действия и точные пики (с учётом ретро-петель) для мунданного аспекта двух планет."""
    fast_set = {"Mercury", "Venus", "Sun"}
    if is_fast_h4 or (p1 in fast_set) or (p2 in fast_set):
        step, horizon, bridge_days, can_loop = 0.25, 75.0, 40.0, True
    elif (p1 == "Mars") or (p2 == "Mars"):
        step, horizon, bridge_days, can_loop = 0.5, 220.0, 120.0, True
    else:
        step, horizon, bridge_days, can_loop = 1.0, 340.0, 200.0, True

    n_steps = int(round(horizon / step))
    jds = [t_ut + k * step for k in range(-n_steps, n_steps + 1)]
    orbs = [_mundane_aspect_orb_ut(jd, p1, p2, target_angle, flags) for jd in jds]

    segs = []
    in_seg = False
    s_i = 0
    for i, val in enumerate(orbs):
        if val <= orb_limit and not in_seg:
            in_seg = True
            s_i = i
        elif val > orb_limit and in_seg:
            in_seg = False
            segs.append((s_i, i - 1))
    if in_seg:
        segs.append((s_i, len(orbs) - 1))

    center_idx = n_steps
    cur_seg = None
    for idx_s, (a, b) in enumerate(segs):
        if a <= center_idx <= b:
            cur_seg = idx_s
            break
    if cur_seg is None:
        return "—", []

    seg_left = cur_seg
    seg_right = cur_seg
    if can_loop:
        while seg_left > 0:
            prev_end = segs[seg_left - 1][1]
            cur_start = segs[seg_left][0]
            if (jds[cur_start] - jds[prev_end]) <= bridge_days and max(orbs[prev_end:cur_start + 1]) <= 18.0:
                seg_left -= 1
            else:
                break
        while seg_right < len(segs) - 1:
            cur_end = segs[seg_right][1]
            next_start = segs[seg_right + 1][0]
            if (jds[next_start] - jds[cur_end]) <= bridge_days and max(orbs[cur_end:next_start + 1]) <= 18.0:
                seg_right += 1
            else:
                break

    idx_start = segs[seg_left][0]
    idx_end = segs[seg_right][1]

    raw_peaks = []
    for i in range(idx_start, idx_end + 1):
        if orbs[i] <= orb_limit:
            left_ok = (i == idx_start) or (orbs[i] <= orbs[i - 1])
            right_ok = (i == idx_end) or (orbs[i] < orbs[i + 1])
            if left_ok and right_ok:
                raw_peaks.append((jds[i], orbs[i]))

    min_sep = 10.0 if is_fast_h4 else 20.0
    exact_peaks = []
    for p_jd, p_orb in raw_peaks:
        if p_orb <= 0.45:
            if exact_peaks and (p_jd - exact_peaks[-1][0]) < min_sep:
                if p_orb < exact_peaks[-1][1]:
                    exact_peaks[-1] = (p_jd, p_orb)
            else:
                exact_peaks.append((p_jd, p_orb))

    if not exact_peaks:
        best_i = min(range(idx_start, idx_end + 1), key=lambda k: orbs[k])
        exact_peaks = [(jds[best_i], orbs[best_i])]

    # Уточнение пиков до ~15-30 минут
    refined_peaks_dt = []
    fine_dt = 0.015 if is_fast_h4 else 0.05
    for p_jd, _ in exact_peaks:
        best_jd = p_jd
        best_o = _mundane_aspect_orb_ut(p_jd, p1, p2, target_angle, flags)
        probe = p_jd - step
        while probe <= p_jd + step:
            o_val = _mundane_aspect_orb_ut(probe, p1, p2, target_angle, flags)
            if o_val < best_o:
                best_o = o_val
                best_jd = probe
            probe += fine_dt
        refined_peaks_dt.append(_jd_to_msk_dt(best_jd))

    dt_start = _jd_to_msk_dt(jds[idx_start])
    dt_end = _jd_to_msk_dt(jds[idx_end])
    s_str = dt_start.strftime("%d.%m.%Y")
    e_str = dt_end.strftime("%d.%m.%Y")

    if len(refined_peaks_dt) == 1:
        p_fmt = refined_peaks_dt[0].strftime("%d.%m.%Y %H:%M") if is_fast_h4 else refined_peaks_dt[0].strftime("%d.%m.%Y")
        return f"{s_str} — {e_str} (Пик: {p_fmt})", [p_fmt]

    p_list = [p.strftime("%d.%m.%Y") for p in refined_peaks_dt]
    return f"{s_str} — {e_str} (Петля 🔄 • Пики: {', '.join(p_list)})", p_list


def _find_next_boundary_ut(t_ut, code, unit_deg, step_days, max_days, flags):
    """Находит ближайший переход планеты через границу шага unit_deg (знак=30°, накшатра=13.333°, D9=3.333°)."""
    total_units = int(round(360.0 / unit_deg))
    cur_lon = _calc_transit_lon_ut(t_ut, code, flags)
    cur_idx = int((cur_lon % 360.0) // unit_deg) % total_units

    prev_jd = t_ut
    jd = t_ut + step_days
    end_jd = t_ut + max_days
    while jd <= end_jd:
        lon_c = _calc_transit_lon_ut(jd, code, flags)
        idx_c = int((lon_c % 360.0) // unit_deg) % total_units
        if idx_c != cur_idx:
            lo, hi = prev_jd, jd
            for _ in range(13):
                mid = (lo + hi) * 0.5
                m_idx = int((_calc_transit_lon_ut(mid, code, flags) % 360.0) // unit_deg) % total_units
                if m_idx == cur_idx:
                    lo = mid
                else:
                    hi = mid
            is_retro = ((idx_c - cur_idx) % total_units) == (total_units - 1)
            return {
                "curr_idx": cur_idx,
                "next_idx": idx_c,
                "dt_msk": _jd_to_msk_dt(hi),
                "hours_left": round((hi - t_ut) * 24.0, 1),
                "is_retro": is_retro
            }
        prev_jd = jd
        jd += step_days
    return None


@st.cache_data(ttl=3600, show_spinner=False)
def calculate_senior_context_cached(y, m, d, hh, mm):
    """Рассчитывает Старший контекст D1 / H4 на указанный момент UTC (Lahiri, True Node)."""
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED

    dt_utc = datetime(y, m, d, hh, mm)
    t_ut = swe.julday(y, m, d, hh + mm / 60.0)
    dt_msk_str = _jd_to_msk_dt(t_ut).strftime("%d.%m.%Y %H:%M")

    # 1. Текущие положения всех планет + узлов
    pos_map = {}
    for code, swe_id in SENIOR_SWE_MAP.items():
        pos, _ = swe.calc_ut(t_ut, swe_id, flags)
        lon = pos[0] % 360.0
        spd = pos[3]
        s_idx = int(lon // 30) % 12
        deg_s = lon % 30.0
        nak, pada = _get_nakshatra_pada(lon)
        d9_i = get_d9_info(lon)
        is_stat = (code in ("Mercury", "Venus", "Mars", "Jupiter", "Saturn")) and (
            abs(spd) <= STATIONARY_THRESHOLDS.get(swe_id, 0.004)
        )
        motion = "Стационар" if is_stat else ("Ретро" if (spd < 0 or code == "Rahu") else "Директ")
        pos_map[code] = {
            "code": code,
            "ru": PLANET_NAMES_RU[code],
            "lon": lon,
            "deg": deg_s,
            "dms": _deg_to_dms_str(deg_s),
            "sign_idx": s_idx,
            "sign": SIGNS_RU[s_idx],
            "nakshatra": nak,
            "pada": pada,
            "d9_sign": d9_i["d9_sign"],
            "d9_lord_ru": PLANET_NAMES_RU.get(d9_i["d9_lord"], d9_i["d9_lord"]),
            "speed": round(spd, 4),
            "is_stat": is_stat,
            "motion": motion
        }

    ra_lon = pos_map["Rahu"]["lon"]
    ke_lon = (ra_lon + 180.0) % 360.0
    ke_s_idx = int(ke_lon // 30) % 12
    ke_deg = ke_lon % 30.0
    ke_nak, ke_pada = _get_nakshatra_pada(ke_lon)
    ke_d9 = get_d9_info(ke_lon)
    pos_map["Ketu"] = {
        "code": "Ketu",
        "ru": "Кету",
        "lon": ke_lon,
        "deg": ke_deg,
        "dms": _deg_to_dms_str(ke_deg),
        "sign_idx": ke_s_idx,
        "sign": SIGNS_RU[ke_s_idx],
        "nakshatra": ke_nak,
        "pada": ke_pada,
        "d9_sign": ke_d9["d9_sign"],
        "d9_lord_ru": PLANET_NAMES_RU.get(ke_d9["d9_lord"], ke_d9["d9_lord"]),
        "speed": pos_map["Rahu"]["speed"],
        "is_stat": False,
        "motion": "Ретро"
    }

    # 2. Слой D1: Slow AK / AmK (6 планет без Луны)
    slow_pool = [pos_map[c] for c in ("Sun", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")]
    slow_pool.sort(key=lambda x: x["deg"], reverse=True)
    slow_ak = slow_pool[0]
    slow_amk = slow_pool[1]
    slow_rel = get_mutual_relation(slow_ak["lon"], slow_amk["lon"])

    rahu_inv_deg = 30.0 - pos_map["Rahu"]["deg"]
    rahu_above_slow = ""
    if rahu_inv_deg > slow_ak["deg"]:
        rahu_above_slow = "⚠️ Раху выше Slow AK"
    elif rahu_inv_deg > slow_amk["deg"]:
        rahu_above_slow = "⚠️ Раху выше Slow AmK"

    # 3. Мунданные аспекты D1 (орб <= 3.0°) и H4 (орб <= 2.0°)
    def _eval_aspect_item(layer_code, p1, p2, target_angle, aspect_label, orb_limit, is_fast_h4):
        orb_now = _mundane_aspect_orb_ut(t_ut, p1, p2, target_angle, flags)
        if orb_now > orb_limit:
            return None
        if pos_map[p1]["is_stat"] or pos_map[p2]["is_stat"]:
            vector = "⏸ Стационар"
        else:
            orb_next = _mundane_aspect_orb_ut(t_ut + 0.04, p1, p2, target_angle, flags)
            vector = "→ Схождение" if orb_next < orb_now else "← Расхождение"

        period_str, peaks_list = _calc_mundane_aspect_period(
            t_ut, p1, p2, target_angle, orb_limit, is_fast_h4, flags
        )
        p1_ru = PLANET_NAMES_RU[p1]
        p2_ru = PLANET_NAMES_RU[p2]
        if target_angle in (0.0, 180.0):
            axis_note = " (ось Раху/Кету)" if (target_angle == 0.0 and p2 in ("Rahu", "Ketu")) else ""
            pair_label = f"{p1_ru} {aspect_label} {p2_ru}{axis_note}"
        else:
            pair_label = f"{p1_ru} ➔ {aspect_label} ➔ {p2_ru}"

        return {
            "layer": layer_code,
            "pair": pair_label,
            "orb": round(orb_now, 2),
            "vector": vector,
            "period": period_str,
            "peaks": peaks_list,
            "first_peak": peaks_list[0] if peaks_list else "—"
        }

    d1_aspects = []
    # D1 соединения и оппозиции старших/средних планет (Марс, Юпитер, Сатурн + ось узлов)
    d1_base_pairs = [
        ("Mars", "Jupiter"), ("Mars", "Saturn"), ("Jupiter", "Saturn"),
        ("Mars", "Rahu"), ("Mars", "Ketu"),
        ("Jupiter", "Rahu"), ("Jupiter", "Ketu"),
        ("Saturn", "Rahu"), ("Saturn", "Ketu"),
    ]
    for p1, p2 in d1_base_pairs:
        res_0 = _eval_aspect_item("D1", p1, p2, 0.0, "0° (Соед.)", 3.0, False)
        if res_0:
            d1_aspects.append(res_0)
        if p2 not in ("Rahu", "Ketu"):
            res_180 = _eval_aspect_item("D1", p1, p2, 180.0, "180° (Оппоз.)", 3.0, False)
            if res_180:
                d1_aspects.append(res_180)

    # D1 специальные граха-дришти (Марс 4/8, Сатурн 3/10, Юпитер 5/9) к Солнцу, Марсу, Юпитеру, Сатурну, Раху, Кету
    drishti_rules = [
        ("Mars",    [(90.0, "4-й аспект (90°)"),  (210.0, "8-й аспект (210°)")]),
        ("Saturn",  [(60.0, "3-й аспект (60°)"),  (270.0, "10-й аспект (270°)")]),
        ("Jupiter", [(120.0, "5-й аспект (120°)"), (240.0, "9-й аспект (240°)")]),
    ]
    drishti_targets = ["Sun", "Mars", "Jupiter", "Saturn", "Rahu", "Ketu"]
    for p1, angles in drishti_rules:
        for p2 in drishti_targets:
            if p1 == p2:
                continue
            for ang, lbl in angles:
                res_d = _eval_aspect_item("D1", p1, p2, ang, lbl, 3.0, False)
                if res_d:
                    d1_aspects.append(res_d)

    d1_aspects.sort(key=lambda x: x["orb"])

    # H4 быстрые градусные аспекты (орб <= 2.0°): Солнце, Меркурий, Венера к медленным/узлам и друг к другу
    h4_aspects = []
    h4_fast = ["Sun", "Mercury", "Venus"]
    h4_slow_targets = ["Mars", "Jupiter", "Saturn", "Rahu", "Ketu"]
    for pf in h4_fast:
        for pt in h4_slow_targets:
            res_0 = _eval_aspect_item("H4", pf, pt, 0.0, "0° (Соед.)", 2.0, True)
            if res_0:
                h4_aspects.append(res_0)
            if pt not in ("Rahu", "Ketu"):
                res_180 = _eval_aspect_item("H4", pf, pt, 180.0, "180° (Оппоз.)", 2.0, True)
                if res_180:
                    h4_aspects.append(res_180)
    for pf1, pf2 in [("Sun", "Mercury"), ("Sun", "Venus"), ("Mercury", "Venus")]:
        res_ff = _eval_aspect_item("H4", pf1, pf2, 0.0, "0° (Соед.)", 2.0, True)
        if res_ff:
            h4_aspects.append(res_ff)

    h4_aspects.sort(key=lambda x: x["orb"])

    # 4. Смены знака Навамши (D9) у Солнца, Венеры, Меркурия (слой H4)
    d9_switches = []
    for code in ("Sun", "Venus", "Mercury"):
        b_d9 = _find_next_boundary_ut(t_ut, code, 30.0 / 9.0, 0.125, 25.0, flags)
        if b_d9:
            curr_s_i = b_d9["curr_idx"] % 12
            next_s_i = b_d9["next_idx"] % 12
            d9_switches.append({
                "planet": PLANET_NAMES_RU[code],
                "curr_d9": ZODIAC_SIGNS[curr_s_i],
                "next_d9": ZODIAC_SIGNS[next_s_i],
                "next_d9_lord": PLANET_NAMES_RU.get(ZODIAC_SIGN_LORDS[next_s_i], ZODIAC_SIGN_LORDS[next_s_i]),
                "dt_str": b_d9["dt_msk"].strftime("%d.%m %H:%M"),
                "dt_full": b_d9["dt_msk"].strftime("%d.%m.%Y %H:%M"),
                "hours_left": b_d9["hours_left"],
                "retro_mark": " (↩ ретро)" if b_d9["is_retro"] else ""
            })
    d9_switches.sort(key=lambda x: x["hours_left"])

    # 5. Макро-границы Солнца (D1) и крупные границы Луны (H4)
    sun_sign_b = _find_next_boundary_ut(t_ut, "Sun", 30.0, 0.5, 35.0, flags)
    sun_nak_b = _find_next_boundary_ut(t_ut, "Sun", 360.0 / 27.0, 0.25, 16.0, flags)
    moon_sign_b = _find_next_boundary_ut(t_ut, "Moon", 30.0, 0.05, 4.0, flags)
    moon_nak_b = _find_next_boundary_ut(t_ut, "Moon", 360.0 / 27.0, 0.04, 2.5, flags)

    sun_markers = {
        "sign_ingress": (
            f"{SIGNS_RU[sun_sign_b['curr_idx']]} ➔ {SIGNS_RU[sun_sign_b['next_idx']]} ({sun_sign_b['dt_msk'].strftime('%d.%m.%Y %H:%M')})"
            if sun_sign_b else "—"
        ),
        "nak_ingress": (
            f"{NAKSHATRAS_RU[sun_nak_b['curr_idx']]} ➔ {NAKSHATRAS_RU[sun_nak_b['next_idx']]} ({sun_nak_b['dt_msk'].strftime('%d.%m.%Y %H:%M')})"
            if sun_nak_b else "—"
        ),
    }
    moon_markers = {
        "sign_ingress": (
            f"{SIGNS_RU[moon_sign_b['curr_idx']]} ➔ {SIGNS_RU[moon_sign_b['next_idx']]} ({moon_sign_b['dt_msk'].strftime('%d.%m %H:%M')})"
            if moon_sign_b else "—"
        ),
        "nak_ingress": (
            f"{NAKSHATRAS_RU[moon_nak_b['curr_idx']]} ➔ {NAKSHATRAS_RU[moon_nak_b['next_idx']]} ({moon_nak_b['dt_msk'].strftime('%d.%m %H:%M')})"
            if moon_nak_b else "—"
        ),
    }

    # 6. Стационары в ближайшем окне (-3 .. +14 дней)
    stat_near = scan_stationarity_in_range(dt_utc - timedelta(days=3), dt_utc + timedelta(days=14))
    stat_markers = [
        f"{s['planet'].split(' ')[0]} ({s['direction']}, {s['start_local'].strftime('%d.%m')}–{s['end_local'].strftime('%d.%m')})"
        for s in stat_near
    ]

    return {
        "timestamp_msk": dt_msk_str,
        "slow_ak": slow_ak,
        "slow_amk": slow_amk,
        "slow_rel": slow_rel,
        "rahu_above_slow": rahu_above_slow,
        "d1_aspects": d1_aspects,
        "h4_aspects": h4_aspects,
        "d9_switches": d9_switches,
        "sun_markers": sun_markers,
        "moon_markers": moon_markers,
        "stat_markers": stat_markers,
    }


def _render_senior_panel_html(ctx, mode="screen", ctx_end=None):
    """Компактная двухстрочная панель Старшего контекста (Фон D1 + Свинг H4) для экрана и печати A4."""
    s_ak = ctx["slow_ak"]
    s_amk = ctx["slow_amk"]
    s_rel = ctx["slow_rel"]

    slow_shift_note = ""
    if ctx_end:
        e_ak = ctx_end["slow_ak"]["ru"]
        e_amk = ctx_end["slow_amk"]["ru"]
        if (e_ak, e_amk) != (s_ak["ru"], s_amk["ru"]):
            slow_shift_note = f" (к концу периода ➔ Slow AK: {e_ak} / AmK: {e_amk})"

    rahu_flag = f" | {ctx['rahu_above_slow']}" if ctx.get("rahu_above_slow") else ""

    if ctx["d1_aspects"]:
        d1_asp_str = " • ".join([
            f"<b>{a['pair']}</b> ({a['orb']}° {a['vector']}, пик {a['first_peak']})"
            for a in ctx["d1_aspects"][:4]
        ])
    else:
        d1_asp_str = "Точных мунданных аспектов в орбе ≤ 3.0° нет"

    if ctx["h4_aspects"]:
        h4_asp_str = " • ".join([
            f"<b>{a['pair']}</b> ({a['orb']}° {a['vector']}, пик {a['first_peak']})"
            for a in ctx["h4_aspects"][:4]
        ])
    else:
        h4_asp_str = "Быстрых аспектов в орбе ≤ 2.0° нет"

    d9_str = " • ".join([
        f"{x['planet']}: {x['curr_d9']} ➔ <b>{x['next_d9']}</b> ({x['dt_str']}){x['retro_mark']}"
        for x in ctx["d9_switches"]
    ]) or "—"

    stat_str = " • ".join(ctx["stat_markers"]) if ctx["stat_markers"] else "нет в ближайшие 14 дн."

    if mode == "print":
        return f"""
        <div style="border:1.5px solid #0369a1; border-radius:6px; padding:7px 10px; margin-bottom:10px; background:#f8fafc; font-size:9.3pt; line-height:1.38; color:#0f172a;">
            <div style="font-weight:800; color:#0369a1; margin-bottom:4px; text-transform:uppercase;">🔭 Старший контекст XAUUSD (D1 / H4) на {ctx['timestamp_msk']} МСК</div>
            <div style="margin-bottom:3px;">
                <b>Фон D1 / W1 (без Луны):</b> Slow AK = <b>{s_ak['ru']}</b> ({s_ak['sign']} {s_ak['dms']}, D9: {s_ak['d9_sign']}) &nbsp;|&nbsp;
                Slow AmK = <b>{s_amk['ru']}</b> ({s_amk['sign']} {s_amk['dms']}, D9: {s_amk['d9_sign']}) &nbsp;|&nbsp;
                {s_rel['title']} ({s_rel['forward']}-й д.){rahu_flag}{slow_shift_note}<br>
                <b>Мунданные аспекты D1 (≤3°):</b> {d1_asp_str} &nbsp;|&nbsp; <b>Солнце:</b> накш. {ctx['sun_markers']['nak_ingress']} &nbsp;|&nbsp; <b>Стационары:</b> {stat_str}
            </div>
            <div style="border-top:1px dashed #cbd5e1; padding-top:3px;">
                <b>Свинг H4 (1–3 дн.):</b> {h4_asp_str}<br>
                <b>Смена D9 (Солнце/Венера/Меркурий):</b> {d9_str} &nbsp;|&nbsp; <b>Луна (знак):</b> {ctx['moon_markers']['sign_ingress']}
            </div>
        </div>"""

    rahu_flag_html = f" &nbsp;<span style='background:#dc2626; color:#fff; padding:1px 6px; border-radius:4px; font-size:0.8em; font-weight:700;'>{ctx['rahu_above_slow']}</span>" if ctx.get("rahu_above_slow") else ""
    return f"""<div class="custom-metric-box" style="border-left:5px solid #38bdf8; padding:15px 18px; margin-bottom:14px;">
<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; margin-bottom:8px;">
<div class="widget-title" style="margin:0; font-size:1.02em !important;">🔭 СТАРШИЙ КОНТЕКСТ XAUUSD (D1 / H4)</div>
<span style="color:#94a3b8; font-size:0.84em;">Срез: <b style="color:#f8fafc;">{ctx['timestamp_msk']} МСК</b>{slow_shift_note}</span>
</div>
<div style="padding:8px 11px; background:rgba(56,189,248,0.08); border-radius:8px; margin-bottom:8px; font-size:0.9em; line-height:1.5;">
<div><b style="color:#38bdf8;">Фон D1 / W1 (волна 5–20 дн.):</b> Slow AK = <b>{s_ak['ru']}</b> ({s_ak['sign']} {s_ak['dms']}, D9: {s_ak['d9_sign']}) &nbsp;|&nbsp; Slow AmK = <b>{s_amk['ru']}</b> ({s_amk['sign']} {s_amk['dms']}, D9: {s_amk['d9_sign']}) &nbsp;|&nbsp; <span style="color:#c4b5fd;">{s_rel['title']}</span>{rahu_flag_html}</div>
<div style="color:#cbd5e1; font-size:0.92em; margin-top:3px;"><b>Аспекты D1 (≤3°):</b> {d1_asp_str}</div>
<div style="color:#94a3b8; font-size:0.86em; margin-top:2px;"><b>Солнце:</b> знак {ctx['sun_markers']['sign_ingress']} &nbsp;|&nbsp; накш. {ctx['sun_markers']['nak_ingress']} &nbsp;|&nbsp; <b>Стационары:</b> {stat_str}</div>
</div>
<div style="padding:8px 11px; background:rgba(245,158,11,0.08); border-radius:8px; font-size:0.9em; line-height:1.5;">
<div><b style="color:#f59e0b;">Свинг H4 (волна 1–3 дн.):</b> {h4_asp_str}</div>
<div style="color:#cbd5e1; font-size:0.92em; margin-top:3px;"><b>Смена D9:</b> {d9_str}</div>
<div style="color:#94a3b8; font-size:0.86em; margin-top:2px;"><b>Границы Луны:</b> знак {ctx['moon_markers']['sign_ingress']} &nbsp;|&nbsp; накш. {ctx['moon_markers']['nak_ingress']}</div>
</div>
</div>""".replace("\n", "")


def format_senior_context_text(ctx):
    """Формирует компактный текстовый блок Старшего контекста D1 / H4 для ИИ и лога валидации."""
    s_ak = ctx["slow_ak"]
    s_amk = ctx["slow_amk"]
    lines = [
        f"СТАРШИЙ КОНТЕКСТ XAUUSD (D1 / H4) на {ctx['timestamp_msk']} МСК:",
        f"- Фон D1 — Slow AK (без Луны): {s_ak['ru']} ({s_ak['sign']} {s_ak['dms']}, D9: {s_ak['d9_sign']}, {s_ak['motion']}) | Slow AmK: {s_amk['ru']} ({s_amk['sign']} {s_amk['dms']}, D9: {s_amk['d9_sign']}, {s_amk['motion']}) | Геометрия: {ctx['slow_rel']['title']} ({ctx['slow_rel']['forward']}-й д.)" + (f" | {ctx['rahu_above_slow']}" if ctx.get("rahu_above_slow") else ""),
        f"- Макро-маркеры D1: Солнце знак {ctx['sun_markers']['sign_ingress']} | Солнце накш. {ctx['sun_markers']['nak_ingress']} | Стационары: {', '.join(ctx['stat_markers']) if ctx['stat_markers'] else 'нет'}",
        "- Мунданные аспекты D1 (орб <= 3.0°):"
    ]
    if ctx["d1_aspects"]:
        for a in ctx["d1_aspects"]:
            lines.append(f"  * {a['pair']} | орб {a['orb']}° | {a['vector']} | {a['period']}")
    else:
        lines.append("  * Нет точных аспектов в орбе <= 3.0°.")

    lines.append("- Быстрые аспекты H4 (орб <= 2.0°):")
    if ctx["h4_aspects"]:
        for a in ctx["h4_aspects"]:
            lines.append(f"  * {a['pair']} | орб {a['orb']}° | {a['vector']} | {a['period']}")
    else:
        lines.append("  * Нет быстрых аспектов в орбе <= 2.0°.")

    d9_line = "; ".join([
        f"{x['planet']} {x['curr_d9']}->{x['next_d9']} ({x['dt_full']}){x['retro_mark']}"
        for x in ctx["d9_switches"]
    ])
    lines.append(f"- Ближайшие смены D9 (H4): {d9_line}")
    lines.append(f"- Границы Луны (H4): знак {ctx['moon_markers']['sign_ingress']} | накш. {ctx['moon_markers']['nak_ingress']}")
    return "\n".join(lines)


t1, t2, t3, t4 = st.tabs(["📊 ПРЯМОЙ ЭФИР", "📅 ПЛАНИРОВЩИК И СИНТЕЗ", "⚡ ГАНДАНТЫ", "👤 ТРАНЗИТЫ"])

@st.cache_data(ttl=180, show_spinner=False)
def _get_live_snapshot(y, m, d, hh, mm_bucket):
    dt_u = datetime(y, m, d, hh, mm_bucket)
    t_obj = ts.utc(y, m, d, hh, mm_bucket)
    df_now = get_planet_data(t_obj)
    lunar_now = get_lunar_full_data(t_obj)
    next_nak_now = get_next_nakshatra_transition(dt_u)
    stat_win_now = scan_stationarity_in_range(dt_u - timedelta(days=3), dt_u + timedelta(days=7))
    rots_now = find_rotations(dt_u)
    senior_now = calculate_senior_context_cached(y, m, d, hh, mm_bucket)
    return df_now, lunar_now, next_nak_now, stat_win_now, rots_now, senior_now


with t1:
    now_u = datetime.utcnow().replace(second=0, microsecond=0)
    mm_bucket = (now_u.minute // 3) * 3
    df_n, l, next_nak, live_stat_windows, rots_for_ai, senior_now = _get_live_snapshot(
        now_u.year, now_u.month, now_u.day, now_u.hour, mm_bucket
    )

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

    st.markdown(_render_senior_panel_html(senior_now, mode="screen"), unsafe_allow_html=True)

    with st.expander("📐 Детализация старшего контекста D1 / H4 и историческая проверка XAUUSD"):
        st_tab1, st_tab2, st_tab3 = st.tabs([
            "🌍 Мунданные аспекты D1 / H4",
            "🔄 Смены D9 и макро-границы",
            "🕰️ Исторический срез (валидация XAUUSD)"
        ])
        with st_tab1:
            all_asp = senior_now["d1_aspects"] + senior_now["h4_aspects"]
            if all_asp:
                asp_df = pd.DataFrame([
                    {
                        "Слой": a["layer"],
                        "Мунданный аспект": a["pair"],
                        "Орб": f"{a['orb']}°",
                        "Вектор": a["vector"],
                        "Окно и точный пик (МСК)": a["period"]
                    }
                    for a in all_asp
                ])
                st.dataframe(asp_df, use_container_width=True, hide_index=True)
            else:
                st.caption("Точных мунданных аспектов в рабочих орбах D1 (≤3.0°) и H4 (≤2.0°) сейчас нет.")

        with st_tab2:
            d9_df = pd.DataFrame([
                {
                    "Планета": x["planet"],
                    "Текущий D9": x["curr_d9"],
                    "Следующий D9": f"{x['next_d9']} (упр. {x['next_d9_lord']}){x['retro_mark']}",
                    "Точный переход (МСК)": x["dt_full"],
                    "Осталось (ч)": x["hours_left"]
                }
                for x in senior_now["d9_switches"]
            ])
            st.dataframe(d9_df, use_container_width=True, hide_index=True)
            st.caption(
                f"☀️ **Солнце (D1):** смена знака — {senior_now['sun_markers']['sign_ingress']} | "
                f"смена накшатры — {senior_now['sun_markers']['nak_ingress']}"
            )
            st.caption(
                f"🌙 **Луна (H4):** смена знака — {senior_now['moon_markers']['sign_ingress']} | "
                f"смена накшатры — {senior_now['moon_markers']['nak_ingress']}"
            )

        with st_tab3:
            st.caption("Прогон прошлых разворотов и сильных свингов XAUUSD на H4 / D1 для эмпирической проверки пар планет и орбов.")
            with st.form("senior_hist_check_form"):
                hc_d, hc_t, hc_b = st.columns([1.0, 0.9, 1.1])
                with hc_d:
                    sh_date = st.date_input(
                        "Дата разворота XAUUSD (МСК)",
                        value=(datetime.now() - timedelta(days=7)).date(),
                        min_value=datetime(2015, 1, 1).date(),
                        max_value=datetime(2035, 12, 31).date(),
                        key="senior_hist_date"
                    )
                with hc_t:
                    sh_time = st.time_input("Время (МСК)", value=time(12, 0), step=60, key="senior_hist_time")
                with hc_b:
                    st.markdown("<div style='height:27px;'></div>", unsafe_allow_html=True)
                    run_sh = st.form_submit_button("🔍 Снять срез D1 / H4", use_container_width=True)

            if run_sh:
                sh_dt_msk = datetime.combine(sh_date, sh_time)
                msk_off = _resolve_tz_offset(sh_dt_msk.strftime("%Y-%m-%d"), sh_dt_msk.strftime("%H:%M"), "Europe/Moscow", 3.0)
                sh_dt_utc = sh_dt_msk - timedelta(hours=msk_off)
                st.session_state["senior_hist_ctx"] = calculate_senior_context_cached(
                    sh_dt_utc.year, sh_dt_utc.month, sh_dt_utc.day, sh_dt_utc.hour, sh_dt_utc.minute
                )

            if "senior_hist_ctx" in st.session_state:
                h_ctx = st.session_state["senior_hist_ctx"]
                st.markdown(_render_senior_panel_html(h_ctx, mode="screen"), unsafe_allow_html=True)
                h_all_asp = h_ctx["d1_aspects"] + h_ctx["h4_aspects"]
                if h_all_asp:
                    st.dataframe(pd.DataFrame([
                        {
                            "Слой": a["layer"],
                            "Мунданный аспект": a["pair"],
                            "Орб": f"{a['orb']}°",
                            "Вектор": a["vector"],
                            "Окно и пик (МСК)": a["period"]
                        }
                        for a in h_all_asp
                    ]), use_container_width=True, hide_index=True)
                st.code(format_senior_context_text(h_ctx), language="text")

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
<div class="widget-title" style="margin:0;">📐 ГЕОМЕТРИЯ КАРАК (АК ↔ AmK)</div>
<div style="color:#8b5cf6; font-weight:bold; font-size:1.05em;">{rel_now['title']} • AmK в {rel_now['forward']}-м доме от АК</div>
</div>
{parivartana_block}
{yuddha_block}
</div>"""
    st.markdown(sambandha_html.replace('\n', ''), unsafe_allow_html=True)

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

                    ak_info = f"{ak_now['Planet']} ({ak_now['SpeedLabel']}) в {ZODIAC_SIGNS[int(ak_now['Lon']/30) % 12]} {deg_to_dms(ak_now['Deg'])}, накшатра {NAKSHATRAS[int(ak_now['Lon']/(360/27))%27]}"
                    amk_info = f"{amk_now['Planet']} ({amk_now['SpeedLabel']}) в {ZODIAC_SIGNS[int(amk_now['Lon']/30) % 12]} {deg_to_dms(amk_now['Deg'])}, накшатра {NAKSHATRAS[int(amk_now['Lon']/(360/27))%27]}"
                    sun_info = f"Солнце ({sun_row['SpeedLabel']}) в {ZODIAC_SIGNS[int(sun_row['Lon']/30) % 12]} {deg_to_dms(sun_row['Deg'])}, накшатра {NAKSHATRAS[int(sun_row['Lon']/(360/27))%27]}"
                    moon_info = f"Луна в {ZODIAC_SIGNS[int(moon_row['Lon']/30) % 12]} {deg_to_dms(moon_row['Deg'])}, накшатра {l['nak']} ({l['nak_profile']['type']})"

                    prompt = f"""
Ты — институциональный квантовый трейдер и финансовый астролог, специализирующийся исключительно на золоте (XAUUSD).
Составь строгий, профессиональный торговый отчет без лишней воды и метафор.

Входные астрометрические параметры:
1. ЛУНА: {moon_info}. Освещенность: {int(l['illum'])}%. Торговый характер накшатры: {l['nak_profile']['behavior']}
2. СОЛНЦЕ (Главный управитель физического Золота): {sun_info}.
3. ATMAKARAKA (АК - генеральный вектор рынка): {ak_info}.
4. AMATYAKARAKA (AmK - механика толпы и реализация): {amk_info}.
   * Взаимное положение АК ↔ AmK: {rel_now['title']} (AmK в {rel_now['forward']}-м доме от АК).
5. РАХУ (Спекулятивный леверидж, аномалии и ложные пробои): В знаке {ZODIAC_SIGNS[int(rahu_row['Lon']/30) % 12]}, Статус к каракам: {rahu_row.get('Role', '-')}.
6. САТУРН (Институциональное сопротивление/ликвидность): {sat_row['Planet']} ({sat_row['SpeedLabel']}) в {ZODIAC_SIGNS[int(sat_row['Lon']/30) % 12]}.
7. {format_senior_context_text(senior_now)}

Структура ответа (строгие bullet-points, сверху вниз D1 → H4 → M15):
• Старший контекст (D1 / H4): как Slow AK/AmK и сходящиеся мунданные аспекты задают каркас свинга и тренда XAUUSD.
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

    st.subheader("🐉 Раху (True Node)")
    ra_val = df_n[df_n['Planet'] == 'Rahu'].iloc[0]
    wr1, wr2 = st.columns([1, 2])
    with wr1:
        st.markdown(f'<div class="custom-metric-box" style="border-color:#ff4b4b;"><div class="widget-title">ТЕКУЩИЙ РАХУ</div>{format_cell(ra_val, live_stat_windows)}</div>', unsafe_allow_html=True)
    with wr2:
        st.markdown("""<div class="custom-metric-box" style="border-color:rgba(255,75,75,0.45); line-height:1.6;"><div class="widget-title" style="color:#fca5a5 !important;">ТОЧКА АНОМАЛИЙ И СПЕКУЛЯЦИЙ</div><b>Ингрессии Раху (Фактор золота и спекуляций):</b><br>• Рыбы: до 18.05.2025<br>• <b style='color:#38bdf8;'>Водолей: с 18.05.2025 по 05.12.2026</b><br>• Козерог: с 05.12.2026<br><span style="font-size:0.88em; color:#cbd5e1;">Если Раху выше АК/AmK по обратному градусу — рынок склонен к резким новостным шпилькам и ложным выносам уровней.</span></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.subheader("👑 Основные Караки и Статусы")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f'<div class="custom-metric-box"><div class="widget-title">💎 ATMAKARAKA (АК)</div>{format_cell(df_n.iloc[0], live_stat_windows)}</div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="custom-metric-box"><div class="widget-title">🥈 AMATYAKARAKA (AmK)</div>{format_cell(df_n.iloc[1], live_stat_windows)}</div>', unsafe_allow_html=True)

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
<div><small style="color:#94a3b8; font-weight:700;">АК</small><br>{format_cell(r['ak'], live_stat_windows)}</div>
<div><small style="color:#94a3b8; font-weight:700;">AmK</small><br>{format_cell(r['amk'], live_stat_windows)}</div>
</div>
</div>"""
        with (rc1 if is_past else rc2):
            st.markdown(rot_card.replace('\n', ''), unsafe_allow_html=True)

    st.subheader("📋 Таблица статусов и скоростей планет")
    df_v = df_n.copy()
    df_v['Детализация'] = df_v.apply(lambda r: format_cell(r, live_stat_windows), axis=1)
    st.write(df_v[['Role', 'Planet', 'SpeedLabel', 'Deg', 'Детализация']].to_html(escape=False, index=False).replace('\n', ''), unsafe_allow_html=True)


with t2:
    st.subheader("⚙️ Сетка планирования ротаций и XAUUSD-диагностика")
    cx, cy, cz = st.columns([1, 1, 1.3])
    with cx:
        ds = st.date_input("Начало", datetime.now())
        ts_i = st.time_input("Старт", time(0, 0))
    with cy:
        de = st.date_input("Конец", datetime.now() + timedelta(days=2))
        te_i = st.time_input("Финиш", time(23, 59))
    with cz:
        print_variant = st.selectbox(
            "🖨️ Формат печатной версии (PDF / А4 Альбом)",
            [
                "Вид 2: Укрупнённая сетка ротаций + срез D9, лунные накшатры и заметки (Основной)",
                "Вид 1: Рабочие карточки ротаций + срез D9 и заметки",
                "Вид 3: Рабочие листы Battle-Plan + приложения в конце"
            ]
        )

    if st.button("🚀 ПОСТРОИТЬ ТАБЛИЦУ РОТАЦИЙ И СГЕНЕРИРОВАТЬ ОТЧЕТ"):
        status_text = st.empty()
        p_bar = st.empty()
        status_text.markdown("⏳ **Синхронизация с эфемеридами, расчет самбандх, кинематики, стационаров и накшатр...**")

        s_u = datetime.combine(ds, ts_i) - timedelta(hours=3)
        e_u = datetime.combine(de, te_i) - timedelta(hours=3)
        results = []
        curr = s_u
        last_p = ""
        prev_ak_row = None

        total_sec = (e_u - s_u).total_seconds()
        step_min = 3
        total_steps = max(int(total_sec / (step_min * 60)), 1)
        current_step = 0
        days_ru = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]

        nak_timeline = scan_nakshatras_in_range(s_u, e_u)
        stat_timeline = scan_stationarity_in_range(s_u, e_u)
        senior_start = calculate_senior_context_cached(s_u.year, s_u.month, s_u.day, s_u.hour, s_u.minute)
        senior_end = calculate_senior_context_cached(e_u.year, e_u.month, e_u.day, e_u.hour, e_u.minute)

        while curr < e_u:
            t_ev = ts.utc(curr.year, curr.month, curr.day, curr.hour, curr.minute)
            df_ev = get_planet_data(t_ev)

            new_p = f"{df_ev.iloc[0]['Planet']}-{df_ev.iloc[1]['Planet']}"
            if new_p != last_p:
                ak_p = df_ev.iloc[0]
                amk_p = df_ev.iloc[1]
                sun = df_ev[df_ev['Planet'] == 'Sun'].iloc[0]
                moon = df_ev[df_ev['Planet'] == 'Moon'].iloc[0]
                rahu = df_ev[df_ev['Planet'] == 'Rahu'].iloc[0]
                local_dt = curr + timedelta(hours=3)

                rel_info = get_mutual_relation(ak_p['Lon'], amk_p['Lon'])
                is_pari = check_karaka_parivartana(ak_p['Planet'], ak_p['Lon'], amk_p['Planet'], amk_p['Lon'])
                is_yud, yud_diff = check_karaka_yuddha(ak_p['Deg'], amk_p['Deg'])

                if prev_ak_row is not None:
                    dyn_info = classify_rotation_dynamics(
                        ak_p['Planet'], ak_p['Speed'], prev_ak_row['Planet'], prev_ak_row['Speed'],
                        ak_p.get('SpeedCode', 'D'), prev_ak_row.get('SpeedCode', 'D')
                    )
                    is_transition = True
                else:
                    dyn_info = classify_rotation_dynamics(
                        ak_p['Planet'], ak_p['Speed'], amk_p['Planet'], amk_p['Speed'],
                        ak_p.get('SpeedCode', 'D'), amk_p.get('SpeedCode', 'D')
                    )
                    is_transition = False

                briefing = build_xau_briefing_4steps(df_ev, ak_p, amk_p, rel_info, is_pari, is_yud, dyn_info)

                dt_str = f"{local_dt.strftime('%d.%m.%Y')} ({days_ru[local_dt.weekday()]}) {local_dt.strftime('%H:%M')} МСК"
                dt_block = f"""<div style="font-size:0.95em; line-height:1.25;"><b class="dt-date" style="color:#ffffff;">{local_dt.strftime("%d.%m.%Y")}</b> <span class="dt-day" style="color:#94a3b8;">({days_ru[local_dt.weekday()]})</span><br><b class="dt-time" style="color:#38bdf8; font-size:1.1em;">{local_dt.strftime("%H:%M")} МСК</b></div>"""

                pari_html = ""
                if is_pari:
                    pari_html = """<div style="margin-top:5px; padding:3px 5px; background:rgba(16,185,129,0.18); border-left:3px solid #10b981; border-radius:3px;"><span style="background:#10b981; color:#000; padding:1px 5px; border-radius:3px; font-weight:800; font-size:0.78em;">👑 ПАРИВАРТХАНА</span><br><span class="vec-desc" style="font-size:0.82em; color:#e2e8f0;">Обмен знаками АК и AmK</span></div>"""

                yud_html = ""
                if is_yud:
                    yud_html = f"""<div style="margin-top:5px; padding:3px 5px; background:rgba(239,68,68,0.2); border-left:3px solid #ef4444; border-radius:3px;"><span style="background:#ef4444; color:#fff; padding:1px 5px; border-radius:3px; font-weight:800; font-size:0.78em;">⚔️ KARAKA YUDDHA (Δ {deg_to_dms(yud_diff)})</span><br><span class="vec-desc" style="font-size:0.82em; color:#fca5a5;">Вынос стопов в обе стороны</span></div>"""

                rel_block = f"""<div style="margin-top:6px; padding-top:5px; border-top:1px dashed rgba(148,163,184,0.4); font-size:0.88em; line-height:1.3;"><span style="background:#7c3aed; color:white; padding:2px 6px; border-radius:4px; font-weight:bold; font-size:0.84em;">{rel_info['title']}</span><br><span class="vec-desc" style="color:#cbd5e1; font-size:0.84em;">AmK в {rel_info['forward']}-м доме от АК</span>{pari_html}{yud_html}</div>"""
                dt_and_vec_block = f"{dt_block}{rel_block}"

                results.append({
                    "⏱️ Дата / Время": dt_block,
                    "🎯 Вектор XAUUSD (АК ↔ AmK)": rel_block,
                    "_dt_and_vec": dt_and_vec_block,
                    "💎 АК": format_cell(ak_p, stat_timeline),
                    "🥈 AmK": format_cell(amk_p, stat_timeline),
                    "☀️ Солнце": format_cell(sun, stat_timeline),
                    "🌙 Луна": format_cell(moon, stat_timeline),
                    "🐉 Раху": format_cell(rahu, stat_timeline),
                    "_is_transition": is_transition,
                    "_dyn_info": dyn_info,
                    "_briefing": briefing,
                    "_dt_str": dt_str,
                    "_local_dt": local_dt,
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
        st.session_state['planner_results'] = results
        st.session_state['nak_timeline'] = nak_timeline
        st.session_state['stat_timeline'] = stat_timeline

        if results:
            end_local_dt = e_u + timedelta(hours=3)
            for idx_r, r_item in enumerate(results):
                r_start = r_item["_local_dt"]
                r_end = results[idx_r + 1]["_local_dt"] if idx_r + 1 < len(results) else end_local_dt
                changes_here = []
                for k_n in range(1, len(nak_timeline)):
                    ev_n = nak_timeline[k_n]
                    in_window = (r_start <= ev_n["dt"] < r_end) if (idx_r + 1 < len(results)) else (r_start <= ev_n["dt"] <= r_end)
                    if in_window:
                        changes_here.append({
                            "dt": ev_n["dt"],
                            "prev_nak": nak_timeline[k_n - 1]["nakshatra"],
                            "next_nak": ev_n["nakshatra"],
                            "lord": ev_n["lord"],
                            "type": ev_n["profile"]["type"],
                            "behavior": ev_n["profile"]["behavior"]
                        })
                r_item["_nak_changes"] = changes_here

            screen_rows = ""
            print_v2_rows = ""
            print_v1_cards = ""
            print_v3_cards = ""

            for r in results:
                dyn = r['_dyn_info']
                br = r['_briefing']
                d9_i = br['d9_res']

                ak_d9 = d9_i["ak_d9"]
                amk_d9 = d9_i["amk_d9"]
                rahu_d9 = d9_i["rahu_d9"]
                ak_d9_lord_ru = PLANET_NAMES_RU.get(ak_d9.get("d9_lord", ""), ak_d9.get("d9_lord", "—"))
                amk_d9_lord_ru = PLANET_NAMES_RU.get(amk_d9.get("d9_lord", ""), amk_d9.get("d9_lord", "—"))
                rahu_d9_lord_ru = PLANET_NAMES_RU.get(d9_i["rahu_d9_lord"], d9_i["rahu_d9_lord"])
                rahu_lord_d9_sign = d9_i["rahu_lord_d9_info"].get("d9_sign", "—")

                d9_alerts = []
                if d9_i.get("ak_rahu_same_d9"):
                    d9_alerts.append(f"⚠️ Узел D9: АК + Раху в одном знаке ({rahu_d9.get('d9_sign', '—')})")
                if d9_i.get("moon_rahu_same_d9"):
                    d9_alerts.append(f"⚠️ Узел D9: Луна + Раху в одном знаке ({rahu_d9.get('d9_sign', '—')})")

                d9_alert_screen = f" &nbsp;|&nbsp; <b style='color:#fca5a5;'>{' • '.join(d9_alerts)}</b>" if d9_alerts else ""
                d9_alert_print = f" &nbsp;|&nbsp; <b style='color:#991b1b;'>{' • '.join(d9_alerts)}</b>" if d9_alerts else ""

                d9_fact_screen = (
                    f"<b>🧭 Навамша (D9):</b> АК — <b>{ak_d9.get('d9_sign', '—')}</b> (упр. {ak_d9_lord_ru}) &nbsp;|&nbsp; "
                    f"AmK — <b>{amk_d9.get('d9_sign', '—')}</b> (упр. {amk_d9_lord_ru}) &nbsp;|&nbsp; "
                    f"Раху — <b>{rahu_d9.get('d9_sign', '—')}</b> (диспозитор: {rahu_d9_lord_ru}, в D9 знак {rahu_lord_d9_sign}){d9_alert_screen}"
                )
                d9_fact_print = (
                    f"<b>🧭 Навамша (D9):</b> АК — <b>{ak_d9.get('d9_sign', '—')}</b> (упр. {ak_d9_lord_ru}) &nbsp;|&nbsp; "
                    f"AmK — <b>{amk_d9.get('d9_sign', '—')}</b> (упр. {amk_d9_lord_ru}) &nbsp;|&nbsp; "
                    f"Раху — <b>{rahu_d9.get('d9_sign', '—')}</b> (диспозитор: {rahu_d9_lord_ru}, в D9 знак {rahu_lord_d9_sign}){d9_alert_print}"
                )

                ak_ru = PLANET_NAMES_RU.get(r['_raw_ak_planet'], r['_raw_ak_planet'])
                amk_ru = PLANET_NAMES_RU.get(r['_raw_amk_planet'], r['_raw_amk_planet'])
                dyn_desc_tail = f" — {dyn['desc']}" if dyn.get("desc") else ""

                if r['_is_transition']:
                    screen_rows += f"""<tr style="background:{dyn['bg_rgba']}; border-left:4px solid {dyn['color']};"><td colspan="6" style="padding:9px 10px; font-size:0.86rem; color:#f8fafc;"><b style="color:{dyn['color']};">{dyn['badge']}</b> &nbsp;|&nbsp; <b>{dyn['title']}</b>{dyn_desc_tail}<br><span style="color:#cbd5e1; font-size:0.82rem;">{d9_fact_screen}</span></td></tr>"""
                else:
                    screen_rows += f"""<tr style="background:rgba(56,189,248,0.10); border-left:4px solid #38bdf8;"><td colspan="6" style="padding:9px 10px; font-size:0.85rem; color:#f8fafc;"><b style="color:#38bdf8;">📍 СТАРТОВЫЙ СРЕЗ ПЕРИОДА</b> &nbsp;|&nbsp; АК: <b>{ak_ru}</b> • AmK: <b>{amk_ru}</b><br><span style="color:#cbd5e1; font-size:0.82rem;">{d9_fact_screen}</span></td></tr>"""

                row_cells_6 = f"""<td class="col-dt" style="width:16%;">{r['_dt_and_vec']}</td><td>{r['💎 АК']}</td><td>{r['🥈 AmK']}</td><td>{r['☀️ Солнце']}</td><td>{r['🌙 Луна']}</td><td>{r['🐉 Раху']}</td>"""
                screen_rows += f"""<tr style="border-bottom:1px solid rgba(255,255,255,0.12);">{row_cells_6}</tr>"""

                nak_print_v2_rows = ""
                nak_cards_html = ""
                for nc in r.get("_nak_changes", []):
                    screen_rows += f"""<tr style="background:rgba(245,158,11,0.10); border-left:4px solid #f59e0b;"><td colspan="6" style="padding:7px 10px; font-size:0.84rem; color:#f1f5f9;"><b>🌙 Смена лунной накшатры в {nc['dt'].strftime('%H:%M')} ({nc['dt'].strftime('%d.%m')}):</b> {nc['prev_nak']} ➔ <b style="color:#38bdf8;">{nc['next_nak']}</b> (Управитель: {nc['lord']}) &nbsp;|&nbsp; <span style="color:#f59e0b; font-weight:600;">{nc['type']}</span> — {nc['behavior']}</td></tr>"""
                    nak_print_v2_rows += f"""<tr style="background:#eff6ff;"><td colspan="6" style="padding:5px 7px;"><b>🌙 Смена лунной накшатры в {nc['dt'].strftime('%H:%M')} ({nc['dt'].strftime('%d.%m')}):</b> {nc['prev_nak']} ➔ <b>{nc['next_nak']}</b> (Управитель: {nc['lord']}) &nbsp;|&nbsp; <b style="color:#92400e;">{nc['type']}</b> — {nc['behavior']}</td></tr>"""
                    nak_cards_html += f"""<div style="margin-top:6px; padding:5px 8px; background:#eff6ff; border-left:3px solid #0369a1; font-size:9.8pt; color:#0f172a;"><b>🌙 В {nc['dt'].strftime('%H:%M')} ({nc['dt'].strftime('%d.%m')}) смена лунной накшатры:</b> {nc['prev_nak']} ➔ <b>{nc['next_nak']}</b> (Упр.: {nc['lord']}) — <b>{nc['type']}:</b> {nc['behavior']}</div>"""

                # Печать — Вид 2 (6 широких колонок, Вектор внутри Дата/Время, факты D9, лунные накшатры внутри ротации, чистые Заметки)
                if r['_is_transition']:
                    print_v2_rows += f"""<tr style="background:{dyn['print_bg']}; border-left:4px solid {dyn['print_color']};"><td colspan="6"><b style="color:{dyn['print_color']};">{dyn['badge']}</b> &nbsp;|&nbsp; <b>{dyn['title']}</b>{dyn_desc_tail}</td></tr>"""
                else:
                    print_v2_rows += f"""<tr style="background:#f0f9ff; border-left:4px solid #0369a1;"><td colspan="6"><b style="color:#0369a1;">📍 СТАРТОВЫЙ СРЕЗ ПЕРИОДА</b> &nbsp;|&nbsp; АК: <b>{ak_ru}</b> • AmK: <b>{amk_ru}</b></td></tr>"""
                print_v2_rows += f"""<tr>{row_cells_6}</tr>"""
                print_v2_rows += f"""<tr style="background:#f8fafc;"><td colspan="6">{d9_fact_print}</td></tr>"""
                print_v2_rows += nak_print_v2_rows
                print_v2_rows += """<tr><td colspan="6" style="height:36px; border-bottom:1px dashed #64748b; vertical-align:top; padding-top:4px; color:#475569;">✍️ Заметки:</td></tr>"""

                # Печать — Вид 1 (Карточки ротаций без шаблонов)
                rot_label = f"{dyn['badge']} • {dyn['title']}" if r['_is_transition'] else f"📍 СТАРТОВЫЙ СРЕЗ • АК: {ak_ru} / AmK: {amk_ru}"
                print_v1_cards += f"""
                <div class="v1-card">
                    <div class="v1-top">
                        <span>{r['_dt_str']} &nbsp;|&nbsp; {rot_label}</span>
                    </div>
                    <div class="v1-grid">
                        <div class="v1-left">
                            <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                                <div><b>АК:</b> {r['💎 АК']}</div>
                                <div><b>AmK:</b> {r['🥈 AmK']}</div>
                            </div>
                            <div style="margin-top:6px;">{r['🎯 Вектор XAUUSD (АК ↔ AmK)']}</div>
                        </div>
                        <div class="v1-right">
                            <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                                <div><b>Луна:</b> {r['🌙 Луна']}</div>
                                <div><b>Раху:</b> {r['🐉 Раху']}</div>
                            </div>
                            <div class="r-box">{d9_fact_print}</div>
                            {nak_cards_html}
                        </div>
                    </div>
                    <div class="note-box">✍️ Заметки:</div>
                </div>"""

                # Печать — Вид 3 (Рабочие листы Battle-Plan)
                print_v3_cards += f"""
                <div class="v3-card">
                    <div class="v3-title">{r['_dt_str']} &nbsp;|&nbsp; {rot_label}</div>
                    <div class="v3-submeta">АК: {ak_ru} ({br['nak_ak']}, пада {br['pada_ak']}) &nbsp;↔&nbsp; AmK: {amk_ru} ({br['nak_amk']}, пада {br['pada_amk']})</div>
                    <div class="v3-3lines">
                        <div>{d9_fact_print}</div>
                        {nak_cards_html}
                    </div>
                    <div class="v3-handwrite">✍️ Заметки:</div>
                </div>"""

            table_header_6 = """<thead><tr><th style="width:16%;">⏱️ Дата / Время и Вектор (АК ↔ AmK)</th><th>💎 АК</th><th>🥈 AmK</th><th>☀️ Солнце</th><th>🌙 Луна</th><th>🐉 Раху</th></tr></thead>"""
            screen_table_html = f"""<table style="width:100%; border-collapse:collapse; background:rgba(15,23,42,0.45); backdrop-filter:blur(10px);">{table_header_6}<tbody>{screen_rows}</tbody></table>"""
            print_v2_table_html = f"""<table>{table_header_6}<tbody>{print_v2_rows}</tbody></table>"""

            stat_rows_html = ""
            if stat_timeline:
                for st_item in stat_timeline:
                    stat_rows_html += f"""<tr><td><b>{st_item['planet']}</b></td><td style="color:#92400e; font-weight:700;">{st_item['direction']}</td><td style="font-weight:700; color:#0369a1;">{st_item['start_local'].strftime('%d.%m.%Y %H:%M')}</td><td style="font-weight:700; color:#0369a1;">{st_item['end_local'].strftime('%d.%m.%Y %H:%M')}</td><td><b>{st_item['duration']}</b></td><td style="color:#991b1b; font-weight:600;">{st_item['comment']}</td></tr>"""
            else:
                stat_rows_html = """<tr><td colspan="6" style="text-align:center; color:#475569;">В выбранном диапазоне стационарных точек планет не зафиксировано.</td></tr>"""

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
                            <th style="width:24%;">Комментарий</th>
                        </tr>
                    </thead>
                    <tbody>{stat_rows_html}</tbody>
                </table>

                <h3>🪐 Функциональный слой планет (XAUUSD) и слабость в D9</h3>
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
            """

            senior_plan_print_html = _render_senior_panel_html(senior_start, mode="print", ctx_end=senior_end)
            senior_plan_screen_html = _render_senior_panel_html(senior_start, mode="screen", ctx_end=senior_end)

            if print_variant.startswith("Вид 2"):
                main_print_body = f"""
                    <h2>📊 XAUUSD BATTLE-PLAN — ВИД 2 (УКРУПНЁННАЯ ТАБЛИЦА + НАВАМША D9 И ЛУННЫЕ НАКШАТРЫ)</h2>
                    <div style="margin-bottom:8px; color:#1e293b; font-weight:700; font-size:10.5pt;">Диапазон: {ds.strftime('%d.%m.%Y')} — {de.strftime('%d.%m.%Y')}</div>
                    {senior_plan_print_html}
                    {print_v2_table_html}
                    {appendices_html}
                """
            elif print_variant.startswith("Вид 1"):
                main_print_body = f"""
                    <h2>📊 XAUUSD BATTLE-PLAN — ВИД 1 (КАРТОЧКИ РОТАЦИЙ + НАВАМША D9)</h2>
                    <div style="margin-bottom:10px; color:#1e293b; font-weight:700; font-size:11pt;">Диапазон: {ds.strftime('%d.%m.%Y')} — {de.strftime('%d.%m.%Y')}</div>
                    {senior_plan_print_html}
                    {print_v1_cards}
                    {appendices_html}
                """
            else:
                main_print_body = f"""
                    <h2>📊 XAUUSD BATTLE-PLAN — ВИД 3 (РАБОЧИЕ ЛИСТЫ + ПРИЛОЖЕНИЯ В КОНЦЕ)</h2>
                    <div style="margin-bottom:10px; color:#1e293b; font-weight:700; font-size:11pt;">Диапазон: {ds.strftime('%d.%m.%Y')} — {de.strftime('%d.%m.%Y')}</div>
                    {senior_plan_print_html}
                    {print_v3_cards}
                    {appendices_html}
                """

            print_all_html = f"""
            <script>
            function printFullReport() {{
                const win = window.open('', '_blank');
                win.document.write(`<html><head><title>XAUUSD Battle-Plan (Печать / PDF)</title>
                <style>
                    @page {{
                        size: A4 landscape;
                        margin: 7mm 7mm 12mm 7mm;
                        @bottom-left {{
                            content: "JAAC Center • XAUUSD Battle-Plan ({ds.strftime('%d.%m.%Y')} — {de.strftime('%d.%m.%Y')})";
                            font-family: Arial, sans-serif;
                            font-size: 8pt;
                            color: #64748b;
                        }}
                        @bottom-right {{
                            content: "Стр. " counter(page) " из " counter(pages);
                            font-family: Arial, sans-serif;
                            font-size: 8.5pt;
                            font-weight: bold;
                            color: #334155;
                        }}
                    }}
                    * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
                    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif; padding: 4px; color: #0f172a; background: #ffffff; font-size: 10.5pt; line-height: 1.3; }}
                    h2 {{ color: #0f172a; font-size: 14.5pt; margin: 0 0 6px 0; border-bottom: 2px solid #0f172a; padding-bottom: 4px; text-transform: uppercase; }}
                    h3 {{ color: #0369a1; font-size: 12.5pt; margin-top: 12px; margin-bottom: 6px; text-transform: uppercase; }}
                    table {{ border-collapse: collapse; width: 100%; margin-bottom: 14px; page-break-inside: auto; }}
                    th, td {{ border: 1px solid #475569; padding: 5px 6px; text-align: left; vertical-align: top; color: #0f172a !important; font-size: 10pt !important; }}
                    th {{ background-color: #e2e8f0 !important; color: #0f172a !important; font-size: 10.5pt !important; font-weight: 800; }}
                    tr {{ page-break-inside: avoid; }}
                    td div, td p {{ color: #0f172a !important; font-size: 10pt !important; line-height: 1.25 !important; }}
                    td b {{ color: #000000 !important; }}
                    td .dt-date {{ color: #000000 !important; font-size: 10.5pt !important; }}
                    td .dt-day {{ color: #334155 !important; font-weight: 600 !important; }}
                    td .dt-time {{ color: #0369a1 !important; font-size: 11pt !important; }}
                    td .cell-nak {{ color: #0369a1 !important; font-weight: 800 !important; }}
                    td .cell-sym {{ color: #334155 !important; font-size: 9pt !important; }}
                    td .cell-pada {{ color: #1e293b !important; font-weight: 600 !important; font-size: 9pt !important; }}
                    td .cell-d9 {{ color: #0369a1 !important; font-weight: 800 !important; }}
                    td .cell-sub-warn {{ color: #991b1b !important; font-weight: 700 !important; }}
                    td .cell-stat {{ color: #92400e !important; font-weight: 800 !important; }}
                    td .vec-title {{ color: #000000 !important; font-weight: 800 !important; }}
                    td .vec-desc {{ color: #1e293b !important; font-weight: 500 !important; }}
                    span[style*="background"] {{ color: #ffffff !important; padding: 2px 5px !important; font-size: 8.5pt !important; border-radius: 3px; }}
                    span[style*="background:#f59e0b"], span[style*="background:#10b981"] {{ color: #000000 !important; }}

                    /* Вид 1 — Карточки */
                    .v1-card {{ border: 1.5px solid #334155; border-radius: 6px; margin-bottom: 10px; break-inside: avoid; }}
                    .v1-top {{ background: #f1f5f9; padding: 7px 10px; border-bottom: 1px solid #cbd5e1; display: flex; justify-content: space-between; font-size: 11pt; font-weight: 700; flex-wrap: wrap; }}
                    .v1-grid {{ display: grid; grid-template-columns: 1.15fr 1fr; }}
                    .v1-left {{ padding: 8px 10px; border-right: 1px solid #cbd5e1; font-size: 10pt; }}
                    .v1-left div {{ color: #0f172a !important; font-size: 10pt !important; }}
                    .v1-right {{ padding: 8px 10px; background: #fafafa; font-size: 10.5pt; }}
                    .b-line {{ margin-bottom: 4px; color: #0f172a !important; }}
                    .r-box {{ margin-top: 6px; padding: 5px 8px; border-left: 3px solid #0f172a; background: #fff; font-size: 10pt; color: #0f172a !important; }}
                    .note-box {{ padding: 6px 10px; border-top: 1px dashed #64748b; min-height: 34px; font-size: 10pt; color: #334155; }}

                    /* Вид 3 — Battle-Plan */
                    .v3-card {{ border: 1.5px solid #0f172a; border-radius: 6px; padding: 9px 11px; margin-bottom: 10px; break-inside: avoid; }}
                    .v3-title {{ font-size: 11.5pt; font-weight: 700; margin-bottom: 4px; color: #0f172a; }}
                    .v3-submeta {{ font-size: 9.5pt; color: #334155; margin-bottom: 6px; font-weight: 600; }}
                    .v3-3lines {{ background: #f8fafc; border: 1px solid #cbd5e1; padding: 7px 9px; font-size: 11pt; color: #0f172a; }}
                    .v3-handwrite {{ border: 1.5px dashed #475569; height: 42px; padding: 5px 8px; color: #334155; font-size: 10.5pt; margin-top: 6px; }}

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
            st.markdown(senior_plan_screen_html, unsafe_allow_html=True)
            st.write(screen_table_html, unsafe_allow_html=True)

            with st.expander("🌙 Посмотреть хронологический график смены Лунных накшатр на период"):
                df_nak_screen = pd.DataFrame(nak_timeline)
                df_nak_screen['Время (МСК)'] = df_nak_screen['dt'].dt.strftime('%d.%m.%Y %H:%M')
                df_nak_screen['Тип импульса'] = df_nak_screen['profile'].apply(lambda x: x['type'])
                df_nak_screen['Поведение XAUUSD'] = df_nak_screen['profile'].apply(lambda x: x['behavior'])
                st.dataframe(df_nak_screen[['Время (МСК)', 'nakshatra', 'lord', 'Тип импульса', 'Поведение XAUUSD']], use_container_width=True)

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
- Взаимное положение АК ↔ AmK: {rel_plan['title']} (AmK в {rel_plan['forward']}-м доме от АК)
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
    with col_g1:
        g_start_date = st.date_input("Дата НАЧАЛА", datetime.now(), key="g_start")
    with col_g2:
        g_end_date = st.date_input("Дата ОКОНЧАНИЯ", datetime.now() + timedelta(days=7), key="g_end")

    if st.button("🚀 СКАНИРОВАТЬ ДИАПАЗОН НА ГАНДАНТЫ", use_container_width=True):
        s_dt = datetime.combine(g_start_date, time(0, 0)) - timedelta(hours=3)
        e_dt = datetime.combine(g_end_date, time(23, 59)) - timedelta(hours=3)

        with st.spinner("Сканирование эфемерид..."):
            g_events = scan_gandanta_range(s_dt, e_dt, step_hours=1)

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


with t4:
    st.markdown("### 👤 Персональные транзиты Джйотиш (Лахири)")
    profiles = _load_all_profiles()
    history = _load_json_list(TRANSITS_HISTORY_PATH)

    now_msk = pd.Timestamp.now(tz="Europe/Moscow").to_pydatetime().replace(tzinfo=None)
    if "tr_calc_date" not in st.session_state:
        st.session_state["tr_calc_date"] = now_msk.date()
    if "tr_calc_time" not in st.session_state:
        st.session_state["tr_calc_time"] = now_msk.time().replace(second=0, microsecond=0)

    active_profile = None

    # ============================================================
    # ЭТАЖ 1: ВЕРХНЯЯ ПАНЕЛЬ УПРАВЛЕНИЯ (ПРОФИЛЬ, ДАТА, ЗАПУСК)
    # ============================================================
    if profiles:
        prof_names = [
            f"{'🔒 ' if p.get('from_secrets') else ''}{p['name']} ({p['birth_date']} {p['birth_time']})"
            for p in profiles
        ]
        c_p, c_td, c_tt, c_orb = st.columns([1.45, 0.95, 0.85, 0.75])
        with c_p:
            sel_idx = st.selectbox("Активный профиль", range(len(profiles)), format_func=lambda i: prof_names[i], key="tr_sel_prof")
            active_profile = profiles[sel_idx]
        with c_td:
            tr_date = st.date_input(
                "Дата расчёта (МСК)",
                min_value=datetime(1940, 1, 1).date(),
                max_value=datetime(2050, 12, 31).date(),
                key="tr_calc_date"
            )
        with c_tt:
            tr_time = st.time_input("Время (МСК)", step=60, key="tr_calc_time")
        with c_orb:
            tr_orb = st.number_input("Орб (°)", value=3.0, min_value=0.5, max_value=8.0, step=0.5, key="tr_calc_orb")

        tz_badge = f" • {active_profile['tz_name']}" if active_profile.get("tz_name") else ""
        c_card, c_run = st.columns([1.65, 1.0])
        with c_card:
            st.markdown(
                f"""<div class="custom-metric-box" style="padding:14px 18px; margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                    <span style="font-size:1.1em; font-weight:bold; color:#38bdf8;">{active_profile['name']}</span>
                    <span style="font-size:0.86em; color:#cbd5e1;">Рождение: {active_profile['birth_date']} {active_profile['birth_time']} (UTC{active_profile['tz_offset']:+g}{tz_badge}) {active_profile.get('city_label', '')}</span>
                </div>
                <div style="font-size:0.9em; color:#f8fafc; margin-top:6px;">
                <b>Лагна:</b> {active_profile['planets']['Lagna']['sign']} {active_profile['planets']['Lagna']['dms']} ({active_profile['planets']['Lagna']['nakshatra']}) &nbsp;|&nbsp;
                <b>Натал АК:</b> {PLANET_NAMES_RU.get(active_profile['natal_karakas'].get('AK', ''), '')} &nbsp;|&nbsp;
                <b>Натал AmK:</b> {PLANET_NAMES_RU.get(active_profile['natal_karakas'].get('AmK', ''), '')}
                </div>
                </div>""",
                unsafe_allow_html=True
            )
        with c_run:
            st.markdown("<div style='height:4px;'></div>", unsafe_allow_html=True)
            if st.button("🚀 Рассчитать / Пересчитать транзиты", use_container_width=True, key="tr_run_calc"):
                with st.spinner("Расчёт транзитов, периодов в знаках и ретроградных петель..."):
                    target_dt = pd.Timestamp.combine(tr_date, tr_time).to_pydatetime()
                    calc_res = calculate_trader_transits(active_profile, target_dt, orb_conj=tr_orb, orb_opp=tr_orb)
                    st.session_state["tr_last_result"] = calc_res
                    st.session_state["tr_last_profile"] = active_profile
                    st.session_state["tr_last_params"] = (
                        active_profile["id"],
                        target_dt.strftime("%Y-%m-%d %H:%M"),
                        float(tr_orb)
                    )
            if "tr_last_result" in st.session_state:
                st.caption(
                    f"Показан срез: **{st.session_state['tr_last_profile']['name']}** • "
                    f"{st.session_state['tr_last_result']['timestamp_msk']} МСК"
                )
            else:
                st.caption("Расчёт запускается вручную по нажатию кнопки.")
    else:
        st.info("Пока нет сохранённых профилей. Добавь первый профиль в блоке управления ниже.")

    # Натальная карта профиля на 100% ширины + Управление профилями под ней
    if active_profile:
        with st.expander("📋 Натальная карта профиля (D1 Раши + D9 Навамша)"):
            natal_df = pd.DataFrame(_build_natal_table_rows(active_profile))
            st.dataframe(natal_df, use_container_width=True, hide_index=True)

    with st.expander("⚙️ Управление профилями (добавить / удалить / бэкап JSON)", expanded=(len(profiles) == 0)):
        st.session_state.setdefault("tr_p_city", "")
        st.session_state.setdefault("tr_p_lat", 55.7558)
        st.session_state.setdefault("tr_p_lon", 37.6173)
        st.session_state.setdefault("tr_p_tz_name", "Europe/Moscow")
        st.session_state.setdefault("tr_geo_candidates", [])
        st.session_state.setdefault("tr_geo_sel_idx", 0)

        with st.form("tr_city_search_form", clear_on_submit=False):
            cs_in, cs_btn = st.columns([2.2, 1.0])
            with cs_in:
                city_query = st.text_input(
                    "🔍 Автопоиск города (координаты и IANA-таймзона)",
                    placeholder="Введите город, например: Новоалександровск, Сочи, Берлин...",
                    key="tr_city_search_q"
                )
            with cs_btn:
                st.markdown("<div style='height:27px;'></div>", unsafe_allow_html=True)
                do_city_search = st.form_submit_button("🔍 Найти город", use_container_width=True)

        if do_city_search:
            if not city_query.strip():
                st.warning("Введи название города для поиска.")
            else:
                geo_list, geo_err = geocode_city_open_meteo(city_query.strip())
                if geo_list:
                    st.session_state["tr_geo_candidates"] = geo_list if len(geo_list) > 1 else []
                    st.session_state["tr_geo_sel_idx"] = 0
                    _apply_geo_candidate(geo_list[0])
                else:
                    st.session_state["tr_geo_candidates"] = []
                    st.session_state["tr_geo_status"] = f"⚠️ {geo_err}"

        geo_cands = st.session_state.get("tr_geo_candidates") or []
        if len(geo_cands) > 1:
            if st.session_state.get("tr_geo_sel_idx", 0) >= len(geo_cands):
                st.session_state["tr_geo_sel_idx"] = 0
            st.selectbox(
                f"Найдено совпадений: {len(geo_cands)} — выберите нужный город:",
                range(len(geo_cands)),
                format_func=lambda i: geo_cands[i]["display"],
                key="tr_geo_sel_idx",
                on_change=_on_geo_candidate_change
            )

        if st.session_state.get("tr_geo_status"):
            st.caption(st.session_state["tr_geo_status"])

        tz_options = list(COMMON_TIMEZONES)
        cur_tz = st.session_state.get("tr_p_tz_name", "Europe/Moscow")
        if cur_tz and cur_tz not in tz_options:
            tz_options.insert(0, cur_tz)

        with st.form("tr_add_profile_form", clear_on_submit=False):
            c_n, c_city = st.columns([1.05, 0.95])
            with c_n:
                p_name = st.text_input("Имя / Позывной", placeholder="Например: Макс, Юля или Евгений", key="tr_p_name")
            with c_city:
                p_city = st.text_input("Город (метка)", placeholder="Москва", key="tr_p_city")

            c_d, c_t = st.columns(2)
            with c_d:
                p_bdate = st.date_input(
                    "Дата рождения",
                    value=pd.to_datetime("1985-04-16").date(),
                    min_value=pd.to_datetime("1940-01-01").date(),
                    max_value=pd.to_datetime("2035-12-31").date(),
                    key="tr_p_bdate"
                )
            with c_t:
                p_btime = st.time_input(
                    "Время рождения",
                    value=pd.to_datetime("12:00").time(),
                    step=60,
                    key="tr_p_btime"
                )

            c_tz, c_tz_m = st.columns([1.2, 0.8])
            with c_tz:
                p_tz_name = st.selectbox("Часовой пояс (исторический)", tz_options, key="tr_p_tz_name")
            with c_tz_m:
                p_tz_manual = st.number_input("UTC (только для «Вручную»)", value=3.0, step=0.5, min_value=-12.0, max_value=14.0, key="tr_p_tz")

            c_lat, c_lon = st.columns(2)
            with c_lat:
                p_lat = st.number_input("Широта (Lat)", min_value=-90.0, max_value=90.0, step=0.01, format="%.4f", key="tr_p_lat")
            with c_lon:
                p_lon = st.number_input("Долгота (Lon)", min_value=-180.0, max_value=180.0, step=0.01, format="%.4f", key="tr_p_lon")

            st.caption("⏱️ Для IANA-пояса (например, Europe/Moscow) исторический сдвиг UTC с учётом летнего времени рассчитается автоматически при сохранении.")
            submitted_prof = st.form_submit_button("💾 Рассчитать и сохранить", use_container_width=True)

        if submitted_prof:
            if not p_name.strip():
                st.warning("Укажи имя профиля.")
            else:
                p_tz = p_tz_manual if p_tz_name == "Вручную (UTC±)" else _resolve_tz_offset(
                    p_bdate.strftime("%Y-%m-%d"), p_btime.strftime("%H:%M"), p_tz_name, p_tz_manual
                )
                new_prof = calculate_jyotish_natal(
                    name=p_name,
                    birth_date_str=p_bdate.strftime("%Y-%m-%d"),
                    birth_time_str=p_btime.strftime("%H:%M"),
                    tz_offset=p_tz,
                    lat=p_lat,
                    lon_geo=p_lon,
                    city_label=p_city,
                    tz_name="" if p_tz_name == "Вручную (UTC±)" else p_tz_name
                )
                local_profiles = _load_json_list(PROFILES_DB_PATH)
                local_profiles = [p for p in local_profiles if p["name"].lower() != new_prof["name"].lower()]
                local_profiles.append(new_prof)
                _save_json_list(PROFILES_DB_PATH, local_profiles)
                st.success(f"Профиль «{new_prof['name']}» сохранён (UTC{new_prof['tz_offset']:+g}).")
                st.rerun()

        if active_profile and st.button("🗑️ Удалить активный профиль", use_container_width=True, key="tr_del_prof"):
            if active_profile.get("from_secrets"):
                st.info("Этот профиль закреплён в Streamlit Secrets — удаляй его в настройках Secrets.")
            else:
                removed_name = active_profile["name"]
                local_profiles = [p for p in _load_json_list(PROFILES_DB_PATH) if p["name"].lower() != removed_name.lower()]
                _save_json_list(PROFILES_DB_PATH, local_profiles)
                if st.session_state.get("tr_last_profile", {}).get("id") == active_profile["id"]:
                    st.session_state.pop("tr_last_result", None)
                    st.session_state.pop("tr_last_profile", None)
                    st.session_state.pop("tr_last_params", None)
                st.warning(f"Профиль «{removed_name}» удалён.")
                st.rerun()

        st.markdown("---")
        st.caption("💾 Резервная копия локальных профилей и архива (JSON)")
        backup_payload = json.dumps(
            {"profiles": _load_json_list(PROFILES_DB_PATH), "history": history},
            ensure_ascii=False,
            indent=2
        ).encode("utf-8")
        st.download_button(
            "⬇️ Скачать резервную копию (JSON)",
            data=backup_payload,
            file_name="jaac_profiles_backup.json",
            mime="application/json",
            use_container_width=True
        )
        up_backup = st.file_uploader("⬆️ Загрузить копию (.json)", type=["json"], key="tr_backup_upload")
        if up_backup is not None and st.button("📥 Восстановить из файла", use_container_width=True, key="tr_backup_apply"):
            try:
                data_in = json.loads(up_backup.read().decode("utf-8"))
                if isinstance(data_in.get("profiles"), list):
                    _save_json_list(PROFILES_DB_PATH, data_in["profiles"])
                if isinstance(data_in.get("history"), list):
                    _save_json_list(TRANSITS_HISTORY_PATH, data_in["history"])
                st.success("База восстановлена.")
                st.rerun()
            except Exception as e:
                st.error(f"Ошибка чтения JSON: {e}")

    # ============================================================
    # ЭТАЖ 2: РАБОЧАЯ ЗОНА РАСЧЁТА (100% ШИРИНЫ, ПОСЛЕ НАЖАТИЯ КНОПКИ)
    # ============================================================
    st.markdown("---")
    if "tr_last_result" in st.session_state and "tr_last_profile" in st.session_state:
        transit_res = st.session_state["tr_last_result"]
        res_profile = st.session_state["tr_last_profile"]

        if active_profile:
            cur_params = (
                active_profile["id"],
                pd.Timestamp.combine(tr_date, tr_time).strftime("%Y-%m-%d %H:%M"),
                float(tr_orb)
            )
            if cur_params != st.session_state.get("tr_last_params"):
                st.warning(
                    f"ℹ️ Параметры выше изменены. Сейчас ниже показан расчёт для «{res_profile['name']}» "
                    f"на {transit_res['timestamp_msk']} МСК — нажми «🚀 Рассчитать / Пересчитать транзиты» для обновления."
                )

        st.markdown(
            f"""<div class="custom-metric-box" style="padding:12px 18px; margin-bottom:14px;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; font-size:0.95em;">
                <div>Срез на <b style="color:#f8fafc;">{transit_res['timestamp_msk']} МСК</b> &nbsp;•&nbsp; Профиль: <b style="color:#38bdf8;">{res_profile['name']}</b></div>
                <div><b>Караки рынка:</b> АК = <span style="color:#38bdf8;">{transit_res['market_ak']}</span> | AmK = <span style="color:#f59e0b;">{transit_res['market_amk']}</span> &nbsp;•&nbsp; <b>Профиль:</b> АК = {transit_res['natal_ak']} | AmK = {transit_res['natal_amk']}</div>
            </div>
            </div>""",
            unsafe_allow_html=True
        )

        vim_data = _get_vimshottari_for_result(res_profile, transit_res)
        if vim_data:
            def _render_vim_card_col(vd, icon_str, desc_text, accent_color):
                if vd.get("before_birth") or not vd.get("active_md"):
                    periods_html = "<div style='color:#fca5a5; margin-top:8px;'>Выбранная дата расчёта раньше даты рождения или вне расчётного горизонта.</div>"
                    nxt_html = ""
                else:
                    md = vd["active_md"]
                    ad = vd.get("active_ad")
                    pd_i = vd.get("active_pd")
                    periods_html = (
                        f"<div style='margin-top:8px; line-height:1.55; font-size:0.92em;'>"
                        f"<div><b style='color:{accent_color};'>MD:</b> <b>{md['planet_ru']}</b> ({md['start']} — {md['end']}) <span style='color:#94a3b8; font-size:0.88em;'>• {md['role']}</span></div>"
                        + (f"<div><b style='color:{accent_color};'>AD:</b> <b>{ad['planet_ru']}</b> ({ad['start']} — {ad['end']}) <span style='color:#94a3b8; font-size:0.88em;'>• {ad['role']}</span></div>" if ad else "")
                        + (f"<div><b style='color:{accent_color};'>PD:</b> <b>{pd_i['planet_ru']}</b> ({pd_i['start']} — {pd_i['end']}) <span style='color:#94a3b8; font-size:0.88em;'>• {pd_i['role']}</span></div>" if pd_i else "")
                        + "</div>"
                    )
                    nxt_parts = []
                    if vd.get("next_pd"):
                        nxt_parts.append(f"PD → <b>{vd['next_pd']['planet_ru']}</b> с {vd['next_pd']['start']}")
                    if vd.get("next_ad"):
                        nxt_parts.append(f"AD → <b>{vd['next_ad']['planet_ru']}</b> с {vd['next_ad']['start']}")
                    nxt_html = (
                        f"<div style='margin-top:8px; padding-top:6px; border-top:1px solid rgba(255,255,255,0.1); font-size:0.84em; color:#cbd5e1;'>"
                        f"⏭️ Ближайшие смены: {' &nbsp;|&nbsp; '.join(nxt_parts)}"
                        f"</div>"
                    ) if nxt_parts else ""

                return (
                    f"<div style='background:rgba(15,23,42,0.38); border:1px solid rgba(255,255,255,0.12); border-left:4px solid {accent_color}; border-radius:12px; padding:12px 14px;'>"
                    f"<div style='font-weight:700; color:{accent_color}; font-size:0.98em;'>{icon_str} {vd.get('base_label', '')}</div>"
                    f"<div style='font-size:0.81em; color:#94a3b8; margin-top:3px;'>База: {vd.get('base_pos', '—')} • Баланс при рожд.: {vd.get('start_lord', '—')} ({vd.get('birth_balance', '—')})</div>"
                    f"<div style='font-size:0.81em; color:#cbd5e1; margin-top:5px; line-height:1.38;'>{desc_text}</div>"
                    f"{periods_html}"
                    f"{nxt_html}"
                    f"</div>"
                )

            vc1, vc2 = st.columns(2)
            with vc1:
                st.markdown(_render_vim_card_col(vim_data["moon"], "🌙", VIMSHOTTARI_DESC_MOON, "#38bdf8"), unsafe_allow_html=True)
            with vc2:
                st.markdown(_render_vim_card_col(vim_data["lagna"], "⬆️", VIMSHOTTARI_DESC_LAGNA, "#a78bfa"), unsafe_allow_html=True)

            st.caption(f"ℹ️ **{VIMSHOTTARI_FIRST_MD_NOTE}** (Стандарт длины года: `365.2425` дн.)")

            with st.expander("⏳ Подробная шкала Вимшоттари (MD / AD / PD)"):
                dasha_mode = st.radio(
                    "База расчёта шкалы:",
                    ["🌙 Чандра-Вимшоттари (от Луны)", "⬆️ Лагна-Вимшоттари (от Асцендента)"],
                    horizontal=True,
                    key="tr_dasha_mode_radio"
                )
                sel_vim = vim_data["moon"] if dasha_mode.startswith("🌙") else vim_data["lagna"]
                st.caption(
                    f"**{sel_vim['base_label']}** — {VIMSHOTTARI_DESC_MOON if dasha_mode.startswith('🌙') else VIMSHOTTARI_DESC_LAGNA}"
                )

                dt_md, dt_ad, dt_pd = st.tabs([
                    "Махадаши (MD • 120 лет)",
                    f"Антардаши (AD в MD {sel_vim['active_md']['planet_ru']})" if sel_vim.get("active_md") else "Антардаши (AD)",
                    f"Пратьянтардаши (PD в AD {sel_vim['active_ad']['planet_ru']})" if sel_vim.get("active_ad") else "Пратьянтардаши (PD)"
                ])
                with dt_md:
                    md_df = pd.DataFrame([
                        {
                            "Статус": "▶ АКТИВНА" if x["is_active"] else "",
                            "Махадаша (MD)": x["planet_ru"],
                            "Начало": x["start"],
                            "Окончание": x["end"],
                            "Лет": x["years"],
                            "Натальная роль": x["role"]
                        }
                        for x in sel_vim.get("md_list", [])
                    ])
                    st.dataframe(md_df, use_container_width=True, hide_index=True)

                with dt_ad:
                    if sel_vim.get("ad_list"):
                        ad_df = pd.DataFrame([
                            {
                                "Статус": "▶ АКТИВНА" if x["is_active"] else "",
                                "Антардаша (AD)": f"{sel_vim['active_md']['planet_ru']} / {x['planet_ru']}",
                                "Начало": x["start"],
                                "Окончание": x["end"],
                                "Натальная роль": x["role"]
                            }
                            for x in sel_vim["ad_list"]
                        ])
                        st.dataframe(ad_df, use_container_width=True, hide_index=True)
                    else:
                        st.info("Для выбранной даты список Антардаш недоступен.")

                with dt_pd:
                    if sel_vim.get("pd_list"):
                        pd_df = pd.DataFrame([
                            {
                                "Статус": "▶ АКТИВНА" if x["is_active"] else "",
                                "Пратьянтардаша (PD)": f"{sel_vim['active_md']['planet_ru']} / {sel_vim['active_ad']['planet_ru']} / {x['planet_ru']}",
                                "Начало": x["start"],
                                "Окончание": x["end"],
                                "Натальная роль": x["role"]
                            }
                            for x in sel_vim["pd_list"]
                        ])
                        st.dataframe(pd_df, use_container_width=True, hide_index=True)
                    else:
                        st.info("Для выбранной даты список Пратьянтардаш недоступен.")

                st.caption(f"ℹ️ {VIMSHOTTARI_FIRST_MD_NOTE}")

        st.markdown("**🎯 Точные транзитные резонансы к натальной карте:**")
        if transit_res["hits"]:
            hits_df = pd.DataFrame([
                {
                    "Транзит": h["transit_planet"],
                    "Аспект": h["aspect"],
                    "Натальная точка": f"{h['natal_point']} ({h['natal_house']} дом)",
                    "Орб": f"{h['orb']}° ({h.get('phase', 'Фон')})",
                    "Вектор": h.get("vector", "—"),
                    "Период действия": h.get("period", "—"),
                    "Статус / Роль": h["tags"] if h.get("tags") else "—"
                }
                for h in transit_res["hits"]
            ])
            st.dataframe(hits_df, use_container_width=True, hide_index=True)
            st.caption(
                "ℹ️ **Что значит «Петля 🔄 • Пики»:** из-за ретроградного разворота планета проходит по одной и той же натальной точке "
                "несколько раз (обычно вперёд → назад → снова вперёд). Указаны первый вход в орб, окончательный выход и точные даты каждого пика."
            )
        else:
            st.caption("Точных соединений и оппозиций в заданном орбе нет.")

        with st.expander("🪐 Полная таблица транзитов на выбранное время", expanded=True):
            tr_df = pd.DataFrame([
                {
                    "Планета": r["planet_ru"],
                    "Знак": r["sign"],
                    "Градус": r["dms"],
                    "Дома (Лагна / Луна)": f"{r['house_lagna']} / {r['house_moon']}",
                    "Накшатра": r["nakshatra"],
                    "Пада / D9 (Упр.)": f"Пада {r['pada']} ({r.get('d9_sign', '—')} • {r.get('d9_lord_ru', '—')})",
                    "Движение": f"{r['motion']} ({r['speed']:+.3f}°/сут)",
                    "Период в знаке / доме": r.get("sign_period", "—"),
                    "Маркеры": ", ".join([
                        x for x in [
                            r["market_role"],
                            "🔥 MASTER ГАНДАНТА (Рак–Лев)" if r.get("master_gandanta") else ("⚠️ ГАНДАНТА" if r["gandanta"] else "")
                        ] if x
                    ]) or "—"
                }
                for r in transit_res["transit_rows"]
            ])
            st.dataframe(tr_df, use_container_width=True, hide_index=True)
            st.caption(
                "ℹ️ **Что значит «🔄 2–3 захода»:** из-за ретроградного движения планета временно откатывается в предыдущий знак, "
                "а затем возвращается обратно — поэтому показаны конкретные отрезки её пребывания именно в этом знаке и доме. "
                "Для Луны указываются дата и время с точностью до ~10 мин, для остальных планет — даты."
            )

        b1, b2 = st.columns(2)
        with b1:
            if st.button("💾 Сохранить этот расчёт в архив", use_container_width=True, key="tr_save_hist"):
                entry = {
                    "id": f"{res_profile['id']}_{transit_res['timestamp_msk'].replace(' ', '_').replace(':', '-')}",
                    "saved_at": pd.Timestamp.now(tz="Europe/Moscow").strftime("%Y-%m-%d %H:%M"),
                    "profile": res_profile,
                    "result": transit_res
                }
                history = [h for h in history if h["id"] != entry["id"]]
                history.insert(0, entry)
                _save_json_list(TRANSITS_HISTORY_PATH, history)
                st.success("Разбор сохранён в локальный архив.")
                st.rerun()

        with b2:
            render_trader_transit_print_button(res_profile, transit_res)

        ai_facts_text = build_ai_facts_summary(res_profile, transit_res)
        escaped_facts = json.dumps(ai_facts_text, ensure_ascii=False).replace("</", "<\\/")
        copy_btn_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset="utf-8">
        <style>
            html, body {{ margin: 0; padding: 2px 2px 6px 2px; background: transparent; overflow: hidden; }}
            .jaac-copy-btn {{
                width: 100%;
                height: 46px;
                box-sizing: border-box;
                background: rgba(245, 158, 11, 0.16);
                color: #f8fafc;
                border: 1px solid #f59e0b;
                border-radius: 10px;
                font-family: 'Montserrat', -apple-system, BlinkMacSystemFont, sans-serif;
                font-size: 0.95rem;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.25s ease-in-out;
            }}
            .jaac-copy-btn:hover {{
                background: rgba(245, 158, 11, 0.28);
                box-shadow: 0 0 16px rgba(245, 158, 11, 0.45);
                transform: translateY(-2px);
            }}
        </style>
        </head>
        <body>
            <button id="copyAiBtn" class="jaac-copy-btn" onclick="copyAiFacts()">📋 Скопировать факты транзитов для ИИ (1 клик)</button>
            <script>
            const aiFactsData = {escaped_facts};
            function copyAiFacts() {{
                const btn = document.getElementById('copyAiBtn');
                navigator.clipboard.writeText(aiFactsData).then(() => {{
                    btn.innerText = "✅ Факты скопированы в буфер обмена!";
                    btn.style.borderColor = "#10b981";
                    btn.style.color = "#10b981";
                    setTimeout(() => {{
                        btn.innerText = "📋 Скопировать факты транзитов для ИИ (1 клик)";
                        btn.style.borderColor = "#f59e0b";
                        btn.style.color = "#f8fafc";
                    }}, 2200);
                }});
            }}
            </script>
        </body>
        </html>
        """
        components.html(copy_btn_html, height=56)

        with st.expander("👁️ Предпросмотр сводки фактов для ИИ"):
            st.code(ai_facts_text, language="text")
    elif profiles:
        st.info("Выбери профиль, дату и время выше и нажми «🚀 Рассчитать / Пересчитать транзиты».")

    # ============================================================
    # ЭТАЖ 3: АРХИВ СОХРАНЁННЫХ РАЗБОРОВ
    # ============================================================
    st.markdown("---")
    st.markdown("#### 🗂️ Архив сохранённых разборов транзитов")
    if history:
        hist_labels = [f"{h['result']['profile_name']} — срез на {h['result']['timestamp_msk']} МСК (сохр. {h['saved_at']})" for h in history]
        h_idx = st.selectbox("Выбрать сохранённый разбор", range(len(history)), format_func=lambda i: hist_labels[i], key="tr_hist_sel")
        sel_hist = history[h_idx]

        hc1, hc2, hc3 = st.columns([1.2, 1.0, 0.8])
        with hc1:
            hist_facts = build_ai_facts_summary(sel_hist["profile"], sel_hist["result"])
            esc_hist = json.dumps(hist_facts, ensure_ascii=False).replace("</", "<\\/")
            components.html(f"""
            <!DOCTYPE html>
            <html>
            <head>
            <meta charset="utf-8">
            <style>
                html, body {{ margin: 0; padding: 2px 2px 6px 2px; background: transparent; overflow: hidden; }}
                .jaac-hist-copy {{
                    width: 100%;
                    height: 48px;
                    box-sizing: border-box;
                    background: rgba(245, 158, 11, 0.14);
                    color: #f8fafc;
                    border: 1px solid #f59e0b;
                    border-radius: 10px;
                    font-family: 'Montserrat', -apple-system, BlinkMacSystemFont, sans-serif;
                    font-size: 0.92rem;
                    font-weight: 600;
                    cursor: pointer;
                    transition: all 0.25s ease-in-out;
                }}
                .jaac-hist-copy:hover {{
                    background: rgba(245, 158, 11, 0.28);
                    box-shadow: 0 0 16px rgba(245, 158, 11, 0.45);
                    transform: translateY(-2px);
                }}
            </style>
            </head>
            <body>
                <button id="copyHistBtn" class="jaac-hist-copy" onclick="copyHistFacts()">📋 Копировать из архива для ИИ</button>
                <script>
                const histFactsData = {esc_hist};
                function copyHistFacts() {{
                    const btn = document.getElementById('copyHistBtn');
                    navigator.clipboard.writeText(histFactsData).then(() => {{
                        btn.innerText = "✅ Скопировано из архива!";
                        setTimeout(() => {{
                            btn.innerText = "📋 Копировать из архива для ИИ";
                        }}, 2000);
                    }});
                }}
                </script>
            </body>
            </html>
            """, height=58)
        with hc2:
            render_trader_transit_print_button(sel_hist["profile"], sel_hist["result"])
        with hc3:
            if st.button("🗑️ Удалить запись", use_container_width=True, key="tr_del_hist"):
                history = [h for i, h in enumerate(history) if i != h_idx]
                _save_json_list(TRANSITS_HISTORY_PATH, history)
                st.warning("Запись удалена из архива.")
                st.rerun()
    else:
        st.caption("Архив пуст. Нажми «💾 Сохранить этот расчёт в архив», чтобы зафиксировать нужный срез.")