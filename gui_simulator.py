# gui_simulator.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from cache_core import CacheSimulator
import matplotlib.pyplot as plt

trace_data = []

def load_trace_file():
    global trace_data
    filename = filedialog.askopenfilename(
        title="Select Trace File", filetypes=[("Text Files", "*.txt")]
    )
    if not filename:
        return
    try:
        with open(filename, "r") as f:
            trace_data = [int(line.strip(), 16) for line in f if line.strip()]
        messagebox.showinfo("Trace Loaded", f"Loaded {len(trace_data)} addresses from file.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to read file: {e}")

def run_simulation():
    if not trace_data:
        messagebox.showwarning("No Trace", "Please load a trace file first.")
        return

    try:
        cache_size = int(cache_size_entry.get())
        block_size = int(block_size_entry.get())
        associativity = int(associativity_entry.get())
        policy = policy_var.get()

        sim = CacheSimulator(cache_size, block_size, associativity, policy)
        sim.simulate_trace(trace_data)
        result = sim.get_results()

        result_text = (
            f"Total Accesses: {result['total']}\n"
            f"Hits: {result['hits']}\n"
            f"Misses: {result['misses']}\n"
            f"Hit Rate: {result['hit_rate']:.2f}%\n"
            f"Miss Rate: {result['miss_rate']:.2f}%"
        )
        result_label.config(text=result_text)

        # Plot chart
        plt.bar(["Hits", "Misses"], [result["hits"], result["misses"]])
        plt.title(f"Cache Performance ({policy})")
        plt.ylabel("Count")
        plt.show()

        # Save to file
        with open("results.txt", "w") as out:
            out.write("Cache Memory Simulation Results\n")
            out.write("=" * 40 + "\n")
            out.write(result_text)
        messagebox.showinfo("Success", "Results saved to results.txt")

    except ValueError:
        messagebox.showerror("Error", "Please enter valid numeric values.")

# ---------------- GUI ----------------
root = tk.Tk()
root.title("Cache Memory Simulator")
root.geometry("480x500")

ttk.Label(root, text="Cache Memory Simulator", font=("Arial", 16, "bold")).pack(pady=10)

frame = ttk.Frame(root)
frame.pack(pady=5)

# Inputs
labels = ["Cache Size (bytes):", "Block Size (bytes):", "Associativity:"]
entries = []
for lbl in labels:
    ttk.Label(frame, text=lbl).pack()
    e = ttk.Entry(frame, width=20)
    e.pack(pady=3)
    entries.append(e)

cache_size_entry, block_size_entry, associativity_entry = entries

# Policy Dropdown
ttk.Label(frame, text="Replacement Policy:").pack()
policy_var = tk.StringVar(value="LRU")
policy_menu = ttk.Combobox(frame, textvariable=policy_var, values=["LRU", "FIFO", "Random"])
policy_menu.pack(pady=5)

# Buttons
ttk.Button(root, text="Load Trace File", command=load_trace_file).pack(pady=5)
ttk.Button(root, text="Run Simulation", command=run_simulation).pack(pady=10)

# Results
result_label = ttk.Label(root, text="Results will appear here.", justify="left")
result_label.pack(pady=10)

root.mainloop()
