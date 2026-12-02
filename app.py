import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# --- КОНФИГУРАЦИЯ НА СТРАНИЦАТА ---
st.set_page_config(
    page_title="Luxe Teacher Assistant",
    page_icon="✨",
    layout="wide"
)

# --- ЛУКСОЗЕН ДИЗАЙН С ПЕРФЕКТЕН ФОН И СТЪКЛЕН ЕФЕКТ ---
st.markdown("""
    <style>
        /* Основен фон с луксозен градиент и фин мрежов патърн */
        .main {
            background: 
                radial-gradient(circle at 15% 15%, rgba(212, 175, 55, 0.08) 0%, transparent 40%),
                radial-gradient(circle at 85% 85%, rgba(99, 102, 241, 0.08) 0%, transparent 40%),
                linear-gradient(135deg, #0b0f19 0%, #111827 100%);
            background-attachment: fixed;
            color: #f3f4f6;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        
        /* Странична лента (Sidebar) със стъклен ефект */
        section[data-testid="stSidebar"] {
            background: rgba(17, 24, 39, 0.85);
            backdrop-filter: blur(12px);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }
        section[data-testid="stSidebar"] .stRadio label {
            color: #d1d5db !important;
            font-weight: 500;
        }

        /* Карти за метриките (Glassmorphism стил) */
        div[data-testid="metric-container"] {
            background: rgba(31, 41, 55, 0.6);
            backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-top: 3px solid #d4af37; /* Златен акцент */
            padding: 20px;
            border-radius: 16px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
            transition: all 0.3s ease;
        }
        div[data-testid="metric-container"]:hover {
            transform: translateY(-4px);
            border-color: #d4af37;
            box-shadow: 0 15px 35px rgba(212, 175, 55, 0.15);
        }
        div[data-testid="metric-container"] label {
            color: #9ca3af !important;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 1.2px;
        }
        div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
            color: #ffffff !important;
            font-size: 2.3rem;
            font-weight: 700;
        }

        /* Заглавия */
        h1, h2, h3 {
            color: #ffffff;
            font-family: 'Inter', sans-serif;
            font-weight: 700;
            letter-spacing: -0.5px;
        }
        h1 {
            border-bottom: 2px solid rgba(255, 255, 255, 0.08);
            padding-bottom: 15px;
            margin-bottom: 25px;
        }

        /* Луксозни златни бутони */
        .stButton>button {
            background: linear-gradient(135deg, #d4af37 0%, #aa8c2c 100%);
            color: #0b0f19;
            border: none;
            border-radius: 12px;
            font-weight: 700;
            padding: 0.6rem 1.4rem;
            box-shadow: 0 4px 15px rgba(212, 175, 55, 0.25);
            transition: all 0.3s ease;
        }
        .stButton>button:hover {
            background: linear-gradient(135deg, #e6be40, #c5a032);
            color: #000000;
            box-shadow: 0 6px 22px rgba(212, 175, 55, 0.45);
            transform: translateY(-2px);
        }

        /* Полета за въвеждане в стъклен стил */
        .stTextInput>div>div>input, .stSelectbox>div>div>div, .stTextArea>div>div>textarea {
            background: rgba(31, 41, 55, 0.5) !important;
            color: #ffffff !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 12px !important;
            backdrop-filter: blur(10px);
        }
        .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
            border-color: #d4af37 !important;
            box-shadow: 0 0 0 2px rgba(212, 175, 55, 0.25) !important;
        }

        /* Таблици */
        div[data-testid="stDataFrame"] {
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.08);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
        }
    </style>
""", unsafe_allow_html=True)

# --- РАБОТА С БАЗАТА ДАННИ (SQLite) ---
conn = sqlite3.connect("teacher_assistant.db", check_same_thread=False)
c = conn.cursor()

def init_db():
    c.execute('''CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    student_class TEXT NOT NULL
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS lessons (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    lesson_date TEXT NOT NULL,
                    notes TEXT
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS grades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER,
                    subject TEXT NOT NULL,
                    grade REAL NOT NULL,
                    grade_date TEXT NOT NULL,
                    FOREIGN KEY(student_id) REFERENCES students(id)
                )''')
    conn.commit()

init_db()

# --- СТРАНИЧНО МЕНЮ ---
st.sidebar.markdown("## ✨ LUXE TEACHER")
st.sidebar.caption("Премиум управление на учебния процес")
st.sidebar.markdown("---")
menu = st.sidebar.radio(
    "Навигация",
    ["📊 Табло", "👨‍🎓 Ученици", "📝 Оценки", "📚 Уроци", "🤖 AI Асистент"]
)

