import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# --- КОНФИГУРАЦИЯ НА СТРАНИЦАТА ---
st.set_page_config(
    page_title="Учителски Помощник",
    page_icon="🎓",
    layout="wide"
)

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

# --- СТРАНИЧНО МЕНЮ И НАСТРОЙКИ ---
st.sidebar.title("🎓 Учителски Помощник")
menu = st.sidebar.radio(
    "Навигация",
    ["📊 Табло", "👨‍🎓 Ученици", "📝 Оценки", "📚 Уроци", "🤖 AI Асистент (Локален)"]
)

# --- 1. ТАБЛО (DASHBOARD) ---
if menu == "📊 Табло":
    st.title("📊 Общ преглед")
    
    students_df = pd.read_sql_query("SELECT * FROM students", conn)
    lessons_df = pd.read_sql_query("SELECT * FROM lessons", conn)
    grades_df = pd.read_sql_query("SELECT * FROM grades", conn)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Общо ученици", len(students_df))
    col2.metric("Планирани уроци", len(lessons_df))
    avg_grade = round(grades_df["grade"].mean(), 2) if not grades_df.empty else 0.0
    col3.metric("Среден успех", avg_grade)
    
    st.markdown("---")
    st.subheader("Последни вписани оценки")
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
        st.info("Все още няма въведени оценки.")

# --- 2. УЧЕНИЦИ ---
elif menu == "👨‍🎓 Ученици":
    st.title("👨‍🎓 Управление на ученици")
    
    with st.form("add_student_form", clear_on_submit=True):
        st.subheader("Добави нов ученик")
        col1, col2 = st.columns(2)
        name = col1.text_input("Име и фамилия")
        student_class = col2.text_input("Клас (напр. 7А)")
        submitted = st.form_submit_button("Добави ученик")
        
        if submitted:
            if name and student_class:
                c.execute("INSERT INTO students (name, student_class) VALUES (?, ?)", (name, student_class))
                conn.commit()
                st.success(f"Ученикът {name} ({student_class}) беше добавен успешно!")
            else:
                st.error("Моля, попълнете всички полета.")
                
    st.markdown("---")
    st.subheader("Списък с ученици")
    students_df = pd.read_sql_query("SELECT id AS ID, name AS Име, student_class AS Клас FROM students", conn)
    st.dataframe(students_df, use_container_width=True, hide_index=True)

# --- 3. ОЦЕНКИ ---
elif menu == "📝 Оценки":
    st.title("📝 Вписване и преглед на оценки")
    
    students = c.execute("SELECT id, name, student_class FROM students").fetchall()
    
    if not students:
        st.warning("Първо добавете ученици в секция '👨‍🎓 Ученици'.")
    else:
        with st.form("add_grade_form", clear_on_submit=True):
            st.subheader("Постави оценка")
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
                st.success("Оценката е записана!")
                
    st.markdown("---")
    st.subheader("Всички оценки")
    all_grades = pd.read_sql_query('''
        SELECT s.name AS Ученик, s.student_class AS Клас, g.subject AS Предмет, 
               g.grade AS Оценка, g.grade_date AS Дата
        FROM grades g
        JOIN students s ON g.student_id = s.id
        ORDER BY g.grade_date DESC
    ''', conn)
    st.dataframe(all_grades, use_container_width=True, hide_index=True)

# --- 4. УРОЦИ ---
elif menu == "📚 Уроци":
    st.title("📚 Планиране на уроци")
    
    with st.form("add_lesson_form", clear_on_submit=True):
        st.subheader("Добави нов урок")
        col1, col2, col3 = st.columns(3)
        title = col1.text_input("Тема на урока")
        subject = col2.text_input("Предмет")
        lesson_date = col3.date_input("Дата на провеждане", datetime.today())
        notes = st.text_area("План на урока / Бележки / Домашна работа")
        
        if st.form_submit_button("Запази урока"):
            if title and subject:
                c.execute("INSERT INTO lessons (title, subject, lesson_date, notes) VALUES (?, ?, ?, ?)",
                          (title, subject, str(lesson_date), notes))
                conn.commit()
                st.success("Урокът е добавен в програмата!")
            else:
                st.error("Моля, въведете тема и предмет.")
                
    st.markdown("---")
    st.subheader("Програма с уроци")
    lessons = c.execute("SELECT title, subject, lesson_date, notes FROM lessons ORDER BY lesson_date DESC").fetchall()
    for lesson in lessons:
        with st.expander(f"📅 {lesson[2]} | {lesson[1]}: {lesson[0]}"):
            st.write(lesson[3] if lesson[3] else "Няма добавени бележки.")

