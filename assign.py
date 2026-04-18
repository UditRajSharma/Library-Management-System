import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

class LibraryManagementSystem:
    def __init__(self, filename="library_data.json"):
        self.filename = filename
        self.books = {}
        self.issued_books = {}
        self.load_data()
    
    def load_data(self):
        if os.path.exists(self.filename):
            with open(self.filename, 'r') as f:
                data = json.load(f)
                self.books = data.get("books", {})
                self.issued_books = data.get("issued_books", {})
    
    def save_data(self):
        with open(self.filename, 'w') as f:
            json.dump({"books": self.books, "issued_books": self.issued_books}, f, indent=2)
    
    def add_book(self, book_id, title, author):
        if book_id in self.books:
            return False, "Book ID already exists!"
        self.books[book_id] = {"title": title, "author": author, "available": True}
        self.save_data()
        return True, f"Book '{title}' added successfully!"
    
    def issue_book(self, book_id, member_name):
        if book_id not in self.books:
            return False, "Book ID not found!"
        if not self.books[book_id]["available"]:
            return False, "Book is not available!"
        self.books[book_id]["available"] = False
        self.issued_books[book_id] = {"member": member_name, "date": datetime.now().strftime("%Y-%m-%d")}
        self.save_data()
        return True, f"Book issued to {member_name}!"
    
    def return_book(self, book_id):
        if book_id not in self.books:
            return False, "Book ID not found!"
        if self.books[book_id]["available"]:
            return False, "Book is already available!"
        self.books[book_id]["available"] = True
        if book_id in self.issued_books:
            del self.issued_books[book_id]
        self.save_data()
        return True, "Book returned successfully!"
    
    def get_available_books(self):
        return {bid: book for bid, book in self.books.items() if book["available"]}
    
    def search_book(self, title):
        return {bid: book for bid, book in self.books.items() if title.lower() in book['title'].lower()}


class LibraryGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("800x600")
        self.root.configure(bg="#f4f4f9")
        
        style = ttk.Style()
        if 'clam' in style.theme_names():
            style.theme_use('clam')
            
        style.configure("TButton", padding=6, relief="flat", background="#4a90e2", foreground="white", font=("Helvetica", 10, "bold"))
        style.map("TButton", background=[('active', '#357abd')])
        style.configure("TLabel", background="#f4f4f9", font=("Helvetica", 11))
        style.configure("TFrame", background="#f4f4f9")
        style.configure("Treeview", font=("Helvetica", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Helvetica", 11, "bold"), background="#e1e1e1", foreground="#333333")

        self.library = LibraryManagementSystem()
        self.create_widgets()
        self.display_books()
    
    def create_widgets(self):
        # Header
        header_frame = ttk.Frame(self.root)
        header_frame.pack(fill=tk.X, pady=10)
        header_label = tk.Label(header_frame, text="📖 Library Management System", font=("Helvetica", 18, "bold"), bg="#f4f4f9", fg="#333333")
        header_label.pack()

        # Main content area
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Left panel (Buttons)
        left_panel = ttk.Frame(main_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))

        ttk.Button(left_panel, text="➕ Add Book", command=self.add_book_window, width=20).pack(pady=10)
        ttk.Button(left_panel, text="📤 Issue Book", command=self.issue_book_window, width=20).pack(pady=10)
        ttk.Button(left_panel, text="📥 Return Book", command=self.return_book_window, width=20).pack(pady=10)
        ttk.Button(left_panel, text="📋 Show All", command=self.display_books, width=20).pack(pady=10)
        ttk.Button(left_panel, text="🔍 Search", command=self.search_book_window, width=20).pack(pady=10)

        # Right panel (Treeview)
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Treeview Scrollbar
        tree_scroll = ttk.Scrollbar(right_panel)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        columns = ("ID", "Title", "Author", "Status")
        self.tree = ttk.Treeview(right_panel, columns=columns, show="headings", yscrollcommand=tree_scroll.set)
        
        self.tree.heading("ID", text="ID")
        self.tree.heading("Title", text="Title")
        self.tree.heading("Author", text="Author")
        self.tree.heading("Status", text="Status")

        self.tree.column("ID", width=70, anchor=tk.CENTER)
        self.tree.column("Title", width=230, anchor=tk.W)
        self.tree.column("Author", width=150, anchor=tk.W)
        self.tree.column("Status", width=100, anchor=tk.CENTER)

        self.tree.pack(fill=tk.BOTH, expand=True)
        tree_scroll.config(command=self.tree.yview)

    def center_window(self, win, width=300, height=200):
        win.update_idletasks()
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')
        win.resizable(False, False)

    def add_book_window(self):
        top = tk.Toplevel(self.root)
        top.title("Add New Book")
        self.center_window(top, 320, 220)
        top.configure(bg="#f4f4f9")
        top.grab_set()

        frame = ttk.Frame(top, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Book ID:").grid(row=0, column=0, pady=8, sticky=tk.W)
        book_id = ttk.Entry(frame, width=25)
        book_id.grid(row=0, column=1, pady=8, padx=10)

        ttk.Label(frame, text="Title:").grid(row=1, column=0, pady=8, sticky=tk.W)
        title = ttk.Entry(frame, width=25)
        title.grid(row=1, column=1, pady=8, padx=10)

        ttk.Label(frame, text="Author:").grid(row=2, column=0, pady=8, sticky=tk.W)
        author = ttk.Entry(frame, width=25)
        author.grid(row=2, column=1, pady=8, padx=10)
        
        def submit():
            b_id = book_id.get().strip()
            b_title = title.get().strip()
            b_author = author.get().strip()
            if not b_id or not b_title or not b_author:
                messagebox.showerror("Error", "All fields are required!", parent=top)
                return
            success, msg = self.library.add_book(b_id, b_title, b_author)
            if success:
                messagebox.showinfo("Success", msg, parent=top)
                self.display_books()
                top.destroy()
            else:
                messagebox.showerror("Error", msg, parent=top)
        
        ttk.Button(frame, text="Add Book", command=submit).grid(row=3, column=0, columnspan=2, pady=15)
        book_id.focus()

    def issue_book_window(self):
        top = tk.Toplevel(self.root)
        top.title("Issue Book")
        self.center_window(top, 320, 180)
        top.configure(bg="#f4f4f9")
        top.grab_set()

        frame = ttk.Frame(top, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Book ID:").grid(row=0, column=0, pady=8, sticky=tk.W)
        book_id = ttk.Entry(frame, width=25)
        book_id.grid(row=0, column=1, pady=8, padx=10)

        ttk.Label(frame, text="Member Name:").grid(row=1, column=0, pady=8, sticky=tk.W)
        member = ttk.Entry(frame, width=25)
        member.grid(row=1, column=1, pady=8, padx=10)
        
        def submit():
            b_id = book_id.get().strip()
            mem = member.get().strip()
            if not b_id or not mem:
                messagebox.showerror("Error", "All fields are required!", parent=top)
                return
            success, msg = self.library.issue_book(b_id, mem)
            if success:
                messagebox.showinfo("Success", msg, parent=top)
                self.display_books()
                top.destroy()
            else:
                messagebox.showerror("Error", msg, parent=top)
        
        ttk.Button(frame, text="Issue", command=submit).grid(row=2, column=0, columnspan=2, pady=15)
        book_id.focus()

    def return_book_window(self):
        top = tk.Toplevel(self.root)
        top.title("Return Book")
        self.center_window(top, 300, 140)
        top.configure(bg="#f4f4f9")
        top.grab_set()

        frame = ttk.Frame(top, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Book ID:").grid(row=0, column=0, pady=8, sticky=tk.W)
        book_id = ttk.Entry(frame, width=20)
        book_id.grid(row=0, column=1, pady=8, padx=10)
        
        def submit():
            b_id = book_id.get().strip()
            if not b_id:
                messagebox.showerror("Error", "Please enter a Book ID!", parent=top)
                return
            success, msg = self.library.return_book(b_id)
            if success:
                messagebox.showinfo("Success", msg, parent=top)
                self.display_books()
                top.destroy()
            else:
                messagebox.showerror("Error", msg, parent=top)
                
        ttk.Button(frame, text="Return", command=submit).grid(row=1, column=0, columnspan=2, pady=15)
        book_id.focus()

    def update_treeview(self, books_dict):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for bid, book in books_dict.items():
            status = "Available" if book["available"] else "Issued"
            self.tree.insert("", tk.END, values=(bid, book['title'], book['author'], status))

    def display_books(self):
        self.update_treeview(self.library.books)

    def search_book_window(self):
        top = tk.Toplevel(self.root)
        top.title("Search Book")
        self.center_window(top, 300, 140)
        top.configure(bg="#f4f4f9")
        top.grab_set()

        frame = ttk.Frame(top, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Title:").grid(row=0, column=0, pady=8, sticky=tk.W)
        title = ttk.Entry(frame, width=20)
        title.grid(row=0, column=1, pady=8, padx=10)
        
        def submit():
            t = title.get().strip()
            if not t:
                messagebox.showerror("Error", "Please enter a title to search!", parent=top)
                return
            results = self.library.search_book(t)
            if not results:
                messagebox.showinfo("Not Found", f"No books found matching '{t}'.", parent=top)
            else:
                self.update_treeview(results)
            top.destroy()

        ttk.Button(frame, text="Search", command=submit).grid(row=1, column=0, columnspan=2, pady=15)
        title.focus()


if __name__ == "__main__":
    root = tk.Tk()
    gui = LibraryGUI(root)
    root.mainloop()