# --- 1. ТАБЛО (DASHBOARD) ---
if menu == "📊 Табло":
    st.title("📊 Изпълнително табло")
    st.markdown("Добре дошли във вашия персонален луксозен панел за управление.")
    
    students_df = pd.read_sql_query("SELECT * FROM students", conn)
    lessons_df = pd.read_sql_query("SELECT * FROM lessons", conn)
    grades_df = pd.read_sql_query("SELECT * FROM grades", conn)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("👨‍🎓 Общо ученици", len(students_df))
    col2.metric("📚 Планирани уроци", len(lessons_df))
    avg_grade = round(grades_df["grade"].mean(), 2) if not grades_df.empty else 0.0
    col3.metric("⭐ Среден успех", avg_grade)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("📌 Последни вписани оценки")
    
    if not grades_df.empty:
        recent_grades = pd.read_sql_query('''
            SELECT s.name AS Ученик, s.student_class AS Клас, g.subject AS Предмет, 
                   g.grade AS Оценка, g.grade_date AS Дата
            FROM grades g
            JOIN students s ON g.student_id = s.id
            ORDER BY g.id DESC LIMIT 10
        ''', conn)
        st.dataframe(recent_grades, use_container_width=True, hide_index=True)
    else:
        st.info("💡 Все още няма въведени оценки в системата.")

# --- 2. УЧЕНИЦИ ---
elif menu == "👨‍🎓 Ученици":
    st.title("👨‍🎓 Управление на ученици")
    
    with st.container():
        with st.form("add_student_form", clear_on_submit=True):
            st.subheader("✨ Добавяне на нов ученик")
            col1, col2 = st.columns(2)
            name = col1.text_input("Име и фамилия", placeholder="напр. Александър Иванов")
            student_class = col2.text_input("Клас", placeholder="напр. 12А")
            submitted = st.form_submit_button("Регистрирай ученик")
            
            if submitted:
                if name and student_class:
                    c.execute("INSERT INTO students (name, student_class) VALUES (?, ?)", (name, student_class))
                    conn.commit()
                    st.success(f"✨ Успешно добавен ученик: **{name}** ({student_class})")
                else:
                    st.error("⚠️ Моля, попълнете всички задължителни полета.")
                
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("📋 Регистрирани ученици")
    students_df = pd.read_sql_query("SELECT id AS ID, name AS Име, student_class AS Клас FROM students", conn)
    if not students_df.empty:
        st.dataframe(students_df, use_container_width=True, hide_index=True)
    else:
        st.info("Все още няма добавени ученици.")

# --- 3. ОЦЕНКИ ---
elif menu == "📝 Оценки":
    st.title("📝 Академични оценки")
    
    students = c.execute("SELECT id, name, student_class FROM students").fetchall()
    
    if not students:
        st.warning("⚠️ Моля, първо добавете ученици в секция '👨‍🎓 Ученици'.")
    else:
        with st.form("add_grade_form", clear_on_submit=True):
            st.subheader("🎯 Поставяне на оценка")
            student_dict = {f"{s[1]} ({s[2]})": s[0] for s in students}
            selected_student = st.selectbox("Избери ученик", list(student_dict.keys()))
            
            col1, col2, col3 = st.columns(3)
            subject = col1.text_input("Предмет", value="Информатика")
            grade = col2.selectbox("Оценка", [2.00, 3.00, 3.50, 4.00, 4.50, 5.00, 5.50, 6.00], index=7)
            grade_date = col3.date_input("Дата на оценяване", datetime.today())
            
            if st.form_submit_button("Запиши оценката"):
                student_id = student_dict[selected_student]
                c.execute("INSERT INTO grades (student_id, subject, grade, grade_date) VALUES (?, ?, ?, ?)",
                          (student_id, subject, grade, str(grade_date)))
                conn.commit()
                st.success(f"🏆 Успешно записана оценка **{grade}** по **{subject}**!")
                
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("📜 Пълен дневник с оценки")
    all_grades = pd.read_sql_query('''
        SELECT s.name AS Ученик, s.student_class AS Клас, g.subject AS Предмет, 
               g.grade AS Оценка, g.grade_date AS Дата
        FROM grades g
        JOIN students s ON g.student_id = s.id
        ORDER BY g.grade_date DESC
    ''', conn)
    if not all_grades.empty:
        st.dataframe(all_grades, use_container_width=True, hide_index=True)
    else:
        st.info("Няма налични записи в дневника.")