# --- 5. AI АСИСТЕНТ (ЛОКАЛЕН - БЕЗ API КЛЮЧ) ---
elif menu == "🤖 AI Асистент (Локален)":
    st.title("🤖 Локален педагогически съветник")
    st.caption("Избери готов шаблон или задай въпрос – асистентът ще ти отговори на базата на вградени учителски стратегии.")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Бързи бутони за по-улеснено ползване
    st.markdown("💡 **Бързи въпроси:**")
    col_q1, col_q2, col_q3 = st.columns(3)
    
    preset_prompt = None
    if col_q1.button("📝 Съвети за контролно"):
        preset_prompt = "Как да подготвя учениците за успешно контролно?"
    if col_q2.button("🎯 Идеи за интерактивен урок"):
        preset_prompt = "Дай ми идеи за раздвижване и интерактивност в клас."
    if col_q3.button("⚖️ Справяне с дисциплината"):
        preset_prompt = "Как да се справя с ученици, които пречат по време на час?"

    prompt = st.chat_input("Или напиши въпрос тук...")
    
    if preset_prompt:
        prompt = preset_prompt

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Генериране на интелигентен отговор без нужда от външен API ключ
        response_text = ""
        p_lower = prompt.lower()
        
        if "контролно" in p_lower or "изпит" in p_lower:
            response_text = """### 📝 Съвети за подготовка за контролно:
1. **Направете пробен тест (Mock test):** Един урок преди контролното пуснете кратки тренировъчни задачи със същия формат.
2. **Ясни критерии:** Обявете предварително кои теми ще се включват и каква е тежестта на задачите.
3. **Консултация:** Отделете 15 минути за отговори на въпроси преди самото изпитване."""
        elif "урок" in p_lower or "интерактивн" in p_lower or "активност" in p_lower:
            response_text = """### 🎯 Идеи за интерактивен час:
1. **Метод 'Мислете-Споделете-Обсъдете':** Задайте въпрос, дайте 1 минута на учениците да помислят самостоятелно, след това да го обсъдят по двойки и накрая споделете пред целия клас.
2. **Кратки игри за преговор:** Използвайте бързи куизове с въпроси (напр. истина/лъжа с вдигане на ръка).
3. **Ролеви игри:** Разделете ги на групи, в които всяка група защитава различна гледна точка по темата."""
        elif "дисциплина" in p_lower or "пречат" in p_lower or "шум" in p_lower:
            response_text = """### ⚖️ Съвети за управление на дисциплината:
1. **Установяване на правила от рано:** Правилата трябва да са кратки и ясни, съгласувани заедно с класа.
2. **Позитивно подкрепяне:** Хвалете учениците, които спазват правилата, вместо непрекъснато да мъмрите нарушителите.
3. **Индивидуален подход:** Поговорим с ученика насаме след часа, за да разберете причината за поведението му, вместо да го изкарвате пред целия клас."""
        else:
            response_text = f"""Благодаря за въпроса: *"{prompt}"*

Като твой локален помощник ти препоръчвам да заложиш на:
- Добра структура и ясни инструкции към учениците.
- Редовна обратна връзка (похвала при успехи и конструктивна критика при пропуски).
- Разнообразни методи на изпитване (устно, писмено и чрез проектна работа)."""

        with st.chat_message("assistant"):
            st.markdown(response_text)
            st.session_state.messages.append({"role": "assistant", "content": response_text})
