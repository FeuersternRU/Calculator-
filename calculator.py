import streamlit as st
import pandas as pd
import numpy as np
from io import StringIO
import json
from datetime import datetime

# Настройка страницы
st.set_page_config(
    page_title="Калькулятор очков по таблице Большакова",
    page_icon="🏃",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS стили
st.markdown("""
<style>
    .main-header {
        color: #1E3A8A;
        text-align: center;
        padding: 1rem;
        border-bottom: 3px solid #3B82F6;
        margin-bottom: 2rem;
    }
    
    .org-card {
        background-color: #F3F4F6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #3B82F6;
        margin-bottom: 1rem;
    }
    
    .athlete-card {
        background-color: white;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #E5E7EB;
        margin-bottom: 0.5rem;
    }
    
    .points-badge {
        background-color: #3B82F6;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-weight: bold;
        font-size: 0.9rem;
    }
    
    .discipline-badge {
        background-color: #10B981;
        color: white;
        padding: 0.2rem 0.6rem;
        border-radius: 15px;
        font-size: 0.8rem;
        margin-right: 0.5rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Заголовок приложения
st.markdown('<h1 class="main-header">🏃 Калькулятор очков по таблице Большакова</h1>', unsafe_allow_html=True)

# Инициализация сессионных состояний
if 'all_athletes' not in st.session_state:
    st.session_state.all_athletes = {}
if 'organizations' not in st.session_state:
    st.session_state.organizations = {}
if 'uploaded_files' not in st.session_state:
    st.session_state.uploaded_files = []

# Функции для расчета очков
def calculate_points_60m_men(time_sec):
    """Бег 60 м мужчины"""
    if time_sec is None:
        return 0
    base_time = 6.60
    base_points = 1100
    step_per_0_01 = 20
    
    if time_sec <= base_time:
        return base_points
    
    time_diff = time_sec - base_time
    points_diff = int(time_diff / 0.01) * step_per_0_01
    points = base_points - points_diff
    
    return max(points, 200)

def calculate_points_100m_men(time_sec):
    """Бег 100 м мужчины"""
    if time_sec is None:
        return 0
    base_time = 10.20
    base_points = 1100
    step_per_0_01 = 10
    
    if time_sec <= base_time:
        return base_points
    
    time_diff = time_sec - base_time
    points_diff = int(time_diff / 0.01) * step_per_0_01
    points = base_points - points_diff
    
    return max(points, 200)

def calculate_points_200m_men(time_sec):
    """Бег 200 м мужчины"""
    if time_sec is None:
        return 0
    base_time = 20.70
    base_points = 1100
    step_per_0_01 = 8
    
    if time_sec <= base_time:
        return base_points
    
    time_diff = time_sec - base_time
    points_diff = int(time_diff / 0.01) * step_per_0_01
    points = base_points - points_diff
    
    return max(points, 200)

def calculate_points_400m_men(time_sec):
    """Бег 400 м мужчины"""
    if time_sec is None:
        return 0
    base_time = 45.0
    base_points = 1100
    step_per_0_1 = 30
    
    if time_sec <= base_time:
        return base_points
    
    time_diff = time_sec - base_time
    points_diff = int(time_diff / 0.1) * step_per_0_1
    points = base_points - points_diff
    
    return max(points, 200)

def calculate_points_800m_men(time_sec):
    """Бег 800 м мужчины"""
    if time_sec is None:
        return 0
    base_time = 106.0  # 1:46.0 в секундах
    base_points = 1100
    step_per_0_1 = 10
    
    if time_sec <= base_time:
        return base_points
    
    time_diff = time_sec - base_time
    points_diff = int(time_diff / 0.1) * step_per_0_1
    points = base_points - points_diff
    
    return max(points, 200)

def calculate_points_1500m_men(time_sec):
    """Бег 1500 м мужчины"""
    if time_sec is None:
        return 0
    base_time = 218.0  # 3:38.0 в секундах
    base_points = 1100
    step_per_0_1 = 5
    
    if time_sec <= base_time:
        return base_points
    
    time_diff = time_sec - base_time
    points_diff = int(time_diff / 0.1) * step_per_0_1
    points = base_points - points_diff
    
    return max(points, 200)

def calculate_points_5000m_men(time_sec):
    """Бег 5000 м мужчины"""
    if time_sec is None:
        return 0
    base_time = 800.0  # 13:20.0 в секундах
    base_points = 1100
    step_per_1_sec = 15
    
    if time_sec <= base_time:
        return base_points
    
    time_diff = time_sec - base_time
    points_diff = int(time_diff / 1.0) * step_per_1_sec
    points = base_points - points_diff
    
    return max(points, 200)

def time_to_seconds(time_str):
    """Преобразует время в строковом формате в секунды"""
    if pd.isna(time_str) or str(time_str).strip() in ['FS', 'DNS', 'DNF', '', 'DQ']:
        return None
    
    try:
        time_str = str(time_str).strip()
        time_str = time_str.replace('"', '').replace("'", "").replace(';', ':').replace(',', '.')
        
        if ':' in time_str:
            parts = time_str.split(':')
            if len(parts) == 2:
                minutes = float(parts[0])
                seconds = float(parts[1])
                return minutes * 60 + seconds
            elif len(parts) == 3:
                hours = float(parts[0])
                minutes = float(parts[1])
                seconds = float(parts[2])
                return hours * 3600 + minutes * 60 + seconds
        else:
            return float(time_str)
    except:
        return None

def format_time(seconds):
    """Форматирует секунды в читаемый вид"""
    if seconds is None:
        return "—"
    if seconds < 60:
        return f"{seconds:.2f} сек"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}:{secs:05.2f}"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours}:{minutes:02d}:{secs:05.2f}"

# Боковая панель для загрузки файлов
with st.sidebar:
    st.header("📁 Загрузка протоколов")
    
    uploaded_files = st.file_uploader(
        "Загрузите протоколы Excel",
        type=['xlsx', 'csv'],
        accept_multiple_files=True
    )
    
    # Обработка загруженных файлов
    if uploaded_files and st.button("Обработать файлы"):
        for uploaded_file in uploaded_files:
            try:
                # Определяем дисциплину по имени файла
                file_name = uploaded_file.name.lower()
                discipline = None
                
                if '60' in file_name and ('муж' in file_name or 'мужч' in file_name):
                    discipline = '60м'
                elif '100' in file_name and ('муж' in file_name or 'мужч' in file_name):
                    discipline = '100м'
                elif '200' in file_name and ('муж' in file_name or 'мужч' in file_name):
                    discipline = '200м'
                elif '400' in file_name and ('муж' in file_name or 'мужч' in file_name):
                    discipline = '400м'
                elif '800' in file_name and ('муж' in file_name or 'мужч' in file_name):
                    discipline = '800м'
                elif '1500' in file_name and ('муж' in file_name or 'мужч' in file_name):
                    discipline = '1500м'
                elif '5000' in file_name and ('муж' in file_name or 'мужч' in file_name):
                    discipline = '5000м'
                
                if discipline:
                    # Читаем файл
                    df = pd.read_excel(uploaded_file)
                    
                    # Находим столбцы с результатами
                    result_columns = [col for col in df.columns if 'результат' in col.lower()]
                    
                    if result_columns:
                        result_col = result_columns[0]
                        
                        # Обрабатываем каждого спортсмена
                        for _, row in df.iterrows():
                            if 'участник' in [col.lower() for col in df.columns]:
                                participant_col = [col for col in df.columns if 'участник' in col.lower()][0]
                                athlete_name = row[participant_col]
                                
                                if 'регион' in [col.lower() for col in df.columns]:
                                    region_col = [col for col in df.columns if 'регион' in col.lower()][0]
                                    region = row[region_col]
                                else:
                                    region = "Не указан"
                                
                                # Получаем результат
                                time_str = row[result_col]
                                time_sec = time_to_seconds(time_str)
                                
                                if time_sec and athlete_name:
                                    # Добавляем/обновляем спортсмена
                                    if athlete_name not in st.session_state.all_athletes:
                                        st.session_state.all_athletes[athlete_name] = {
                                            'Регион': region,
                                            'Дисциплины': {},
                                            'Всего_очков': 0
                                        }
                                    
                                    # Вычисляем очки в зависимости от дисциплины
                                    if discipline == '60м':
                                        points = calculate_points_60m_men(time_sec)
                                    elif discipline == '100м':
                                        points = calculate_points_100m_men(time_sec)
                                    elif discipline == '200м':
                                        points = calculate_points_200m_men(time_sec)
                                    elif discipline == '400м':
                                        points = calculate_points_400m_men(time_sec)
                                    elif discipline == '800м':
                                        points = calculate_points_800m_men(time_sec)
                                    elif discipline == '1500м':
                                        points = calculate_points_1500m_men(time_sec)
                                    elif discipline == '5000м':
                                        points = calculate_points_5000m_men(time_sec)
                                    else:
                                        points = 0
                                    
                                    # Обновляем данные спортсмена
                                    st.session_state.all_athletes[athlete_name]['Дисциплины'][discipline] = {
                                        'Время': time_sec,
                                        'Очки': points
                                    }
                                    
                                    # Пересчитываем общие очки
                                    total_points = sum(
                                        disc['Очки'] for disc in 
                                        st.session_state.all_athletes[athlete_name]['Дисциплины'].values()
                                    )
                                    st.session_state.all_athletes[athlete_name]['Всего_очков'] = total_points
                    
                    st.success(f"Файл {uploaded_file.name} обработан ({discipline})")
                    
            except Exception as e:
                st.error(f"Ошибка при обработке {uploaded_file.name}: {str(e)}")
        
        # Обновляем статистику по организациям
        st.session_state.organizations = {}
        for athlete, data in st.session_state.all_athletes.items():
            org = data['Регион']
            points = data['Всего_очков']
            
            if org not in st.session_state.organizations:
                st.session_state.organizations[org] = {
                    'Спортсмены': [],
                    'Общие_очки': 0,
                    'Лучший_спортсмен': athlete,
                    'Лучший_результат': points
                }
            
            st.session_state.organizations[org]['Спортсмены'].append(athlete)
            st.session_state.organizations[org]['Общие_очки'] += points
            
            if points > st.session_state.organizations[org]['Лучший_результат']:
                st.session_state.organizations[org]['Лучший_спортсмен'] = athlete
                st.session_state.organizations[org]['Лучший_результат'] = points
    
    st.divider()
    
    # Ручной ввод данных
    st.header("👤 Ручной ввод")
    
    with st.expander("Добавить спортсмена"):
        athlete_name = st.text_input("ФИО спортсмена")
        organization = st.text_input("Организация")
        
        discipline_options = ['60м', '100м', '200м', '400м', '800м', '1500м', '5000м']
        selected_discipline = st.selectbox("Дисциплина", discipline_options)
        
        time_input = st.text_input("Результат (например: 6.77 или 1:47.68)")
        
        if st.button("Добавить результат"):
            if athlete_name and time_input:
                time_sec = time_to_seconds(time_input)
                
                if time_sec:
                    # Вычисляем очки
                    if selected_discipline == '60м':
                        points = calculate_points_60m_men(time_sec)
                    elif selected_discipline == '100м':
                        points = calculate_points_100m_men(time_sec)
                    elif selected_discipline == '200м':
                        points = calculate_points_200m_men(time_sec)
                    elif selected_discipline == '400м':
                        points = calculate_points_400m_men(time_sec)
                    elif selected_discipline == '800м':
                        points = calculate_points_800m_men(time_sec)
                    elif selected_discipline == '1500м':
                        points = calculate_points_1500m_men(time_sec)
                    elif selected_discipline == '5000м':
                        points = calculate_points_5000m_men(time_sec)
                    
                    # Добавляем спортсмена
                    if athlete_name not in st.session_state.all_athletes:
                        st.session_state.all_athletes[athlete_name] = {
                            'Регион': organization or "Не указана",
                            'Дисциплины': {},
                            'Всего_очков': 0
                        }
                    
                    st.session_state.all_athletes[athlete_name]['Дисциплины'][selected_discipline] = {
                        'Время': time_sec,
                        'Очки': points
                    }
                    
                    # Пересчитываем общие очки
                    total_points = sum(
                        disc['Очки'] for disc in 
                        st.session_state.all_athletes[athlete_name]['Дисциплины'].values()
                    )
                    st.session_state.all_athletes[athlete_name]['Всего_очков'] = total_points
                    
                    st.success(f"Добавлен результат: {athlete_name} - {selected_discipline}: {format_time(time_sec)} → {points} очков")
                else:
                    st.error("Неверный формат времени")
    
    st.divider()
    
    # Управление данными
    st.header("⚙️ Управление")
    
    if st.button("Очистить все данные"):
        st.session_state.all_athletes = {}
        st.session_state.organizations = {}
        st.rerun()
    
    if st.button("Экспорт данных"):
        export_data = {
            'athletes': st.session_state.all_athletes,
            'organizations': st.session_state.organizations,
            'export_date': datetime.now().isoformat()
        }
        
        st.download_button(
            label="Скачать JSON",
            data=json.dumps(export_data, ensure_ascii=False, indent=2),
            file_name=f"bolshakov_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

# Основное содержимое
tab1, tab2, tab3, tab4 = st.tabs(["📊 Общая статистика", "🏆 Организации", "👥 Спортсмены", "🧮 Калькулятор"])

with tab1:
    st.header("Общая статистика")
    
    if not st.session_state.all_athletes:
        st.info("Загрузите протоколы или добавьте спортсменов вручную")
    else:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3>{len(st.session_state.all_athletes)}</h3>
                <p>Всего спортсменов</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            total_points = sum(athlete['Всего_очков'] for athlete in st.session_state.all_athletes.values())
            st.markdown(f"""
            <div class="metric-card">
                <h3>{total_points:,}</h3>
                <p>Общее кол-во очков</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <h3>{len(st.session_state.organizations)}</h3>
                <p>Организаций</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            avg_points = int(total_points / len(st.session_state.all_athletes)) if st.session_state.all_athletes else 0
            st.markdown(f"""
            <div class="metric-card">
                <h3>{avg_points}</h3>
                <p>Среднее очков на спортсмена</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Топ 10 спортсменов
        st.subheader("🏅 Топ-10 спортсменов")
        
        if st.session_state.all_athletes:
            sorted_athletes = sorted(
                st.session_state.all_athletes.items(),
                key=lambda x: x[1]['Всего_очков'],
                reverse=True
            )[:10]
            
            for i, (athlete, data) in enumerate(sorted_athletes, 1):
                col1, col2, col3 = st.columns([1, 3, 1])
                
                with col1:
                    st.markdown(f"### #{i}")
                
                with col2:
                    st.markdown(f"**{athlete}**")
                    st.caption(f"Организация: {data['Регион']}")
                    
                    # Отображаем дисциплины
                    disciplines_html = ""
                    for disc, disc_data in data['Дисциплины'].items():
                        time_str = format_time(disc_data['Время'])
                        disciplines_html += f'<span class="discipline-badge">{disc}: {time_str}</span>'
                    
                    st.markdown(disciplines_html, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f'<div class="points-badge">{data["Всего_очков"]} очков</div>', unsafe_allow_html=True)
                
                st.divider()

with tab2:
    st.header("Рейтинг организаций")
    
    if not st.session_state.organizations:
        st.info("Нет данных об организациях")
    else:
        # Сортируем организации по общему количеству очков
        sorted_orgs = sorted(
            st.session_state.organizations.items(),
            key=lambda x: x[1]['Общие_очки'],
            reverse=True
        )
       