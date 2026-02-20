# enhanced_cache_simulator.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter import scrolledtext
import random
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import time
from datetime import datetime

class CacheSimulator:
    def __init__(self, cache_size, block_size, associativity, policy, write_policy="write-back"):
        self.cache_size = cache_size
        self.block_size = block_size
        self.associativity = associativity
        self.policy = policy
        self.write_policy = write_policy
        self.num_sets = (cache_size // block_size) // associativity

        self.cache = {i: [] for i in range(self.num_sets)}
        self.access_count = {i: {} for i in range(self.num_sets)}  # For LRU tracking
        self.hits = 0
        self.misses = 0
        self.total_accesses = 0
        self.read_hits = 0
        self.read_misses = 0
        self.write_hits = 0
        self.write_misses = 0
        self.evictions = 0
        self.access_time = 0
        
        self.hit_rate_history = []
        self.access_log = []

    def access(self, address, operation='read'):
        block_number = address // self.block_size
        set_index = block_number % self.num_sets
        cache_set = self.cache[set_index]

        is_hit = block_number in cache_set
        
        if is_hit:
            self.hits += 1
            if operation == 'read':
                self.read_hits += 1
                self.access_time += 1  # Cache hit time
            else:
                self.write_hits += 1
                self.access_time += 1
            
            if self.policy == "LRU":
                cache_set.remove(block_number)
                cache_set.append(block_number)
                self.access_count[set_index][block_number] = self.total_accesses
        else:
            self.misses += 1
            if operation == 'read':
                self.read_misses += 1
                self.access_time += 100  # Memory access time
            else:
                self.write_misses += 1
                self.access_time += 100
            
            if len(cache_set) >= self.associativity:
                self.evictions += 1
                if self.policy == "FIFO":
                    cache_set.pop(0)
                elif self.policy == "LRU":
                    cache_set.pop(0)
                elif self.policy == "Random":
                    evict_index = random.randint(0, len(cache_set) - 1)
                    cache_set.pop(evict_index)
                elif self.policy == "LFU":
                    # Find least frequently used
                    min_block = min(cache_set, key=lambda b: self.access_count[set_index].get(b, 0))
                    cache_set.remove(min_block)
            
            cache_set.append(block_number)
            self.access_count[set_index][block_number] = self.total_accesses

        self.total_accesses += 1
        
        # Track hit rate over time
        if self.total_accesses % 100 == 0:
            current_hit_rate = (self.hits / self.total_accesses) * 100
            self.hit_rate_history.append(current_hit_rate)
        
        # Log access
        self.access_log.append({
            'address': hex(address),
            'operation': operation,
            'result': 'HIT' if is_hit else 'MISS',
            'set': set_index,
            'block': block_number
        })

    def simulate_trace(self, trace, operations=None):
        for i, addr in enumerate(trace):
            op = operations[i] if operations and i < len(operations) else 'read'
            self.access(addr, op)

    def get_results(self):
        hit_rate = (self.hits / self.total_accesses) * 100 if self.total_accesses > 0 else 0
        miss_rate = 100 - hit_rate
        avg_access_time = self.access_time / self.total_accesses if self.total_accesses > 0 else 0
        
        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": hit_rate,
            "miss_rate": miss_rate,
            "total": self.total_accesses,
            "read_hits": self.read_hits,
            "read_misses": self.read_misses,
            "write_hits": self.write_hits,
            "write_misses": self.write_misses,
            "evictions": self.evictions,
            "avg_access_time": avg_access_time,
            "hit_rate_history": self.hit_rate_history
        }

    def get_cache_state(self):
        """Return current cache state for visualization"""
        return {set_idx: blocks.copy() for set_idx, blocks in self.cache.items()}


class CacheSimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Cache Memory Simulator")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        self.trace_data = []
        self.operations = []
        self.current_results = None
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Header.TLabel', font=('Arial', 18, 'bold'), background='#2c3e50', foreground='white')
        style.configure('Title.TLabel', font=('Arial', 12, 'bold'), foreground='#2c3e50')
        style.configure('TButton', font=('Arial', 10), padding=6)
        style.configure('Accent.TButton', font=('Arial', 10, 'bold'), foreground='#2c3e50')
        
        self.create_widgets()
        
    def create_widgets(self):
        # Header
        header_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        ttk.Label(header_frame, text="🖥️ Cache Memory Simulator", 
                 style='Header.TLabel').pack(pady=15)
        
        # Main container
        main_container = ttk.Frame(self.root, padding="10")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Configuration
        left_panel = ttk.LabelFrame(main_container, text="Configuration", padding="15")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Cache parameters
        params_frame = ttk.Frame(left_panel)
        params_frame.pack(fill=tk.X, pady=5)
        
        param_configs = [
            ("Cache Size (KB):", "32", "Total cache size"),
            ("Block Size (bytes):", "64", "Size of each cache block"),
            ("Associativity:", "4", "N-way associative cache"),
        ]
        
        self.entries = {}
        for i, (label, default, tooltip) in enumerate(param_configs):
            frame = ttk.Frame(params_frame)
            frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(frame, text=label, width=20, anchor='w').pack(side=tk.LEFT)
            entry = ttk.Entry(frame, width=15)
            entry.insert(0, default)
            entry.pack(side=tk.LEFT, padx=5)
            self.entries[label] = entry
            
            # Tooltip
            info_label = ttk.Label(frame, text="ℹ️", foreground='#3498db', cursor='hand2')
            info_label.pack(side=tk.LEFT)
            self.create_tooltip(info_label, tooltip)
        
        # Replacement Policy
        policy_frame = ttk.Frame(params_frame)
        policy_frame.pack(fill=tk.X, pady=5)
        ttk.Label(policy_frame, text="Replacement Policy:", width=20, anchor='w').pack(side=tk.LEFT)
        self.policy_var = tk.StringVar(value="LRU")
        policy_menu = ttk.Combobox(policy_frame, textvariable=self.policy_var, 
                                   values=["LRU", "FIFO", "Random", "LFU"], 
                                   width=13, state='readonly')
        policy_menu.pack(side=tk.LEFT, padx=5)
        
        # Write Policy
        write_frame = ttk.Frame(params_frame)
        write_frame.pack(fill=tk.X, pady=5)
        ttk.Label(write_frame, text="Write Policy:", width=20, anchor='w').pack(side=tk.LEFT)
        self.write_policy_var = tk.StringVar(value="write-back")
        write_menu = ttk.Combobox(write_frame, textvariable=self.write_policy_var,
                                 values=["write-back", "write-through"],
                                 width=13, state='readonly')
        write_menu.pack(side=tk.LEFT, padx=5)
        
        # Trace options
        trace_frame = ttk.LabelFrame(left_panel, text="Trace Options", padding="10")
        trace_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(trace_frame, text="📁 Load Trace File", 
                  command=self.load_trace_file).pack(fill=tk.X, pady=3)
        ttk.Button(trace_frame, text="🎲 Generate Random Trace", 
                  command=self.generate_random_trace).pack(fill=tk.X, pady=3)
        
        self.trace_info = ttk.Label(trace_frame, text="No trace loaded", 
                                    foreground='#7f8c8d', font=('Arial', 9))
        self.trace_info.pack(pady=5)
        
        # Action buttons
        action_frame = ttk.Frame(left_panel)
        action_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(action_frame, text="▶️ Run Simulation", 
                  command=self.run_simulation, 
                  style='Accent.TButton').pack(fill=tk.X, pady=3)
        ttk.Button(action_frame, text="🔄 Compare Policies", 
                  command=self.compare_policies).pack(fill=tk.X, pady=3)
        ttk.Button(action_frame, text="📊 Export Results", 
                  command=self.export_results).pack(fill=tk.X, pady=3)
        ttk.Button(action_frame, text="🗑️ Clear", 
                  command=self.clear_results).pack(fill=tk.X, pady=3)
        
        # Right panel - Results with tabs
        right_panel = ttk.Frame(main_container)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Results tab
        results_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(results_tab, text="📈 Results")
        
        self.results_text = scrolledtext.ScrolledText(results_tab, height=15, 
                                                      font=('Consolas', 10),
                                                      bg='#ecf0f1', wrap=tk.WORD)
        self.results_text.pack(fill=tk.BOTH, expand=True)
        self.results_text.insert('1.0', "Results will appear here after simulation...\n\n"
                                       "Load a trace file or generate a random trace to begin.")
        
        # Visualization tab
        viz_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(viz_tab, text="📊 Visualization")
        
        self.figure = Figure(figsize=(8, 6), dpi=80)
        self.canvas = FigureCanvasTkAgg(self.figure, master=viz_tab)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Access Log tab
        log_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(log_tab, text="📝 Access Log")
        
        self.log_text = scrolledtext.ScrolledText(log_tab, height=20, 
                                                  font=('Consolas', 9),
                                                  bg='#ecf0f1')
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Configure grid weights
        main_container.columnconfigure(1, weight=3)
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(0, weight=1)
        
        # Status bar
        self.status_bar = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN, 
                                   anchor=tk.W, font=('Arial', 9))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_tooltip(self, widget, text):
        def show_tooltip(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = ttk.Label(tooltip, text=text, background="#ffffe0", 
                            relief=tk.SOLID, borderwidth=1, padding=5)
            label.pack()
            widget.tooltip = tooltip
        
        def hide_tooltip(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
        
        widget.bind('<Enter>', show_tooltip)
        widget.bind('<Leave>', hide_tooltip)
    
    def load_trace_file(self):
        filename = filedialog.askopenfilename(
            title="Select Trace File",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if not filename:
            return
        
        try:
            with open(filename, "r") as f:
                lines = [line.strip() for line in f if line.strip()]
                self.trace_data = []
                self.operations = []
                
                for line in lines:
                    parts = line.split()
                    # Support format: address or address operation
                    addr = int(parts[0], 16)
                    op = parts[1].lower() if len(parts) > 1 else 'read'
                    self.trace_data.append(addr)
                    self.operations.append(op)
            
            self.trace_info.config(text=f"✓ Loaded {len(self.trace_data)} addresses")
            self.status_bar.config(text=f"Loaded trace file: {filename}")
            messagebox.showinfo("Success", f"Loaded {len(self.trace_data)} memory accesses")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read file: {e}")
    
    def generate_random_trace(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Generate Random Trace")
        dialog.geometry("300x200")
        dialog.transient(self.root)
        
        ttk.Label(dialog, text="Number of accesses:").pack(pady=10)
        num_entry = ttk.Entry(dialog)
        num_entry.insert(0, "1000")
        num_entry.pack(pady=5)
        
        ttk.Label(dialog, text="Address range (KB):").pack(pady=10)
        range_entry = ttk.Entry(dialog)
        range_entry.insert(0, "256")
        range_entry.pack(pady=5)
        
        def generate():
            try:
                num = int(num_entry.get())
                addr_range = int(range_entry.get()) * 1024
                
                self.trace_data = [random.randint(0, addr_range) for _ in range(num)]
                self.operations = [random.choice(['read', 'write']) for _ in range(num)]
                
                self.trace_info.config(text=f"✓ Generated {num} addresses")
                self.status_bar.config(text=f"Generated random trace: {num} accesses")
                dialog.destroy()
                messagebox.showinfo("Success", f"Generated {num} random memory accesses")
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers")
        
        ttk.Button(dialog, text="Generate", command=generate).pack(pady=20)
    
    def run_simulation(self):
        if not self.trace_data:
            messagebox.showwarning("No Trace", "Please load or generate a trace first.")
            return
        
        try:
            cache_size = int(self.entries["Cache Size (KB):"].get()) * 1024
            block_size = int(self.entries["Block Size (bytes):"].get())
            associativity = int(self.entries["Associativity:"].get())
            policy = self.policy_var.get()
            write_policy = self.write_policy_var.get()
            
            self.status_bar.config(text="Running simulation...")
            self.root.update()
            
            start_time = time.time()
            sim = CacheSimulator(cache_size, block_size, associativity, policy, write_policy)
            sim.simulate_trace(self.trace_data, self.operations)
            elapsed_time = time.time() - start_time
            
            self.current_results = sim.get_results()
            self.display_results(sim, elapsed_time)
            self.visualize_results(self.current_results)
            self.display_access_log(sim.access_log[:500])  # Show first 500 accesses
            
            self.status_bar.config(text=f"Simulation completed in {elapsed_time:.2f}s")
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input values: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"Simulation failed: {e}")
    
    def display_results(self, sim, elapsed_time):
        result = self.current_results
        
        output = f"""
{'='*70}
                    CACHE SIMULATION RESULTS
{'='*70}

Configuration:
  • Cache Size: {self.entries['Cache Size (KB):'].get()} KB
  • Block Size: {self.entries['Block Size (bytes):'].get()} bytes
  • Associativity: {self.entries['Associativity:'].get()}-way
  • Replacement Policy: {self.policy_var.get()}
  • Write Policy: {self.write_policy_var.get()}

Performance Metrics:
{'─'*70}
  Total Accesses:        {result['total']:,}
  
  Cache Hits:            {result['hits']:,}  ({result['hit_rate']:.2f}%)
  Cache Misses:          {result['misses']:,}  ({result['miss_rate']:.2f}%)
  
  Read Hits:             {result['read_hits']:,}
  Read Misses:           {result['read_misses']:,}
  Write Hits:            {result['write_hits']:,}
  Write Misses:          {result['write_misses']:,}
  
  Total Evictions:       {result['evictions']:,}
  Avg Access Time:       {result['avg_access_time']:.2f} cycles

Efficiency Analysis:
{'─'*70}
  Hit Rate Quality:      {self.rate_performance(result['hit_rate'])}
  Miss Penalty:          {result['misses'] * 100:,} cycles
  
Simulation Time:         {elapsed_time:.4f} seconds
Generated at:            {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*70}
        """
        
        self.results_text.delete('1.0', tk.END)
        self.results_text.insert('1.0', output)
        
        # Highlight key metrics
        self.results_text.tag_config('good', foreground='#27ae60', font=('Consolas', 10, 'bold'))
        self.results_text.tag_config('bad', foreground='#e74c3c', font=('Consolas', 10, 'bold'))
        
    def rate_performance(self, hit_rate):
        if hit_rate >= 90:
            return "Excellent ⭐⭐⭐⭐⭐"
        elif hit_rate >= 75:
            return "Good ⭐⭐⭐⭐"
        elif hit_rate >= 60:
            return "Fair ⭐⭐⭐"
        elif hit_rate >= 40:
            return "Poor ⭐⭐"
        else:
            return "Very Poor ⭐"
    
    def visualize_results(self, result):
        self.figure.clear()
        
        # Create 2x2 subplot grid
        gs = self.figure.add_gridspec(2, 2, hspace=0.3, wspace=0.3)
        
        # 1. Hits vs Misses
        ax1 = self.figure.add_subplot(gs[0, 0])
        colors = ['#27ae60', '#e74c3c']
        wedges, texts, autotexts = ax1.pie(
            [result['hits'], result['misses']],
            labels=['Hits', 'Misses'],
            autopct='%1.1f%%',
            colors=colors,
            startangle=90
        )
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        ax1.set_title('Cache Hits vs Misses', fontweight='bold')
        
        # 2. Read/Write Performance
        ax2 = self.figure.add_subplot(gs[0, 1])
        categories = ['Read\nHits', 'Read\nMisses', 'Write\nHits', 'Write\nMisses']
        values = [result['read_hits'], result['read_misses'], 
                 result['write_hits'], result['write_misses']]
        bars = ax2.bar(categories, values, color=['#3498db', '#e67e22', '#9b59b6', '#e74c3c'])
        ax2.set_ylabel('Count', fontweight='bold')
        ax2.set_title('Read/Write Breakdown', fontweight='bold')
        ax2.tick_params(axis='x', labelsize=8)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}',
                    ha='center', va='bottom', fontsize=8)
        
        # 3. Hit Rate History
        ax3 = self.figure.add_subplot(gs[1, :])
        if result['hit_rate_history']:
            x = range(len(result['hit_rate_history']))
            ax3.plot(x, result['hit_rate_history'], 
                    color='#2980b9', linewidth=2, marker='o', markersize=3)
            ax3.fill_between(x, result['hit_rate_history'], alpha=0.3, color='#3498db')
            ax3.axhline(y=result['hit_rate'], color='#e74c3c', 
                       linestyle='--', label=f'Average: {result["hit_rate"]:.2f}%')
            ax3.set_xlabel('Sample Point (every 100 accesses)', fontweight='bold')
            ax3.set_ylabel('Hit Rate (%)', fontweight='bold')
            ax3.set_title('Hit Rate Over Time', fontweight='bold')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
        
        self.canvas.draw()
    
    def display_access_log(self, log_data):
        self.log_text.delete('1.0', tk.END)
        
        header = f"{'Index':<8} {'Address':<12} {'Operation':<10} {'Result':<8} {'Set':<8} {'Block':<10}\n"
        self.log_text.insert(tk.END, header)
        self.log_text.insert(tk.END, "─" * 70 + "\n")
        
        for i, entry in enumerate(log_data[:500]):
            line = f"{i:<8} {entry['address']:<12} {entry['operation']:<10} {entry['result']:<8} {entry['set']:<8} {entry['block']:<10}\n"
            self.log_text.insert(tk.END, line)
            
            if entry['result'] == 'HIT':
                self.log_text.tag_add('hit', f"{i+3}.0", f"{i+3}.end")
            else:
                self.log_text.tag_add('miss', f"{i+3}.0", f"{i+3}.end")
        
        if len(log_data) > 500:
            self.log_text.insert(tk.END, f"\n... ({len(log_data) - 500} more entries)")
        
        self.log_text.tag_config('hit', foreground='#27ae60')
        self.log_text.tag_config('miss', foreground='#e74c3c')
    
    def compare_policies(self):
        if not self.trace_data:
            messagebox.showwarning("No Trace", "Please load or generate a trace first.")
            return
        
        try:
            cache_size = int(self.entries["Cache Size (KB):"].get()) * 1024
            block_size = int(self.entries["Block Size (bytes):"].get())
            associativity = int(self.entries["Associativity:"].get())
            
            policies = ["LRU", "FIFO", "Random", "LFU"]
            results = {}
            
            self.status_bar.config(text="Comparing policies...")
            self.root.update()
            
            for policy in policies:
                sim = CacheSimulator(cache_size, block_size, associativity, policy)
                sim.simulate_trace(self.trace_data, self.operations)
                results[policy] = sim.get_results()
            
            self.display_comparison(results)
            self.visualize_comparison(results)
            
            self.status_bar.config(text="Policy comparison completed")
            
        except Exception as e:
            messagebox.showerror("Error", f"Comparison failed: {e}")
    
    def display_comparison(self, results):
        output = f"""
{'='*70}
               REPLACEMENT POLICY COMPARISON
{'='*70}

Configuration:
  • Cache Size: {self.entries['Cache Size (KB):'].get()} KB
  • Block Size: {self.entries['Block Size (bytes):'].get()} bytes
  • Associativity: {self.entries['Associativity:'].get()}-way
  • Total Accesses: {next(iter(results.values()))['total']:,}

"""
        
        # Create comparison table
        header = f"{'Policy':<12} {'Hit Rate':<12} {'Misses':<12} {'Evictions':<12} {'Avg Time':<12}\n"
        output += header
        output += "─" * 70 + "\n"
        
        for policy, result in results.items():
            line = f"{policy:<12} {result['hit_rate']:>10.2f}% {result['misses']:>10,} {result['evictions']:>10,} {result['avg_access_time']:>10.2f}\n"
            output += line
        
        # Find best policy
        best_policy = max(results.items(), key=lambda x: x[1]['hit_rate'])
        output += f"\n{'='*70}\n"
        output += f"Best Performing Policy: {best_policy[0]} ({best_policy[1]['hit_rate']:.2f}% hit rate)\n"
        output += f"{'='*70}\n"
        
        self.results_text.delete('1.0', tk.END)
        self.results_text.insert('1.0', output)
    
    def visualize_comparison(self, results):
        self.figure.clear()
        
        policies = list(results.keys())
        hit_rates = [results[p]['hit_rate'] for p in policies]
        miss_rates = [results[p]['miss_rate'] for p in policies]
        avg_times = [results[p]['avg_access_time'] for p in policies]
        
        # Create subplots
        ax1 = self.figure.add_subplot(1, 2, 1)
        x = range(len(policies))
        width = 0.35
        
        bars1 = ax1.bar([i - width/2 for i in x], hit_rates, width, 
                       label='Hit Rate', color='#27ae60')
        bars2 = ax1.bar([i + width/2 for i in x], miss_rates, width,
                       label='Miss Rate', color='#e74c3c')
        
        ax1.set_xlabel('Policy', fontweight='bold')
        ax1.set_ylabel('Rate (%)', fontweight='bold')
        ax1.set_title('Hit/Miss Rate Comparison', fontweight='bold')
        ax1.set_xticks(x)
        ax1.set_xticklabels(policies)
        ax1.legend()
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.1f}%',
                        ha='center', va='bottom', fontsize=8)
        
        ax2 = self.figure.add_subplot(1, 2, 2)
        bars = ax2.bar(policies, avg_times, color=['#3498db', '#9b59b6', '#e67e22', '#1abc9c'])
        ax2.set_xlabel('Policy', fontweight='bold')
        ax2.set_ylabel('Average Access Time (cycles)', fontweight='bold')
        ax2.set_title('Average Access Time Comparison', fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}',
                    ha='center', va='bottom', fontsize=9)
        
        self.figure.tight_layout()
        self.canvas.draw()
    
    def export_results(self):
        if not self.current_results:
            messagebox.showwarning("No Results", "Run a simulation first before exporting.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            with open(filename, 'w') as f:
                f.write("="*80 + "\n")
                f.write(" "*25 + "CACHE SIMULATION RESULTS\n")
                f.write("="*80 + "\n\n")
                
                f.write("CONFIGURATION:\n")
                f.write(f"  Cache Size:           {self.entries['Cache Size (KB):'].get()} KB\n")
                f.write(f"  Block Size:           {self.entries['Block Size (bytes):'].get()} bytes\n")
                f.write(f"  Associativity:        {self.entries['Associativity:'].get()}-way\n")
                f.write(f"  Replacement Policy:   {self.policy_var.get()}\n")
                f.write(f"  Write Policy:         {self.write_policy_var.get()}\n\n")
                
                f.write("PERFORMANCE METRICS:\n")
                f.write("-"*80 + "\n")
                r = self.current_results
                f.write(f"  Total Accesses:       {r['total']:,}\n")
                f.write(f"  Cache Hits:           {r['hits']:,} ({r['hit_rate']:.2f}%)\n")
                f.write(f"  Cache Misses:         {r['misses']:,} ({r['miss_rate']:.2f}%)\n")
                f.write(f"  Read Hits:            {r['read_hits']:,}\n")
                f.write(f"  Read Misses:          {r['read_misses']:,}\n")
                f.write(f"  Write Hits:           {r['write_hits']:,}\n")
                f.write(f"  Write Misses:         {r['write_misses']:,}\n")
                f.write(f"  Total Evictions:      {r['evictions']:,}\n")
                f.write(f"  Avg Access Time:      {r['avg_access_time']:.2f} cycles\n\n")
                
                f.write(f"Report Generated:       {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("="*80 + "\n")
            
            self.status_bar.config(text=f"Results exported to {filename}")
            messagebox.showinfo("Success", f"Results exported successfully to:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export results: {e}")
    
    def clear_results(self):
        self.results_text.delete('1.0', tk.END)
        self.results_text.insert('1.0', "Results cleared.\n\nLoad a trace and run simulation to see results.")
        self.log_text.delete('1.0', tk.END)
        self.figure.clear()
        self.canvas.draw()
        self.current_results = None
        self.status_bar.config(text="Results cleared")


def main():
    root = tk.Tk()
    app = CacheSimulatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
