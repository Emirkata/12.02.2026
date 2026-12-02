import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# --- КОНФИГУРАЦИЯ НА СТРАНИЦАТА ---
st.set_page_config(
    page_title="Учителски Помощник PRO",
    page_icon="🚀",
    layout="wide"
)

# --- МОДЕРЕН CSS ДИЗАЙН ---
st.markdown("""
    <style>
        /* Общ фон и шрифт */
        .main {
            background-color: #f8fafc;
        }
        
        /* Стилове за метриките (картите горе) */
        div[data-testid="metric-container"] {
            background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
            border: none;
            padding: 15px 20px;
            border-radius: 15px;
            color: white;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        }
        div[data-testid="metric-container"] label {
            color: #e0e7ff !important;
            font-weight: 600;
        }
        div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
            color: white !important;
            font-size: 2rem;
            font-weight: 700;
        }

        /* Заглавия */
        h1, h2, h3 {
            color: #1e293b;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        /* Бутони */
        .stButton>button {
            border-radius: 10px;
            font-weight: 600;
            padding: 0.5rem 1rem;
            transition: all 0.3s ease;
        }
        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(99, 102, 241, 0.2);
        }

        /* Странична лента */
        section[data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e2e8f0;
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
st.sidebar.markdown("## 🚀 Учителски PRO")
st.sidebar.markdown("---")
menu = st.sidebar.radio(
    "Навигация",
    ["📊 Табло", "👨‍🎓 Ученици", "📝 Оценки", "📚 Уроци", "🤖 AI Асистент"]
)

# --- 1. ТАБЛО (DASHBOARD) ---
if menu == "📊 Табло":
    st.title("📊 Общ преглед и статистика")
    st.markdown("Добре дошли във вашия интерактивен панел за управление на учебния процес.")
    
    students_df = pd.read_sql_query("SELECT * FROM students", conn)
    lessons_df = pd.read_sql_query("SELECT * FROM lessons", conn)
    grades_df = pd.read_sql_query("SELECT * FROM grades", conn)
    
    # Красиви метрики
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
        st.info("💡 Все още няма въведени оценки. Отидете на секция '📝 Оценки', за да започнете.")

# --- 2. УЧЕНИЦИ ---
elif menu == "👨‍🎓 Ученици":
    st.title("👨‍🎓 Управление на ученици")
    
    with st.container():
        with st.form("add_student_form", clear_on_submit=True):
            st.subheader("➕ Добави нов ученик")
            col1, col2 = st.columns(2)
            name = col1.text_input("Име и фамилия", placeholder="напр. Иван Петров")
            student_class = col2.text_input("Клас", placeholder="напр. 8Б")
            submitted = st.form_submit_button("Запиши ученика")
            
            if submitted:
                if name and student_class:
                    c.execute("INSERT INTO students (name, student_class) VALUES (?, ?)", (name, student_class))
                    conn.commit()
                    st.success(f"✨ Ученикът **{name}** от клас **{student_class}** беше добавен успешно!")
                else:
                    st.error("⚠️ Моля, попълнете всички полета.")
                
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("📋 Списък с регистрирани ученици")
    students_df = pd.read_sql_query("SELECT id AS ID, name AS Име, student_class AS Клас FROM students", conn)
    if not students_df.empty:
        st.dataframe(students_df, use_container_width=True, hide_index=True)
    else:
        st.info("Все още няма добавени ученици.")

# --- 3. ОЦЕНКИ ---
elif menu == "📝 Оценки":
    st.title("📝 Вписване и преглед на оценки")
    
    students = c.execute("SELECT id, name, student_class FROM students").fetchall()
    
    if not students:
        st.warning("⚠️ Първо трябва да добавите ученици в секция '👨‍🎓 Ученици'.")
    else:
        with st.form("add_grade_form", clear_on_submit=True):
            st.subheader("🎯 Постави оценка")
            student_dict = {f"{s[1]} ({s[2]})": s[0] for s in students}
            selected_student = st.selectbox("Избери ученик", list(student_dict.keys()))
            
            col1, col2, col3 = st.columns(3)
            subject = col1.text_input("Предмет", value="Математика")
            grade = col2.selectbox("Оценка", [2.00, 3.00, 3.50, 4.00, 4.50, 5.00, 5.50, 6.00], index=7)
            grade_date = col3.date_input("Дата", datetime.today())
            
            if st.form_submit_button("Запиши оценката"):
                student_id = student_dict[selected_student]
                c.execute("INSERT INTO grades (student_id, subject, grade, grade_date) VALUES (?, ?, ?, ?)",
                          (student_id, subject, grade, str(grade_date)))
                conn.commit()
                st.success(f"🎉 Успешно записихте оценка **{grade}** по **{subject}**!")
                
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("📜 Журнал с оценки")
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
        st.info("Няма налични записи в дневника с оценки.")

# --- 4. УРОЦИ ---
elif menu == "📚 Уроци":
    st.title("📚 Планиране на уроци")
    
    with st.form("add_lesson_form", clear_on_submit=True):
        st.subheader("📖 Добави нов урок")
        col1, col2, col3 = st.columns(3)
        title = col1.text_input("Тема на урока", placeholder="напр. Квадратни уравнения")
        subject = col2.text_input("Предмет", placeholder="напр. Алгебра")
        lesson_date = col3.date_input("Дата на провеждане", datetime.today())
        notes = st.text_area("План на урока / Бележки / Домашна работа")
        
        if st.form_submit_button("Запази урока в програмата"):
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
                st.write(f"**Бележки / План:**")
                st.write(lesson[3] if lesson[3] else "Няма добавени допълнителни бележки.")
    else:
        st.info("Все още няма планирани уроци.")

# --- 5. AI АСИСТЕНТ ---
elif menu == "🤖 AI Асистент":
    st.title("🤖 Интелигентен педагогически съветник")
    st.caption("Изберете бърз въпрос или попитайте каквото ви е нужно за вашите часове.")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    st.markdown("💡 **Бързи предложения за запитване:**")
    col_q1, col_q2, col_q3 = st.columns(3)
    
    preset_prompt = None
    if col_q1.button("📝 Съвети за контролно"):
        preset_prompt = "Как да подготвя учениците за успешно контролно?"
    if col_q2.button("🎯 Идеи за интерактивен урок"):
        preset_prompt = "Дай ми идеи за раздвижване и интерактивност в клас."
    if col_q3.button("⚖️ Справяне с дисциплината"):
        preset_prompt = "Как да се справя с ученици, които пречат по време на час?"

    prompt = st.chat_input("Напишете вашия въпрос тук...")
    
    if preset_prompt:
        prompt = preset_prompt

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        p_lower = prompt.lower()
        if "контролно" in p_lower or "изпит" in p_lower:
            response_text = """### 📝 Стратегия за подготовка за контролно:
1. **Пробен тест (Mock Test):** Направете симулация на изпита в рамките на 15 минути предходния час.
2. **Ясни очаквания:** Публикувайте списък с основните понятия, които ще се изискват.
3. **Обратна връзка:** Фокусирайте се върху типичните грешки от минали години."""
        elif "урок" in p_lower or "интерактивн" in p_lower or "активност" in p_lower:
            response_text = """### 🎯 Интерактивни методи за класната стая:
1. **Метод 'Мислете-Споделете':** Дайте минута самостоятелно време за размисъл, преди да изисквате отговори.
2. **Работа по малки групи:** Възложете на групите да решат мини-казус и да представят решението си за 2 минути.
3. **Бързи анкети:** Използвайте вдигане на ръце или цветни картони за бърза проверка на разбирането."""
        elif "дисциплина" in p_lower or "пречат" in p_lower or "шум" in p_lower:
            response_text = """### ⚖️ Подходи за управление на класа:
1. **Превантивни правила:** Създайте правилата съвместно с учениците още в началото на срока.
2. **Тихо изчакване:** Понякога спирането на говоренето и спокойният визуален контакт с нарушителя действат най-бързо.
3. **Позитивно подсилване:** Отбелязвайте публично тихите и ангажирани ученици."""
        else:
            response_text = f"""Благодаря за въпроса: *"{prompt}"*

Като вашият асистент ви съветвам да заложите на структуриран подход, открита комуникация с учениците и редовно проследяване на напредъка им чрез вградената ни система за оценки."""

        with st.chat_message("assistant"):
            st.markdown(response_text)
            st.session_state.messages.append({"role": "assistant", "content": response_text})

        with st.chat_message("assistant"):
            st.markdown(response_text)
            st.session_state.messages.append({"role": "assistant", "content": response_text})