# --- 4. УРОЦИ ---
elif menu == "📚 Уроци":
    st.title("📚 Планиране на уроци")
    
    with st.form("add_lesson_form", clear_on_submit=True):
        st.subheader("📖 Създаване на нов урок")
        col1, col2, col3 = st.columns(3)
        title = col1.text_input("Тема на урока", placeholder="напр. Изкуствен интелект в образованието")
        subject = col2.text_input("Предмет", placeholder="напр. ИТ")
        lesson_date = col3.date_input("Дата на провеждане", datetime.today())
        notes = st.text_area("План на урока / Структура / Задачи")
        
        if st.form_submit_button("Съхрани урока"):
            if title and subject:
                c.execute("INSERT INTO lessons (title, subject, lesson_date, notes) VALUES (?, ?, ?, ?)",
                          (title, subject, str(lesson_date), notes))
                conn.commit()
                st.success(f"✨ Урокът **'{title}'** беше планиран успешно!")
            else:
                st.error("⚠️ Моля, въведете тема и предмет.")
                
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("📅 График с уроци")
    lessons = c.execute("SELECT title, subject, lesson_date, notes FROM lessons ORDER BY lesson_date DESC").fetchall()
    
    if lessons:
        for lesson in lessons:
            with st.expander(f"🗓️ {lesson[2]} | **{lesson[1]}**: {lesson[0]}"):
                st.write(f"**План / Бележки:**")
                st.write(lesson[3] if lesson[3] else "Няма въведени бележки за този урок.")
    else:
        st.info("Все още няма планирани уроци.")

# --- 5. AI АСИСТЕНТ ---
elif menu == "🤖 AI Асистент":
    st.title("🤖 Ексклузивен AI Съветник")
    st.caption("Изберете бърз експертен въпрос или потърсете стратегия за вашите занятия.")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    st.markdown("✨ **Експертни категории:**")
    col_q1, col_q2, col_q3 = st.columns(3)
    
    preset_prompt = None
    if col_q1.button("📝 Стратегия за контролно"):
        preset_prompt = "Как да подготвя учениците за успешно контролно?"
    if col_q2.button("🎯 Интерактивни похвати"):
        preset_prompt = "Дай ми идеи за раздвижване и интерактивност в клас."
    if col_q3.button("⚖️ Управление на класа"):
        preset_prompt = "Как да се справя с ученици, които пречат по време на час?"

    prompt = st.chat_input("Напишете въпрос към вашия асистент...")
    
    if preset_prompt:
        prompt = preset_prompt

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        p_lower = prompt.lower()
        if "контролно" in p_lower or "изпит" in p_lower:
            response_text = """### 📝 Експертна стратегия за контролно:
1. **Пробен тест (Mock Test):** Проведете симулация 15 минути преди същинския изпит.
2. **Прозрачни критерии:** Обявете предварително тежестта на всяка задача.
3. **Анализ на грешките:** Отделете време за преглед на типичните пропуски."""
        elif "урок" in p_lower or "интерактивн" in p_lower or "активност" in p_lower:
            response_text = """### 🎯 Интерактивни методи за модерна класна стая:
1. **Метод 'Мислете-Споделете':** Дайте време за самостоятелен размисъл преди дискусията.
2. **Екипна работа:** Разделете класа на мини-екипи с ролеви задачи.
3. **Бързи проверки:** Използвайте анкети или бързи писмени отговори за обратна връзка."""
        elif "дисциплина" in p_lower or "пречат" in p_lower or "шум" in p_lower:
            response_text = """### ⚖️ Професионално управление на поведението:
1. **Превантивни правила:** Съгласувайте ги съвместно с учениците.
2. **Тихо изчакване:** Спокойният визуален контакт с нарушителя действа моментално.
3. **Позитивно подсилване:** Наблегнете на похвалата към фокусираните ученици."""
        else:
            response_text = f"""Благодаря за запитването: *"{prompt}"*

Като ваш личен експерт ви съветвам да заложите на елегантна структура на преподаване, ясни изисквания и постоянен стимул за развитие на учениците."""

        with st.chat_message("assistant"):
            st.markdown(response_text)
            st.session_state.messages.append({"role": "assistant", "content": response_text})
