import tkinter as tk
from tkinter import ttk, messagebox

import backend


class SchoolworkReminderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Schoolwork Reminder System")
        self.root.geometry("1050x680")
        self.root.minsize(900, 600)

        backend.create_database()

        self.selected_id = None

        self.setup_style()
        self.create_widgets()
        self.refresh_table()

    def setup_style(self):
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"))
        style.configure("Heading.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10))

    def create_widgets(self):
        title = ttk.Label(
            self.root,
            text="Schoolwork Reminder System",
            style="Title.TLabel"
        )
        title.pack(pady=(15, 5))

        subtitle = ttk.Label(
            self.root,
            text="Track assignments, projects, exams, and other school tasks."
        )
        subtitle.pack(pady=(0, 12))

        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill="both", expand=True)

        form_frame = ttk.LabelFrame(
            main_frame,
            text="Reminder Details",
            padding=12
        )
        form_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(form_frame, text="Task Title", style="Heading.TLabel").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )
        self.title_entry = ttk.Entry(form_frame, width=35)
        self.title_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        ttk.Label(form_frame, text="Subject", style="Heading.TLabel").grid(
            row=0, column=2, sticky="w", padx=5, pady=5
        )
        self.subject_entry = ttk.Entry(form_frame, width=25)
        self.subject_entry.grid(row=0, column=3, sticky="ew", padx=5, pady=5)

        ttk.Label(form_frame, text="Due Date", style="Heading.TLabel").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )
        self.due_date_entry = ttk.Entry(form_frame, width=35)
        self.due_date_entry.insert(0, "YYYY-MM-DD")
        self.due_date_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        ttk.Label(form_frame, text="Priority", style="Heading.TLabel").grid(
            row=1, column=2, sticky="w", padx=5, pady=5
        )
        self.priority_combo = ttk.Combobox(
            form_frame,
            values=["Low", "Medium", "High"],
            state="readonly",
            width=22
        )
        self.priority_combo.set("Medium")
        self.priority_combo.grid(row=1, column=3, sticky="ew", padx=5, pady=5)

        ttk.Label(form_frame, text="Description", style="Heading.TLabel").grid(
            row=2, column=0, sticky="nw", padx=5, pady=5
        )
        self.description_text = tk.Text(
            form_frame,
            height=4,
            width=50,
            font=("Segoe UI", 10)
        )
        self.description_text.grid(
            row=2, column=1, columnspan=3,
            sticky="ew", padx=5, pady=5
        )

        for column in range(4):
            form_frame.columnconfigure(column, weight=1)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(0, 10))

        ttk.Button(
            button_frame,
            text="Add Reminder",
            command=self.add_reminder
        ).pack(side="left", padx=4)

        ttk.Button(
            button_frame,
            text="Update Selected",
            command=self.update_selected
        ).pack(side="left", padx=4)

        ttk.Button(
            button_frame,
            text="Mark Completed",
            command=self.complete_selected
        ).pack(side="left", padx=4)

        ttk.Button(
            button_frame,
            text="Delete Selected",
            command=self.delete_selected
        ).pack(side="left", padx=4)

        ttk.Button(
            button_frame,
            text="Clear Form",
            command=self.clear_form
        ).pack(side="left", padx=4)

        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill="x", pady=(0, 8))

        ttk.Label(search_frame, text="Search:").pack(side="left", padx=(0, 5))

        self.search_entry = ttk.Entry(search_frame, width=40)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", self.search_reminders)

        ttk.Button(
            search_frame,
            text="Refresh",
            command=self.refresh_table
        ).pack(side="left", padx=5)

        self.stats_label = ttk.Label(search_frame, text="")
        self.stats_label.pack(side="right", padx=5)

        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill="both", expand=True)

        columns = (
            "id",
            "title",
            "subject",
            "due_date",
            "priority",
            "status"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Task")
        self.tree.heading("subject", text="Subject")
        self.tree.heading("due_date", text="Due Date")
        self.tree.heading("priority", text="Priority")
        self.tree.heading("status", text="Status")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("title", width=300)
        self.tree.column("subject", width=150)
        self.tree.column("due_date", width=120, anchor="center")
        self.tree.column("priority", width=100, anchor="center")
        self.tree.column("status", width=110, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Treeview tags color whole rows. Completed is muted, overdue
        # stands out first, then due-today, then high priority.
        self.tree.tag_configure("completed", foreground="#6b7280")
        self.tree.tag_configure("overdue", background="#fecaca")
        self.tree.tag_configure("due_today", background="#fde68a")
        self.tree.tag_configure("high", background="#fed7aa")

        self.tree.bind("<<TreeviewSelect>>", self.load_selected)

        legend = ttk.Label(
            main_frame,
            text="Colors:  red = overdue  |  yellow = due today  |  orange = high priority  |  gray text = completed"
        )
        legend.pack(anchor="w", pady=(8, 0))

    def get_form_data(self):
        title = self.title_entry.get().strip()
        subject = self.subject_entry.get().strip()
        due_date = self.due_date_entry.get().strip()
        priority = self.priority_combo.get().strip()
        description = self.description_text.get("1.0", tk.END).strip()

        if not title:
            messagebox.showwarning("Missing Data", "Please enter a task title.")
            return None

        if not subject:
            messagebox.showwarning("Missing Data", "Please enter a subject.")
            return None

        if not due_date:
            messagebox.showwarning("Missing Data", "Please enter a due date.")
            return None

        if due_date == "YYYY-MM-DD":
            messagebox.showwarning(
                "Invalid Date",
                "Enter the due date using YYYY-MM-DD."
            )
            return None

        try:
            from datetime import datetime
            datetime.strptime(due_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Use this date format: YYYY-MM-DD\nExample: 2026-08-25"
            )
            return None

        return title, subject, description, due_date, priority

    def add_reminder(self):
        data = self.get_form_data()

        if data is None:
            return

        backend.add_reminder(*data)

        messagebox.showinfo("Success", "Reminder added successfully.")
        self.clear_form()
        self.refresh_table()

    def update_selected(self):
        if self.selected_id is None:
            messagebox.showwarning(
                "No Selection",
                "Select a reminder from the table first."
            )
            return

        data = self.get_form_data()

        if data is None:
            return

        current = backend.get_reminder(self.selected_id)

        if current is None:
            messagebox.showerror("Error", "The selected reminder no longer exists.")
            self.refresh_table()
            return

        status = current[6]

        backend.update_reminder(
            self.selected_id,
            data[0],
            data[1],
            data[2],
            data[3],
            data[4],
            status
        )

        messagebox.showinfo("Success", "Reminder updated successfully.")
        self.clear_form()
        self.refresh_table()

    def complete_selected(self):
        if self.selected_id is None:
            messagebox.showwarning(
                "No Selection",
                "Select a reminder from the table first."
            )
            return

        backend.mark_completed(self.selected_id)

        messagebox.showinfo("Success", "Reminder marked as completed.")
        self.clear_form()
        self.refresh_table()

    def delete_selected(self):
        if self.selected_id is None:
            messagebox.showwarning(
                "No Selection",
                "Select a reminder from the table first."
            )
            return

        answer = messagebox.askyesno(
            "Confirm Delete",
            "Delete the selected reminder?"
        )

        if answer:
            backend.delete_reminder(self.selected_id)
            messagebox.showinfo("Deleted", "Reminder deleted.")
            self.clear_form()
            self.refresh_table()

    def clear_form(self):
        self.selected_id = None

        self.title_entry.delete(0, tk.END)
        self.subject_entry.delete(0, tk.END)

        self.due_date_entry.delete(0, tk.END)
        self.due_date_entry.insert(0, "YYYY-MM-DD")

        self.priority_combo.set("Medium")

        self.description_text.delete("1.0", tk.END)

        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def load_selected(self, event=None):
        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(selected[0], "values")

        self.selected_id = int(values[0])

        reminder = backend.get_reminder(self.selected_id)

        if reminder is None:
            return

        _, title, subject, description, due_date, priority, status = reminder

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, title)

        self.subject_entry.delete(0, tk.END)
        self.subject_entry.insert(0, subject)

        self.due_date_entry.delete(0, tk.END)
        self.due_date_entry.insert(0, due_date)

        self.priority_combo.set(priority)

        self.description_text.delete("1.0", tk.END)
        self.description_text.insert("1.0", description or "")

    def refresh_table(self):
        search_text = self.search_entry.get().strip() if hasattr(self, "search_entry") else ""

        for item in self.tree.get_children():
            self.tree.delete(item)

        rows = backend.get_reminders(search_text)

        for row in rows:
            reminder_id, title, subject, description, due_date, priority, status = row
            tag = backend.reminder_row_tag(due_date, priority, status)

            self.tree.insert(
                "",
                tk.END,
                values=(
                    reminder_id,
                    title,
                    subject,
                    due_date,
                    priority,
                    status
                ),
                tags=(tag,) if tag else ()
            )

        total, pending, completed, overdue = backend.count_reminders()

        self.stats_label.config(
            text=(
                f"Total: {total}  |  Pending: {pending}  |  "
                f"Overdue: {overdue}  |  Completed: {completed}"
            )
        )

    def search_reminders(self, event=None):
        self.refresh_table()


if __name__ == "__main__":
    root = tk.Tk()
    app = SchoolworkReminderApp(root)
    root.mainloop()
