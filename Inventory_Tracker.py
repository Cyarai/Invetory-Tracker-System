import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# Configuration
INV_FILE = "inventory_data.json"
USER_FILE = "users.json"

class LoginSystem:
    def __init__(self, root, login_success_callback):
        self.root = root
        self.callback = login_success_callback
        self.root.title("System Authentication")
        self.root.geometry("400x350")
        
        self.users = self.load_users()
        self.create_widgets()

    def load_users(self):
        if os.path.exists(USER_FILE):
            with open(USER_FILE, 'r') as f:
                return json.load(f)
        return {"admin": {"password": "123", "role": "admin"}}

    def save_users(self):
        with open(USER_FILE, 'w') as f:
            json.dump(self.users, f, indent=4)

    def create_widgets(self):
        self.frame = ttk.Frame(self.root, padding=30)
        self.frame.pack(expand=True)

        ttk.Label(self.frame, text="Inventory Portal", font=("Helvetica", 18, "bold")).grid(row=0, columnspan=2, pady=15)
        
        ttk.Label(self.frame, text="Username:").grid(row=1, column=0, sticky="w", pady=5)
        self.ent_user = ttk.Entry(self.frame, width=25)
        self.ent_user.grid(row=1, column=1, pady=5)

        ttk.Label(self.frame, text="Password:").grid(row=2, column=0, sticky="w", pady=5)
        self.ent_pass = ttk.Entry(self.frame, show="*", width=25)
        self.ent_pass.grid(row=2, column=1, pady=5)

        btn_row = ttk.Frame(self.frame)
        btn_row.grid(row=3, columnspan=2, pady=20)
        
        ttk.Button(btn_row, text="Login", command=self.login, width=10).pack(side="left", padx=5)
        ttk.Button(btn_row, text="Sign Up", command=self.signup, width=10).pack(side="left", padx=5)

    def login(self):
        u, p = self.ent_user.get(), self.ent_pass.get()
        if u in self.users and self.users[u]["password"] == p:
            role = self.users[u]["role"]
            self.frame.destroy()
            self.callback(u, role)
        else:
            messagebox.showerror("Error", "Invalid credentials")

    def signup(self):
        u, p = self.ent_user.get().strip(), self.ent_pass.get().strip()
        if u and p and u not in self.users:
            self.users[u] = {"password": p, "role": "user"}
            self.save_users()
            messagebox.showinfo("Success", "Account created as 'User'")
        else:
            messagebox.showwarning("Error", "Username taken or empty fields")

class InventorySystem:
    def __init__(self, root, username, role):
        self.root = root
        self.username, self.role = username, role
        self.root.title(f"System - {self.role.upper()}: {self.username}")
        self.root.geometry("1000x650")
        
        self.inventory_data = {}
        self.load_data()
        self.create_widgets()
        self.populate_treeview()

    def load_data(self):
        if os.path.exists(INV_FILE):
            try:
                with open(INV_FILE, 'r') as f: self.inventory_data = json.load(f)
            except: self.inventory_data = {}

    def create_widgets(self):
        
        search_frame = ttk.LabelFrame(self.root, text="Search Inventory", padding=15)
        search_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(search_frame, text="Search Item:").pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda name, index, mode: self.populate_treeview())
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        self.search_entry.pack(side="left", padx=10)
        
        ttk.Button(search_frame, text="Clear Search", command=lambda: self.search_var.set("")).pack(side="left")
        ttk.Button(search_frame, text="Logout", command=self.logout).pack(side="right")

       
        if self.role == "admin":
            admin_frame = ttk.LabelFrame(self.root, text="Admin Operations", padding=15)
            admin_frame.pack(fill="x", padx=10, pady=5)

            ttk.Label(admin_frame, text="ID:").grid(row=0, column=0, pady=2)
            self.ent_id = ttk.Entry(admin_frame); self.ent_id.grid(row=0, column=1, padx=5, pady=2)
            
            ttk.Label(admin_frame, text="Name:").grid(row=0, column=2, pady=2)
            self.ent_name = ttk.Entry(admin_frame); self.ent_name.grid(row=0, column=3, padx=5, pady=2)
            
            ttk.Label(admin_frame, text="Qty:").grid(row=1, column=0, pady=2)
            self.ent_qty = ttk.Entry(admin_frame); self.ent_qty.grid(row=1, column=1, padx=5, pady=2)
            
            ttk.Label(admin_frame, text="Price ($):").grid(row=1, column=2, pady=2)
            self.ent_price = ttk.Entry(admin_frame); self.ent_price.grid(row=1, column=3, padx=5, pady=2)

            btn_row = ttk.Frame(admin_frame)
            btn_row.grid(row=2, columnspan=4, pady=10)
            ttk.Button(btn_row, text="Add / Update Item", command=self.save_item).pack(side="left", padx=5)
            ttk.Button(btn_row, text="Delete Selected", command=self.delete_item).pack(side="left", padx=5)
            ttk.Button(btn_row, text="Clear Form", command=self.clear_admin_fields).pack(side="left", padx=5)

       
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("ID", "Item Name", "Availability", "Price")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center")
        
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def clear_admin_fields(self):
        
        if self.role == "admin":
            self.ent_id.delete(0, tk.END)
            self.ent_name.delete(0, tk.END)
            self.ent_qty.delete(0, tk.END)
            self.ent_price.delete(0, tk.END)

    def save_item(self):
        idx = self.ent_id.get().strip()
        name = self.ent_name.get().strip()
        qty = self.ent_qty.get().strip()
        price = self.ent_price.get().strip()

        if not idx or not name or not qty or not price:
            messagebox.showwarning("Input Error", "Please fill in all fields.")
            return

        
        self.inventory_data[idx] = {
            "Name": name,
            "Quantity": qty,
            "Price": f"{float(price):.2f}"
        }
        
        with open(INV_FILE, 'w') as f: 
            json.dump(self.inventory_data, f, indent=4)
        
        self.populate_treeview()
        self.clear_admin_fields()
        messagebox.showinfo("Success", f"Item {idx} processed successfully.")

    def delete_item(self):
        idx = self.ent_id.get().strip()
        if idx in self.inventory_data:
            if messagebox.askyesno("Confirm", f"Delete item {idx}?"):
                del self.inventory_data[idx]
                with open(INV_FILE, 'w') as f: json.dump(self.inventory_data, f, indent=4)
                self.populate_treeview()
                self.clear_admin_fields()
        else:
            messagebox.showwarning("Not Found", "Select an item to delete.")

    def populate_treeview(self):
        query = self.search_var.get().lower()
        for i in self.tree.get_children(): self.tree.delete(i)
        
        for idx, info in self.inventory_data.items():
            name = info["Name"].lower()
            if query in idx.lower() or query in name:
                stock = int(info["Quantity"])
                status = "In Stock" if stock > 0 else "Out of Stock"
                self.tree.insert("", "end", values=(idx, info["Name"], f"{stock} ({status})", f"${info['Price']}"))

    def on_select(self, event):
        if self.role != "admin": return
        selected = self.tree.focus()
        if not selected: return
        vals = self.tree.item(selected, "values")
        
        self.clear_admin_fields()
        self.ent_id.insert(0, vals[0])
        self.ent_name.insert(0, vals[1])

        qty_only = vals[2].split(" ")[0]
        self.ent_qty.insert(0, qty_only)
        self.ent_price.insert(0, vals[3].replace("$", ""))

    def logout(self):
        self.root.destroy()
        main()

def main():
    root = tk.Tk()
    LoginSystem(root, lambda u, r: InventorySystem(root, u, r))
    root.mainloop()

if __name__ == "__main__":
    main()