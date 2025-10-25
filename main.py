import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime

# Connect to SQLite database
conn = sqlite3.connect('todo.db')
c = conn.cursor()
c.execute('''
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task TEXT,
        priority TEXT,
        deadline TEXT
    )
''')
conn.commit()

# Functions
def add_task():
    task = entry_task.get()
    priority = priority_var.get()
    deadline = entry_deadline.get()
    if not task or not priority or not deadline:
        messagebox.showwarning("Input Error", "Fill all fields!")
        return
    try:
        datetime.strptime(deadline, "%Y-%m-%d")
    except ValueError:
        messagebox.showerror("Date Error", "Use YYYY-MM-DD format")
        return
    c.execute("INSERT INTO tasks (task, priority, deadline) VALUES (?, ?, ?)", (task, priority, deadline))
    conn.commit()
    entry_task.delete(0, tk.END)
    entry_deadline.delete(0, tk.END)
    load_tasks()

def delete_task():
    selected = tree.selection()
    if not selected:
        return
    for item in selected:
        c.execute("DELETE FROM tasks WHERE id=?", (tree.item(item)['values'][0],))
    conn.commit()
    load_tasks()

def load_tasks():
    for row in tree.get_children():
        tree.delete(row)
    tasks = c.execute("SELECT * FROM tasks ORDER BY CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END, deadline").fetchall()
    for task in tasks:
        task_id, t, p, d = task
        color = 'red' if datetime.strptime(d, "%Y-%m-%d") < datetime.today() else 'black'
        tree.insert("", tk.END, values=(task_id, t, p, d), tags=('overdue',) if color=='red' else ())
    tree.tag_configure('overdue', foreground='red')

# GUI
root = tk.Tk()
root.title("Smart To-Do List")
root.geometry("500x400")

tk.Label(root, text="Task").pack(pady=5)
entry_task = tk.Entry(root, width=50)
entry_task.pack(pady=5)

tk.Label(root, text="Priority").pack(pady=5)
priority_var = tk.StringVar()
priority_options = ttk.Combobox(root, textvariable=priority_var, values=["High", "Medium", "Low"], state="readonly")
priority_options.pack(pady=5)

tk.Label(root, text="Deadline (YYYY-MM-DD)").pack(pady=5)
entry_deadline = tk.Entry(root)
entry_deadline.pack(pady=5)

tk.Button(root, text="Add Task", command=add_task).pack(pady=10)
tk.Button(root, text="Delete Selected", command=delete_task).pack(pady=5)

tree = ttk.Treeview(root, columns=("ID", "Task", "Priority", "Deadline"), show="headings")
tree.heading("ID", text="ID")
tree.heading("Task", text="Task")
tree.heading("Priority", text="Priority")
tree.heading("Deadline", text="Deadline")
tree.pack(pady=10, fill=tk.BOTH, expand=True)

load_tasks()
root.mainloop()
