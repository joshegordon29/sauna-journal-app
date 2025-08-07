import tkinter as tk

root = tk.Tk()
root.title("Minimal Test")
root.geometry("300x200")

# Force the window to appear
root.lift()
root.attributes('-topmost', True)
root.after_idle(root.attributes, '-topmost', False)

# Add a simple label
label = tk.Label(root, text="Hello World", bg="red", fg="white", font=("Arial", 20))
label.pack(expand=True)

print("Window should be visible now")
root.mainloop()