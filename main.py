"""Start the BankEase desktop banking application."""
import tkinter as tk
from database import initialize_database
from gui import BankEaseApp

def main():
    initialize_database()
    root = tk.Tk()
    BankEaseApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
