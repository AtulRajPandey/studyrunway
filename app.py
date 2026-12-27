from datetime import date, timedelta
import pandas as pd
import streamlit as st

st.title("StudyRunway")
tasks = st.session_state.setdefault("tasks", [])

with st.form("add", clear_on_submit=True):
    name = st.text_input("Assignment")
    due = st.date_input("Due date", min_value=date.today())
    hours = st.number_input("Hours needed", 0.5, 100.0, 2.0)
    if st.form_submit_button("Add") and name:
        tasks.append({"name": name, "due": due, "hours": hours})

plan = {}
for t in tasks:
    days = max((t["due"] - date.today()).days, 1)
    for i in range(days):
        day = date.today() + timedelta(days=i)
        plan[day] = plan.get(day, 0) + t["hours"] / days

limit = st.slider("Most hours I can study per day", 1, 12, 6)

if tasks:
    st.dataframe(pd.DataFrame(tasks))
    chart = pd.Series({d.isoformat(): h for d, h in plan.items()}, name="Study hours")
    st.bar_chart(chart)
    busy = [d for d, h in plan.items() if h > limit]
    if busy:
        st.warning(f"{len(busy)} day(s) go over your {limit}-hour limit. Start earlier or cut back.")
    else:
        st.success("Your plan fits within your daily limit.")