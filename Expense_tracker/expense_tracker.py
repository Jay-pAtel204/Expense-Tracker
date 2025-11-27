import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import sqlite3
import csv
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import json

class ExpenseTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Expense Tracker")
        self.root.geometry("1200x700")
        self.root.configure(bg="#f0f0f0")
        
        # Initialize database
        self.init_database()
        
        # Categories
        self.categories = ["Food", "Transportation", "Entertainment", "Bills", 
                          "Shopping", "Healthcare", "Education", "Other"]
        
        # Create main UI
        self.create_widgets()
        self.load_expenses()
        self.update_summary()
        
    def init_database(self):
        """Initialize SQLite database"""
        self.conn = sqlite3.connect('expenses.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                payment_method TEXT
            )
        ''')
        self.conn.commit()
        
    def create_widgets(self):
        """Create all UI widgets"""
        # Title
        title = tk.Label(self.root, text="💰 Personal Expense Tracker", 
                        font=("Arial", 24, "bold"), bg="#f0f0f0", fg="#2c3e50")
        title.pack(pady=20)
        
        # Main container
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left panel - Input form
        left_frame = tk.LabelFrame(main_frame, text="Add Expense", 
                                   font=("Arial", 12, "bold"), bg="white", 
                                   relief=tk.RAISED, borderwidth=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10), pady=5)
        
        # Date
        tk.Label(left_frame, text="Date:", font=("Arial", 10), bg="white").grid(
            row=0, column=0, sticky="w", padx=10, pady=10)
        self.date_entry = tk.Entry(left_frame, font=("Arial", 10), width=25)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # Category
        tk.Label(left_frame, text="Category:", font=("Arial", 10), bg="white").grid(
            row=1, column=0, sticky="w", padx=10, pady=10)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(left_frame, textvariable=self.category_var,
                                          values=self.categories, font=("Arial", 10), 
                                          width=23, state="readonly")
        self.category_combo.current(0)
        self.category_combo.grid(row=1, column=1, padx=10, pady=10)
        
        # Amount
        tk.Label(left_frame, text="Amount ($):", font=("Arial", 10), bg="white").grid(
            row=2, column=0, sticky="w", padx=10, pady=10)
        self.amount_entry = tk.Entry(left_frame, font=("Arial", 10), width=25)
        self.amount_entry.grid(row=2, column=1, padx=10, pady=10)
        
        # Description
        tk.Label(left_frame, text="Description:", font=("Arial", 10), bg="white").grid(
            row=3, column=0, sticky="w", padx=10, pady=10)
        self.desc_entry = tk.Entry(left_frame, font=("Arial", 10), width=25)
        self.desc_entry.grid(row=3, column=1, padx=10, pady=10)
        
        # Payment Method
        tk.Label(left_frame, text="Payment:", font=("Arial", 10), bg="white").grid(
            row=4, column=0, sticky="w", padx=10, pady=10)
        self.payment_var = tk.StringVar()
        payment_methods = ["Cash", "Credit Card", "Debit Card", "UPI", "Net Banking"]
        self.payment_combo = ttk.Combobox(left_frame, textvariable=self.payment_var,
                                         values=payment_methods, font=("Arial", 10),
                                         width=23, state="readonly")
        self.payment_combo.current(0)
        self.payment_combo.grid(row=4, column=1, padx=10, pady=10)
        
        # Buttons
        button_frame = tk.Frame(left_frame, bg="white")
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        add_btn = tk.Button(button_frame, text="Add Expense", command=self.add_expense,
                           bg="#27ae60", fg="white", font=("Arial", 11, "bold"),
                           width=12, cursor="hand2")
        add_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = tk.Button(button_frame, text="Clear", command=self.clear_inputs,
                             bg="#95a5a6", fg="white", font=("Arial", 11, "bold"),
                             width=12, cursor="hand2")
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        # Summary frame
        summary_frame = tk.LabelFrame(left_frame, text="Summary", 
                                     font=("Arial", 11, "bold"), bg="white")
        summary_frame.grid(row=6, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        
        self.total_label = tk.Label(summary_frame, text="Total Expenses: $0.00",
                                    font=("Arial", 12, "bold"), bg="white", fg="#e74c3c")
        self.total_label.pack(pady=10)
        
        self.count_label = tk.Label(summary_frame, text="Total Transactions: 0",
                                    font=("Arial", 10), bg="white")
        self.count_label.pack(pady=5)
        
        # Export/Delete buttons
        action_frame = tk.Frame(left_frame, bg="white")
        action_frame.grid(row=7, column=0, columnspan=2, pady=10)
        
        export_btn = tk.Button(action_frame, text="Export CSV", command=self.export_csv,
                              bg="#3498db", fg="white", font=("Arial", 10),
                              width=12, cursor="hand2")
        export_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = tk.Button(action_frame, text="Delete Selected", 
                              command=self.delete_expense,
                              bg="#e74c3c", fg="white", font=("Arial", 10),
                              width=12, cursor="hand2")
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Right panel - Table and Chart
        right_frame = tk.Frame(main_frame, bg="#f0f0f0")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Table tab
        table_frame = tk.Frame(self.notebook, bg="white")
        self.notebook.add(table_frame, text="Transactions")
        
        # Search bar
        search_frame = tk.Frame(table_frame, bg="white")
        search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(search_frame, text="Search:", font=("Arial", 10), bg="white").pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 10), width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.load_expenses())
        
        filter_label = tk.Label(search_frame, text="Filter by:", font=("Arial", 10), bg="white")
        filter_label.pack(side=tk.LEFT, padx=(20, 5))
        
        self.filter_var = tk.StringVar(value="All")
        filter_combo = ttk.Combobox(search_frame, textvariable=self.filter_var,
                                    values=["All"] + self.categories, 
                                    width=15, state="readonly")
        filter_combo.pack(side=tk.LEFT)
        filter_combo.bind('<<ComboboxSelected>>', lambda e: self.load_expenses())
        
        # Treeview
        tree_scroll = tk.Scrollbar(table_frame)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree = ttk.Treeview(table_frame, columns=("ID", "Date", "Category", 
                                                        "Amount", "Description", "Payment"),
                                 show="headings", yscrollcommand=tree_scroll.set,
                                 height=20)
        tree_scroll.config(command=self.tree.yview)
        
        # Define columns
        self.tree.heading("ID", text="ID")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Category", text="Category")
        self.tree.heading("Amount", text="Amount")
        self.tree.heading("Description", text="Description")
        self.tree.heading("Payment", text="Payment Method")
        
        self.tree.column("ID", width=50)
        self.tree.column("Date", width=100)
        self.tree.column("Category", width=120)
        self.tree.column("Amount", width=100)
        self.tree.column("Description", width=200)
        self.tree.column("Payment", width=120)
        
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Chart tab
        chart_frame = tk.Frame(self.notebook, bg="white")
        self.notebook.add(chart_frame, text="Analytics")
        
        self.figure = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, chart_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        chart_btn = tk.Button(chart_frame, text="Refresh Chart", 
                             command=self.update_chart,
                             bg="#9b59b6", fg="white", font=("Arial", 10, "bold"),
                             cursor="hand2")
        chart_btn.pack(pady=10)
        
        self.update_chart()
        
    def add_expense(self):
        """Add expense to database"""
        try:
            date = self.date_entry.get()
            category = self.category_var.get()
            amount = float(self.amount_entry.get())
            description = self.desc_entry.get()
            payment = self.payment_var.get()
            
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be greater than 0")
                return
            
            # Validate date format
            datetime.strptime(date, "%Y-%m-%d")
            
            self.cursor.execute('''
                INSERT INTO expenses (date, category, amount, description, payment_method)
                VALUES (?, ?, ?, ?, ?)
            ''', (date, category, amount, description, payment))
            self.conn.commit()
            
            messagebox.showinfo("Success", "Expense added successfully!")
            self.clear_inputs()
            self.load_expenses()
            self.update_summary()
            self.update_chart()
            
        except ValueError:
            messagebox.showerror("Error", "Invalid date or amount format")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add expense: {str(e)}")
    
    def load_expenses(self):
        """Load expenses from database"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get search and filter values
        search_term = self.search_entry.get().lower()
        filter_category = self.filter_var.get()
        
        # Build query
        query = "SELECT * FROM expenses WHERE 1=1"
        params = []
        
        if search_term:
            query += " AND (description LIKE ? OR category LIKE ?)"
            params.extend([f"%{search_term}%", f"%{search_term}%"])
        
        if filter_category != "All":
            query += " AND category = ?"
            params.append(filter_category)
        
        query += " ORDER BY date DESC"
        
        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        
        for row in rows:
            self.tree.insert("", tk.END, values=(row[0], row[1], row[2], 
                                                 f"${row[3]:.2f}", row[4], row[5]))
    
    def delete_expense(self):
        """Delete selected expense"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an expense to delete")
            return
        
        if messagebox.askyesno("Confirm", "Delete selected expense?"):
            for item in selected:
                expense_id = self.tree.item(item)['values'][0]
                self.cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
            
            self.conn.commit()
            self.load_expenses()
            self.update_summary()
            self.update_chart()
            messagebox.showinfo("Success", "Expense deleted successfully!")
    
    def clear_inputs(self):
        """Clear all input fields"""
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.category_combo.current(0)
        self.amount_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.payment_combo.current(0)
    
    def update_summary(self):
        """Update summary statistics"""
        self.cursor.execute("SELECT SUM(amount), COUNT(*) FROM expenses")
        result = self.cursor.fetchone()
        total = result[0] if result[0] else 0
        count = result[1] if result[1] else 0
        
        self.total_label.config(text=f"Total Expenses: ${total:.2f}")
        self.count_label.config(text=f"Total Transactions: {count}")
    
    def update_chart(self):
        """Update analytics chart"""
        self.figure.clear()
        
        self.cursor.execute('''
            SELECT category, SUM(amount) 
            FROM expenses 
            GROUP BY category
        ''')
        data = self.cursor.fetchall()
        
        if not data:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, 'No data available', 
                   ha='center', va='center', fontsize=14)
            self.canvas.draw()
            return
        
        categories = [row[0] for row in data]
        amounts = [row[1] for row in data]
        
        # Create pie chart
        ax1 = self.figure.add_subplot(121)
        colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc', 
                 '#c2c2f0', '#ffb3e6', '#c2f0c2']
        ax1.pie(amounts, labels=categories, autopct='%1.1f%%', colors=colors[:len(categories)])
        ax1.set_title('Expenses by Category', fontsize=12, fontweight='bold')
        
        # Create bar chart
        ax2 = self.figure.add_subplot(122)
        ax2.bar(categories, amounts, color=colors[:len(categories)])
        ax2.set_xlabel('Category', fontweight='bold')
        ax2.set_ylabel('Amount ($)', fontweight='bold')
        ax2.set_title('Category Comparison', fontsize=12, fontweight='bold')
        ax2.tick_params(axis='x', rotation=45)
        
        self.figure.tight_layout()
        self.canvas.draw()
    
    def export_csv(self):
        """Export expenses to CSV"""
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if file_path:
                self.cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
                rows = self.cursor.fetchall()
                
                with open(file_path, 'w', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow(['ID', 'Date', 'Category', 'Amount', 
                                   'Description', 'Payment Method'])
                    writer.writerows(rows)
                
                messagebox.showinfo("Success", f"Data exported to {file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {str(e)}")
    
    def __del__(self):
        """Close database connection"""
        if hasattr(self, 'conn'):
            self.conn.close()

def main():
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()



