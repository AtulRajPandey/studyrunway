from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit as st
today = datetime.now(ZoneInfo(st.context.timezone or "Asia/Kolkata")).date()

st.title("StudyRunway")
st.caption("Missed a study day? Your plan rebuilds from today.")
tasks = st.session_state.setdefault("tasks", [])

with st.form("add", clear_on_submit=True):
    name = st.text_input("Assignment")
    due = st.date_input("Due date", min_value=today)
    hours = st.number_input("Hours needed", 0.5, 100.0, 2.0)
    if st.form_submit_button("Add") and name:
        tasks.append({"name": name, "due": due, "hours": hours, "done": 0.0})

if tasks:
    st.subheader("Log your progress")
    with st.form("log", clear_on_submit=True):
        i = st.selectbox("Which assignment?", range(len(tasks)),
                         format_func=lambda n: tasks[n]["name"])
        worked = st.number_input("Hours completed", 0.0, 100.0, 1.0)
        if st.form_submit_button("Update plan"):
            tasks[i]["done"] = min(tasks[i]["done"] + worked, tasks[i]["hours"])
if tasks:
    with st.expander("Delete an assignment"):
        d = st.selectbox("Choose one", range(len(tasks)),
                         format_func=lambda n: tasks[n]["name"], key="delete_choice")
        if st.button("Delete"):
            tasks.pop(d)
            st.rerun()

plan = {}
for t in tasks:
    left = t["hours"] - t["done"]
    if left > 0:
        days = max((t["due"] - today).days, 1)
        for n in range(days):
            day = today + timedelta(days=n)
            plan[day] = plan.get(day, 0) + left / days

limit = st.slider("Most hours I can study per day", 1, 12, 6)

if tasks:
    st.dataframe(pd.DataFrame(tasks))
    if plan:
        chart = pd.Series({d.isoformat(): h for d, h in plan.items()}, name="Study hours")
        st.bar_chart(chart)
        busy = [d for d, h in plan.items() if h > limit]
        if busy:
            st.warning(f"{len(busy)} day(s) go over your {limit}-hour limit.")
        else:
            st.success("Your plan fits within your daily limit.")
    else:
        st.success("All done! 🎉")