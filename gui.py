import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
from datetime import datetime
from monitor import StockMonitor
import os


class ShareAgentGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ShareAgent Pro - Indian Stock Monitor")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')

        # Initialize monitor
        self.monitor = StockMonitor()
        self.monitoring_active = False

        # Create GUI elements
        self.create_widgets()

        # Update alerts periodically
        try:
            self.update_alerts()
        except Exception as e:
            print(f"Error initializing alerts: {e}")
            # Continue without alerts

    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Title
        title_label = ttk.Label(main_frame, text="📈 ShareAgent Pro - Indian Stock Monitor",
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # Control buttons frame
        control_frame = ttk.LabelFrame(main_frame, text="Controls", padding="10")
        control_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))

        # Buttons
        self.start_btn = ttk.Button(control_frame, text="▶️ Start Monitoring",
                                   command=self.start_monitoring, width=20)
        self.start_btn.grid(row=0, column=0, padx=(0, 10))

        self.stop_btn = ttk.Button(control_frame, text="⏹️ Stop Monitoring",
                                  command=self.stop_monitoring, width=20, state="disabled")
        self.stop_btn.grid(row=0, column=1, padx=(0, 10))

        self.retrain_btn = ttk.Button(control_frame, text="🔄 Retrain Model",
                                     command=self.retrain_model, width=20)
        self.retrain_btn.grid(row=0, column=2, padx=(0, 10))

        # Next day analysis button
        self.next_day_btn = ttk.Button(control_frame, text="🔮 Next Day Predictions",
                                      command=self.run_next_day_analysis, width=20)
        self.next_day_btn.grid(row=0, column=3, padx=(0, 10))


        # Settings
        ttk.Label(control_frame, text="Alert Threshold:").grid(row=1, column=0, pady=(10, 0))
        self.threshold_var = tk.DoubleVar(value=0.7)
        threshold_spin = tk.Spinbox(control_frame, from_=0.5, to=0.95, increment=0.05,
                                   textvariable=self.threshold_var, width=10)
        threshold_spin.grid(row=1, column=1, pady=(10, 0))

        # Status
        self.status_label = ttk.Label(control_frame, text="Status: Ready",
                                     font=("Arial", 10, "bold"))
        self.status_label.grid(row=2, column=0, columnspan=3, pady=(10, 0))

        # Deep analysis search frame
        deep_search_frame = ttk.LabelFrame(main_frame, text="🔍 Deep Stock Analysis", padding="10")
        deep_search_frame.grid(row=2, column=0, columnspan=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10), padx=(0, 5))

        ttk.Label(deep_search_frame, text="Ticker:").grid(row=0, column=0, padx=(0, 5), pady=(0, 5))
        self.deep_ticker_var = tk.StringVar()
        self.deep_ticker_entry = ttk.Entry(deep_search_frame, textvariable=self.deep_ticker_var, width=15)
        self.deep_ticker_entry.grid(row=0, column=1, padx=(0, 5), pady=(0, 5))

        deep_button = ttk.Button(deep_search_frame, text="Analyze", command=self.run_deep_analysis, width=10)
        deep_button.grid(row=0, column=2, padx=(0, 5), pady=(0, 5))

        self.deep_analysis_text = scrolledtext.ScrolledText(deep_search_frame, width=50, height=8,
                                                            font=("Consolas", 9))
        self.deep_analysis_text.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))

        # Alerts frame
        alerts_frame = ttk.LabelFrame(main_frame, text="🚨 Trading Alerts", padding="10")
        alerts_frame.grid(row=2, column=1, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10), padx=(5, 0))

        # Alerts text area
        self.alerts_text = scrolledtext.ScrolledText(alerts_frame, width=80, height=8,
                                                    font=("Consolas", 9))
        self.alerts_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Alerts text area
        self.alerts_text = scrolledtext.ScrolledText(alerts_frame, width=80, height=8,
                                                    font=("Consolas", 9))
        self.alerts_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Clear alerts button
        clear_btn = ttk.Button(alerts_frame, text="🗑️ Clear Alerts",
                              command=self.clear_alerts)
        clear_btn.grid(row=1, column=0, pady=(5, 0))

        # High-chance stocks frame
        high_chance_frame = ttk.LabelFrame(main_frame, text="🔥 High Chance Up Stocks", padding="10")
        high_chance_frame.grid(row=3, column=0, columnspan=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10), padx=(0, 5))

        self.high_chance_text = scrolledtext.ScrolledText(high_chance_frame, width=60, height=12,
                                                         font=("Consolas", 9))
        self.high_chance_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Strong trend stocks frame
        trend_frame = ttk.LabelFrame(main_frame, text="📈 Strong Trend Stocks (>1% Potential)", padding="10")
        trend_frame.grid(row=3, column=1, columnspan=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10), padx=(5, 0))

        self.trend_text = scrolledtext.ScrolledText(trend_frame, width=60, height=12,
                                                   font=("Consolas", 9))
        self.trend_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Recent performance frame
        recent_frame = ttk.LabelFrame(main_frame, text="📈 Recent Positive Change History (Top 5 Stocks)", padding="10")
        recent_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        self.change_table_text = scrolledtext.ScrolledText(recent_frame, width=120, height=10,
                                                           font=("Consolas", 9))
        self.change_table_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Agent analysis frame
        agent_frame = ttk.LabelFrame(main_frame, text="🤖 Agent Analysis (Moderate Conviction)", padding="10")
        agent_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        self.agent_text = scrolledtext.ScrolledText(agent_frame, width=120, height=8,
                                                   font=("Consolas", 9))
        self.agent_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Next day predictions frame
        next_day_frame = ttk.LabelFrame(main_frame, text="🔮 Next Day Predictions (>5% Gain Potential)", padding="10")
        next_day_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        self.next_day_text = scrolledtext.ScrolledText(next_day_frame, width=120, height=12,
                                                      font=("Consolas", 9))
        self.next_day_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Stats frame
        stats_frame = ttk.LabelFrame(main_frame, text="📊 Statistics", padding="10")
        stats_frame.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))


        self.stats_label = ttk.Label(stats_frame, text="Stocks Monitored: 40 | Active Alerts: 0 | Last Update: --")
        self.stats_label.grid(row=0, column=0)

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        main_frame.rowconfigure(3, weight=1)
        main_frame.rowconfigure(4, weight=1)
        main_frame.rowconfigure(5, weight=1)
        main_frame.rowconfigure(6, weight=1)
        main_frame.rowconfigure(7, weight=0)
        alerts_frame.columnconfigure(0, weight=1)
        alerts_frame.rowconfigure(0, weight=1)
        deep_search_frame.columnconfigure(0, weight=1)
        deep_search_frame.columnconfigure(1, weight=1)
        deep_search_frame.columnconfigure(2, weight=1)
        deep_search_frame.rowconfigure(1, weight=1)
        high_chance_frame.columnconfigure(0, weight=1)
        high_chance_frame.rowconfigure(0, weight=1)
        trend_frame.columnconfigure(0, weight=1)
        trend_frame.rowconfigure(0, weight=1)
        recent_frame.columnconfigure(0, weight=1)
        recent_frame.rowconfigure(0, weight=1)
        agent_frame.columnconfigure(0, weight=1)
        agent_frame.rowconfigure(0, weight=1)

    def start_monitoring(self):
        """Start the monitoring process."""
        if not os.path.exists("share_agent_model.joblib"):
            messagebox.showerror("Error", "No trained model found! Please train the model first.")
            return

        self.monitoring_active = True
        self.monitor.alert_threshold = self.threshold_var.get()
        self.monitor.start_monitoring(interval_minutes=2)

        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.status_label.config(text="Status: 🔄 Monitoring Active", foreground="green")

        # Show notification
        from data_loader import ALL_STOCKS
        total_stocks = len(ALL_STOCKS)
        self.show_notification("Monitoring Started", f"ShareAgent is now monitoring {total_stocks} Indian stocks...")

    def stop_monitoring(self):
        """Stop the monitoring process."""
        self.monitoring_active = False
        self.monitor.stop_monitoring()

        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.status_label.config(text="Status: ⏹️ Monitoring Stopped", foreground="red")

    def run_deep_analysis(self):
        """Start deep analysis for the entered ticker."""
        ticker = self.deep_ticker_var.get().strip()
        if not ticker:
            messagebox.showwarning("Input Required", "Please enter a ticker symbol to analyze.")
            return

        self.deep_analysis_text.delete(1.0, tk.END)
        self.deep_analysis_text.insert(tk.END, f"Analyzing {ticker}...\n")

        def analyze():
            try:
                result = self.monitor.deep_analyze_stock(ticker)
                if not result:
                    self.root.after(0, lambda: self.deep_analysis_text.insert(tk.END, "No data found for that ticker or analysis failed.\n"))
                    return
                self.root.after(0, lambda: self.display_deep_analysis(result))
            except Exception as e:
                self.root.after(0, lambda: self.deep_analysis_text.insert(tk.END, f"Error during deep analysis: {e}\n"))

        threading.Thread(target=analyze, daemon=True).start()

    def display_deep_analysis(self, result):
        self.deep_analysis_text.delete(1.0, tk.END)
        summary = (
            f"Ticker: {result['ticker']}\n"
            f"Symbol: {result['raw_ticker']}\n"
            f"Prediction: {result['direction']} ({result['confidence']*100:.1f}% confidence)\n"
            f"Price: ₹{result['price']:.2f}\n"
            f"Change: {result['change_percent']:.2f}%\n\n"
        )
        self.deep_analysis_text.insert(tk.END, summary)

        self.deep_analysis_text.insert(tk.END, "Last 10 change percentages:\n")
        self.deep_analysis_text.insert(tk.END, ", ".join(f"{p:+.2f}%" for p in result.get('change_history', [])) + "\n\n")

        self.deep_analysis_text.insert(tk.END, "Deep analysis notes:\n")
        if result.get('analysis_notes'):
            for note in result['analysis_notes']:
                self.deep_analysis_text.insert(tk.END, f"- {note}\n")
        else:
            self.deep_analysis_text.insert(tk.END, "- No detailed notes available.\n")

    def retrain_model(self):
        """Retrain the model."""
        self.retrain_btn.config(state="disabled", text="🔄 Training...")
        self.status_label.config(text="Status: 🔄 Retraining Model...", foreground="orange")

        def train():
            try:
                success = self.monitor.retrain_model()
                if success:
                    self.root.after(0, lambda: messagebox.showinfo("Success", "Model retrained successfully!"))
                    self.root.after(0, lambda: self.status_label.config(text="Status: ✅ Model Retrained", foreground="green"))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Error", "Failed to retrain model"))
                    self.root.after(0, lambda: self.status_label.config(text="Status: ❌ Training Failed", foreground="red"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Training error: {e}"))
                self.root.after(0, lambda: self.status_label.config(text="Status: ❌ Training Error", foreground="red"))
            finally:
                self.root.after(0, lambda: self.retrain_btn.config(state="normal", text="🔄 Retrain Model"))

        threading.Thread(target=train, daemon=True).start()

    def run_next_day_analysis(self):
        """Run comprehensive next-day predictions analysis."""
        if self.monitor.is_analyzing_next_day:
            messagebox.showinfo("Analysis Running", "Next-day analysis is already running. Please wait for completion.")
            return

        self.next_day_btn.config(state="disabled", text="🔮 Analyzing...")
        self.status_label.config(text="Status: 🔮 Running Next-Day Analysis...", foreground="blue")
        self.next_day_text.delete(1.0, tk.END)
        self.next_day_text.insert(tk.END, "🔮 Starting comprehensive next-day analysis...\n")
        self.next_day_text.insert(tk.END, "This may take 30-60 minutes for deep research.\n\n")

        def analyze():
            try:
                self.monitor.analyze_next_day_predictions()

                # Wait for completion (polling)
                while self.monitor.is_analyzing_next_day:
                    time.sleep(5)

                predictions = self.monitor.get_next_day_predictions()
                self.root.after(0, lambda: self.display_next_day_predictions(predictions))

            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Next-day analysis failed: {e}"))
                self.root.after(0, lambda: self.status_label.config(text="Status: ❌ Analysis Failed", foreground="red"))
            finally:
                self.root.after(0, lambda: self.next_day_btn.config(state="normal", text="🔮 Next Day Predictions"))

        threading.Thread(target=analyze, daemon=True).start()

    def display_next_day_predictions(self, predictions):
        """Display the next-day predictions in the GUI."""
        self.next_day_text.delete(1.0, tk.END)

        if not predictions:
            self.next_day_text.insert(tk.END, "❌ No high-potential stocks found for next day.\n")
            self.next_day_text.insert(tk.END, "Try running the analysis again or check market conditions.\n")
            self.status_label.config(text="Status: ❌ No Predictions Found", foreground="red")
            return

        self.next_day_text.insert(tk.END, f"🎯 TOP {len(predictions)} STOCKS FOR NEXT DAY (>5% GAIN POTENTIAL)\n")
        self.next_day_text.insert(tk.END, "=" * 60 + "\n\n")

        for idx, prediction in enumerate(predictions, start=1):
            confidence_icon = "🎯" if prediction['confidence_level'] > 80 else "⚡" if prediction['confidence_level'] > 60 else "🔍"

            self.next_day_text.insert(tk.END, f"{idx}. {confidence_icon} {prediction['ticker']}\n")
            self.next_day_text.insert(tk.END, f"   Expected Gain: {prediction['next_day_potential']:.1f}%\n")
            self.next_day_text.insert(tk.END, f"   Confidence: {prediction['confidence_level']:.1f}%\n")
            self.next_day_text.insert(tk.END, f"   Recommendation: {prediction['recommendation']}\n")
            self.next_day_text.insert(tk.END, f"   Analysis Time: {prediction['analysis_timestamp'].strftime('%H:%M:%S')}\n")
            self.next_day_text.insert(tk.END, f"   Key Reasons:\n")

            for reason in prediction['reasons']:
                self.next_day_text.insert(tk.END, f"   • {reason}\n")

            self.next_day_text.insert(tk.END, "\n" + "-" * 40 + "\n\n")

        self.next_day_text.insert(tk.END, "⚠️  IMPORTANT NOTES:\n")
        self.next_day_text.insert(tk.END, "• These predictions are based on comprehensive technical, fundamental, and sentiment analysis\n")
        self.next_day_text.insert(tk.END, "• Market conditions can change rapidly - always use stop-loss orders\n")
        self.next_day_text.insert(tk.END, "• Consider position sizing and risk management\n")
        self.next_day_text.insert(tk.END, "• This is not financial advice - consult with financial professionals\n")

        self.status_label.config(text=f"Status: ✅ Found {len(predictions)} Next-Day Predictions", foreground="green")

    def update_alerts(self):
        """Update the alerts display."""
        alerts = self.monitor.get_alerts(limit=20)

        self.alerts_text.delete(1.0, tk.END)

        if not alerts:
            self.alerts_text.insert(tk.END, "No alerts yet. Start monitoring to see signals.\n")
        else:
            for alert in reversed(alerts):
                timestamp = alert['timestamp'].strftime('%H:%M:%S')
                signal_icon = "🟢" if alert['direction'] == 'UP' else "🔴"
                alert_text = (f"[{timestamp}] {signal_icon} {alert['ticker']} - {alert['direction']} "
                              f"{alert['confidence']*100:.1f}% ({alert['signal_strength']})\n")

                self.alerts_text.insert(tk.END, alert_text)

                # Color code alerts
                if alert['direction'] == 'UP':
                    self.alerts_text.tag_add("up", "end-2l", "end-1l")
                    self.alerts_text.tag_config("up", foreground="green")
                else:
                    self.alerts_text.tag_add("down", "end-2l", "end-1l")
                    self.alerts_text.tag_config("down", foreground="red")

        # Update high chance stock list
        high_chance = self.monitor.get_high_chance_stocks(limit=20)
        self.high_chance_text.delete(1.0, tk.END)
        if not high_chance:
            self.high_chance_text.insert(tk.END, "No high-chance up stocks detected yet.\n")
        else:
            for idx, stock in enumerate(high_chance, start=1):
                self.high_chance_text.insert(
                    tk.END,
                    f"{idx}. {stock['ticker']} — UP {stock['up_probability']*100:.1f}% | Price: {stock['price']:.2f} | Change: {stock['change_percent']:.2f}%\n"
                )

        # Update strong trend stock list
        strong_trends = self.monitor.get_strong_trend_stocks(limit=20)
        self.trend_text.delete(1.0, tk.END)
        if not strong_trends:
            self.trend_text.insert(tk.END, "No strong trend stocks detected yet.\n")
        else:
            for idx, stock in enumerate(strong_trends, start=1):
                direction_icon = "📈" if stock['direction'] == 'UP' else "📉"
                direction_text = "GAIN" if stock['direction'] == 'UP' else "LOSS"
                self.trend_text.insert(
                    tk.END,
                    f"{idx}. {direction_icon} {stock['ticker']} — {direction_text} {stock['confidence']*100:.1f}% | Price: {stock['price']:.2f} | Change: {stock['change_percent']:.2f}%\n"
                )

        # Update last 10-change history table
        history_table = self.monitor.get_change_history_table(limit=5)
        self.change_table_text.delete(1.0, tk.END)
        if not history_table:
            self.change_table_text.insert(tk.END, "No recent history available yet.\n")
        else:
            self.change_table_text.insert(tk.END, "Top 5 stocks - last 10 change %\n")
            self.change_table_text.insert(tk.END, "-------------------------------------\n")
            for stock in history_table:
                history_str = ", ".join(f"{p:+.2f}%" for p in stock['change_history'])
                self.change_table_text.insert(
                    tk.END,
                    f"{stock['ticker']}: {history_str}\n"
                )

        # Update agent analysis stock list
        agent_analysis = self.monitor.get_agent_analysis_stocks(limit=15)
        self.agent_text.delete(1.0, tk.END)
        if not agent_analysis:
            self.agent_text.insert(tk.END, "No moderate conviction stocks detected yet.\nAgent is analyzing for stocks with promising technical setups...\n")
        else:
            for idx, stock in enumerate(agent_analysis, start=1):
                direction_icon = "🚀" if stock['direction'] == 'UP' else "💥"
                direction_text = "STRONG UP" if stock['direction'] == 'UP' else "STRONG DOWN"
                self.agent_text.insert(
                    tk.END,
                    f"{idx}. {direction_icon} {stock['ticker']} — {direction_text} | Confidence: {stock['confidence_score']}/100\n"
                )
                self.agent_text.insert(tk.END, f"   Price: ₹{stock['price']:.2f} | Change: {stock['change_percent']:.2f}%\n")
                self.agent_text.insert(tk.END, f"   Reasons: {', '.join(stock['reasons'][:3])}\n\n")

        # Update next day predictions
        next_day_predictions = self.monitor.get_next_day_predictions()
        if next_day_predictions and not self.monitor.is_analyzing_next_day:
            # Only update if we have predictions and analysis is not running
            self.display_next_day_predictions(next_day_predictions)

        # Update stats
        active_alerts = len(self.monitor.get_active_alerts())
        last_update = datetime.now().strftime('%H:%M:%S')
        from data_loader import ALL_STOCKS
        total_stocks = len(ALL_STOCKS)
        next_day_count = len(next_day_predictions) if next_day_predictions else 0
        self.stats_label.config(text=f"Stocks Monitored: {total_stocks} | Active Alerts: {active_alerts} | High Chance: {len(high_chance)} | Strong Trends: {len(strong_trends)} | Agent Picks: {len(agent_analysis)} | Next-Day Picks: {next_day_count} | Last Update: {last_update}")


        # Schedule next update
        self.root.after(5000, self.update_alerts)  # Update every 5 seconds

    def clear_alerts(self):
        """Clear all alerts."""
        self.monitor.alerts.clear()
        self.alerts_text.delete(1.0, tk.END)
        self.alerts_text.insert(tk.END, "Alerts cleared.\n")

    def show_notification(self, title, message):
        """Show a notification."""
        try:
            from plyer import notification
            notification.notify(
                title=title,
                message=message,
                app_name="ShareAgent Pro",
                timeout=5
            )
        except ImportError:
            # Fallback to messagebox
            messagebox.showinfo(title, message)

    def on_closing(self):
        """Handle window closing."""
        if self.monitoring_active:
            self.monitor.stop_monitoring()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = ShareAgentGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()