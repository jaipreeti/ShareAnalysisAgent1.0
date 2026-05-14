import pandas as pd
import numpy as np
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
import joblib
from data_loader import download_intraday, download_intraday_chunks, ALL_STOCKS, INDIAN_STOCKS
from features import build_feature_matrix
from model import load_model, predict_direction
import os
import requests
from bs4 import BeautifulSoup
import re
import yfinance as yf

try:
    import winsound
except ImportError:
    winsound = None


class StockMonitor:
    def __init__(self, model_path="share_agent_model.joblib", alert_threshold=0.7):
        self.model_path = model_path
        self.alert_threshold = alert_threshold
        self.is_monitoring = False
        self.monitor_thread = None
        self.alerts = []
        self.high_chance_stocks = []
        self.strong_trend_stocks = []
        self.agent_analysis_stocks = []
        self.change_history_table = []
        self.next_day_predictions = []
        self.is_analyzing_next_day = False
        self.model = None
        self.high_chance_threshold = 0.55
        self.trend_threshold = 0.6  # For strong trends (>1% potential)
        self.sound_threshold = 0.75
        self.enable_sound_alerts = True
        self.max_workers = min(16, max(4, (os.cpu_count() or 4) * 2))

        # Load model if exists
        if os.path.exists(model_path):
            self.model = load_model(model_path)
        else:
            print("Warning: No trained model found. Please train the model first.")

    def start_monitoring(self, interval_minutes=2):
        """Start continuous monitoring of Indian stocks."""
        if self.is_monitoring:
            print("Already monitoring...")
            return

        self.is_monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, args=(interval_minutes,))
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        print(f"Started monitoring {len(ALL_STOCKS)} stocks every {interval_minutes} minutes...")

    def stop_monitoring(self):
        """Stop monitoring."""
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=10)
        print("Monitoring stopped.")

    def _monitor_loop(self, interval_minutes):
        """Main monitoring loop."""
        while self.is_monitoring:
            try:
                self._analyze_all_stocks()
                time.sleep(interval_minutes * 60)  # Convert to seconds
            except Exception as e:
                print(f"Error in monitoring loop: {e}")
                time.sleep(60)  # Wait 1 minute before retrying

    def _analyze_all_stocks(self):
        """Analyze all stocks for signals."""
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Downloading data for {len(ALL_STOCKS)} stocks in batches...")
        self.high_chance_stocks = []
        self.strong_trend_stocks = []
        self.agent_analysis_stocks = []
        self.change_history_table = []
        all_results = []

        stock_data = download_intraday_chunks(ALL_STOCKS, interval="15m", period="5d", chunk_size=70)
        if not stock_data:
            print("No stock data downloaded for this cycle.")
            return

        print(f"Downloaded data for {len(stock_data)} stocks. Analyzing now...")
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_map = {executor.submit(self._analyze_stock, ticker, stock_data.get(ticker)): ticker for ticker in stock_data.keys()}
            for future in as_completed(future_map):
                try:
                    result = future.result()
                    if result:
                        all_results.append(result)
                        if result['direction'] == 'UP' and result['confidence'] >= self.high_chance_threshold:
                            self.high_chance_stocks.append(result)
                        if result['confidence'] >= self.alert_threshold:
                            self._add_alert(result)
                        if result['confidence'] >= self.trend_threshold:
                            self.strong_trend_stocks.append(result)

                        # Agent analysis: evaluate stocks with moderate to strong signals
                        if result['confidence'] >= 0.6:
                            agent_signal = self._agent_analysis(result)
                            if agent_signal:
                                self.agent_analysis_stocks.append(agent_signal)
                except Exception as e:
                    ticker = future_map.get(future, 'unknown')
                    print(f"Error analyzing {ticker}: {e}")
                    continue

        self.high_chance_stocks.sort(key=lambda x: x['confidence'], reverse=True)
        self.strong_trend_stocks.sort(key=lambda x: x['confidence'], reverse=True)
        self.change_history_table = sorted(
            [result for result in all_results if result.get('change_history') and all(p > 0 for p in result['change_history'])],
            key=lambda x: sum(x.get('change_history', [])),
            reverse=True
        )[:5]
        self.agent_analysis_stocks.sort(key=lambda x: x['confidence_score'], reverse=True)

        # Clean old alerts (keep last 50)
        if len(self.alerts) > 50:
            self.alerts = self.alerts[-50:]

    def deep_analyze_stock(self, ticker):
        """Run deep analysis for a single ticker and return detailed reasoning."""
        if not ticker:
            return None

        symbol = ticker.strip().upper()
        candidates = [symbol] if '.' in symbol else [f"{symbol}.NS", f"{symbol}.BO"]

        for candidate in candidates:
            result = self._analyze_stock(candidate)
            if result is not None:
                notes = self._build_deep_analysis_notes(candidate, result)
                result['analysis_notes'] = notes
                return result

        return None

    def _build_deep_analysis_notes(self, ticker, result):
        notes = []
        data = download_intraday(ticker, interval="5m", period="2d")
        if data.empty or len(data) < 20:
            notes.append("Insufficient 5-minute intraday data for deeper analysis.")
            return notes

        try:
            indicators = build_feature_matrix(data)
            if indicators.empty:
                notes.append("Unable to generate technical indicators for deep analysis.")
                return notes

            latest = indicators.iloc[-1]
            if latest['rsi_14'] > 70:
                notes.append("RSI is overbought, which may signal a pullback.")
            elif latest['rsi_14'] < 30:
                notes.append("RSI is oversold, which may signal a bounce.")
            else:
                notes.append(f"RSI is neutral at {latest['rsi_14']:.1f}.")

            avg_volume = data['volume'].tail(20).mean()
            current_volume = float(data['volume'].iloc[-1])
            if current_volume > avg_volume * 2:
                notes.append("Volume spike detected, indicating strong interest.")
            else:
                notes.append("Volume is normal relative to recent history.")

            recent_closes = data['close'].tail(5)
            up_moves = sum(1 for i in range(1, len(recent_closes)) if recent_closes.iloc[i] > recent_closes.iloc[i-1])
            down_moves = sum(1 for i in range(1, len(recent_closes)) if recent_closes.iloc[i] < recent_closes.iloc[i-1])
            if up_moves >= 4:
                notes.append("Recent price momentum is strongly bullish.")
            elif down_moves >= 4:
                notes.append("Recent price momentum is strongly bearish.")
            else:
                notes.append("Recent price momentum is mixed.")

            bb_width = latest['bb_upper'] - latest['bb_lower']
            avg_bb_width = (indicators['bb_upper'] - indicators['bb_lower']).tail(20).mean()
            if bb_width < avg_bb_width * 0.7:
                notes.append("Bollinger Bands are squeezed, suggesting a possible breakout.")
            else:
                notes.append("Bollinger Bands are wider than average.")

            if abs(latest['macd'] - latest['macd_signal']) < 0.1:
                notes.append("MACD is near its signal line, indicating possible trend change.")
            else:
                notes.append("MACD is diverging from its signal line.")

            if latest['adx_14'] > 40:
                notes.append("ADX indicates a strong trend.")
            else:
                notes.append("ADX indicates a weak or developing trend.")

            if latest['bullish_engulfing']:
                notes.append("A bullish engulfing candle pattern is present.")
            if latest['bearish_engulfing']:
                notes.append("A bearish engulfing candle pattern is present.")
            if latest['hammer']:
                notes.append("A hammer candle has formed, which may signal a reversal.")
            if latest['shooting_star']:
                notes.append("A shooting star has formed, which may signal bearish reversal.")

            if result['confidence'] >= 0.8:
                notes.append("Model confidence is strong.")
            else:
                notes.append("Model confidence is moderate.")

        except Exception as e:
            notes.append(f"Deep indicator analysis failed: {e}")

        return notes

    def analyze_next_day_predictions(self):
        """Comprehensive analysis for next day's top 5 gainers (>5% potential)."""
        if self.is_analyzing_next_day:
            print("Next day analysis already running...")
            return

        self.is_analyzing_next_day = True
        print("Starting comprehensive next-day analysis... This may take 30-60 minutes.")

        def run_analysis():
            try:
                predictions = self._comprehensive_next_day_analysis()
                self.next_day_predictions = predictions[:5]  # Top 5 only
                print(f"Next day analysis complete. Found {len(self.next_day_predictions)} high-potential stocks.")
            except Exception as e:
                print(f"Error in next day analysis: {e}")
            finally:
                self.is_analyzing_next_day = False

        threading.Thread(target=run_analysis, daemon=True).start()

    def _comprehensive_next_day_analysis(self):
        """Perform deep analysis for next day predictions."""
        candidates = []
        analyzed_stocks = []

        # Focus on top 100 stocks for deep analysis
        top_stocks = ALL_STOCKS[:100]

        print(f"Analyzing {len(top_stocks)} top stocks for next-day potential...")

        for ticker in top_stocks:
            try:
                analysis = self._deep_stock_analysis(ticker)
                if analysis and analysis['next_day_potential'] > 5.0:
                    candidates.append(analysis)
                    print(f"✓ {ticker}: {analysis['next_day_potential']:.1f}% potential")
                else:
                    print(f"✗ {ticker}: Insufficient potential")

                analyzed_stocks.append(ticker)
                time.sleep(1)  # Rate limiting

            except Exception as e:
                print(f"Error analyzing {ticker}: {e}")
                continue

        # Sort by potential and return top candidates
        candidates.sort(key=lambda x: x['next_day_potential'], reverse=True)
        return candidates

    def _deep_stock_analysis(self, ticker):
        """Comprehensive analysis of a single stock for next-day potential."""
        score = 0
        reasons = []
        confidence_factors = []

        try:
            # 1. TECHNICAL ANALYSIS (40% weight)
            tech_score, tech_reasons = self._technical_analysis(ticker)
            score += tech_score * 0.4
            reasons.extend(tech_reasons)

            # 2. FUNDAMENTAL ANALYSIS (25% weight)
            fund_score, fund_reasons = self._fundamental_analysis(ticker)
            score += fund_score * 0.25
            reasons.extend(fund_reasons)

            # 3. NEWS & SENTIMENT ANALYSIS (20% weight)
            news_score, news_reasons = self._news_sentiment_analysis(ticker)
            score += news_score * 0.2
            reasons.extend(news_reasons)

            # 4. MARKET CONTEXT (10% weight)
            market_score, market_reasons = self._market_context_analysis(ticker)
            score += market_score * 0.1
            reasons.extend(market_reasons)

            # 5. MOMENTUM & VOLUME ANALYSIS (5% weight)
            momentum_score, momentum_reasons = self._momentum_volume_analysis(ticker)
            score += momentum_score * 0.05
            reasons.extend(momentum_reasons)

            # Calculate next day potential
            next_day_potential = score * 2  # Convert score to percentage

            if next_day_potential > 5.0 and len(reasons) >= 3:
                return {
                    'ticker': ticker.replace('.NS', '').replace('.BO', ''),
                    'next_day_potential': next_day_potential,
                    'confidence_level': min(100, score * 10),
                    'reasons': reasons[:5],  # Top 5 reasons
                    'analysis_timestamp': datetime.now(),
                    'recommendation': 'BUY' if score > 30 else 'HOLD'
                }

        except Exception as e:
            print(f"Deep analysis failed for {ticker}: {e}")

        return None

    def _technical_analysis(self, ticker):
        """Advanced technical analysis for next-day prediction."""
        score = 0
        reasons = []

        try:
            # Get data and add technical indicators
            data_15m = download_intraday(ticker, interval="15m", period="30d")
            if data_15m.empty or len(data_15m) < 50:
                return 0, ["Insufficient technical data"]

            # Add technical indicators
            indicators_15m = build_feature_matrix(data_15m)
            if indicators_15m.empty:
                return 0, ["Unable to generate technical indicators"]

            latest = indicators_15m.iloc[-1]

            # Trend Analysis using moving averages
            if len(data_15m) >= 20:
                sma_20 = data_15m['close'].tail(20).mean()
                sma_50 = data_15m['close'].tail(50).mean() if len(data_15m) >= 50 else sma_20
                current = data_15m['close'].iloc[-1]

                if current > sma_20 > sma_50:
                    score += 15
                    reasons.append("Strong uptrend across timeframes")
                elif current > sma_20 and sma_20 > sma_50:
                    score += 10
                    reasons.append("Moderate uptrend")

            # RSI Analysis
            rsi = latest.get('rsi_14', 50)
            if 40 < rsi < 70:
                score += 10
                reasons.append("Healthy RSI in bullish zone")
            elif rsi < 30:
                score += 8
                reasons.append("RSI oversold bounce potential")

            # Bollinger Bands
            bb_upper = latest.get('bb_upper', current)
            bb_lower = latest.get('bb_lower', current)

            if bb_upper > bb_lower:
                bb_position = (current - bb_lower) / (bb_upper - bb_lower)

                if bb_position < 0.2:
                    score += 12
                    reasons.append("Price near lower Bollinger Band")
                elif bb_position > 0.8:
                    score += 5
                    reasons.append("Price testing upper resistance")

            # MACD Analysis
            macd = latest.get('macd', 0)
            macd_signal = latest.get('macd_signal', 0)

            if macd > macd_signal and macd > 0:
                score += 8
                reasons.append("MACD bullish crossover")

            # Volume Analysis
            avg_volume = data_15m['volume'].tail(20).mean()
            current_volume = data_15m['volume'].iloc[-1]

            if current_volume > avg_volume * 1.5:
                score += 6
                reasons.append("Above average volume")

            # Candlestick Patterns (simplified)
            if len(data_15m) >= 3:
                recent = data_15m.tail(3)
                # Bullish engulfing
                if (recent['close'].iloc[-1] > recent['open'].iloc[-1] and
                    recent['close'].iloc[-2] < recent['open'].iloc[-2] and
                    recent['close'].iloc[-1] > recent['open'].iloc[-2]):
                    score += 10
                    reasons.append("Bullish engulfing pattern")

            return score, reasons

        except Exception as e:
            return 0, [f"Technical analysis error: {e}"]

    def _fundamental_analysis(self, ticker):
        """Fundamental analysis for company strength."""
        score = 0
        reasons = []

        try:
            # Get company info
            stock = yf.Ticker(ticker)
            info = stock.info

            if not info:
                return 0, ["No fundamental data available"]

            # Market Cap (prefer mid-cap companies)
            market_cap = info.get('marketCap', 0)
            if 5000000000 < market_cap < 50000000000:  # 5B to 50B
                score += 15
                reasons.append("Optimal market cap for growth")
            elif market_cap > 100000000000:  # Too big
                score += 5
                reasons.append("Large cap stability")

            # P/E Ratio
            pe_ratio = info.get('trailingPE', 0)
            if 10 < pe_ratio < 25:
                score += 10
                reasons.append("Reasonable P/E valuation")
            elif pe_ratio < 10:
                score += 5
                reasons.append("Potentially undervalued")

            # Revenue Growth
            revenue_growth = info.get('revenueGrowth', 0)
            if revenue_growth > 0.1:  # 10% growth
                score += 12
                reasons.append("Strong revenue growth")
            elif revenue_growth > 0:
                score += 6
                reasons.append("Positive revenue growth")

            # Profit Margins
            profit_margin = info.get('profitMargins', 0)
            if profit_margin > 0.05:  # 5% margin
                score += 8
                reasons.append("Healthy profit margins")

            # Debt to Equity
            debt_to_equity = info.get('debtToEquity', 0)
            if debt_to_equity < 1:
                score += 6
                reasons.append("Low debt levels")

            # Beta (volatility)
            beta = info.get('beta', 1)
            if 0.8 < beta < 1.5:
                score += 4
                reasons.append("Moderate volatility")

            return score, reasons

        except Exception as e:
            return 0, [f"Fundamental analysis error: {e}"]

    def _news_sentiment_analysis(self, ticker):
        """Analyze news and market sentiment."""
        score = 0
        reasons = []

        try:
            stock = yf.Ticker(ticker)
            news = stock.news

            if not news:
                return 5, ["Neutral news sentiment"]

            positive_words = ['upgrade', 'beat', 'growth', 'expansion', 'profit', 'rise', 'gain', 'bullish', 'buy']
            negative_words = ['downgrade', 'miss', 'loss', 'decline', 'fall', 'bearish', 'sell', 'concern', 'warning']

            positive_count = 0
            negative_count = 0

            for article in news[:10]:  # Check last 10 news items
                title = article.get('title', '').lower()
                summary = article.get('summary', '').lower()

                for word in positive_words:
                    if word in title or word in summary:
                        positive_count += 1
                        break

                for word in negative_words:
                    if word in title or word in summary:
                        negative_count += 1
                        break

            if positive_count > negative_count:
                score += 15
                reasons.append("Positive news sentiment")
            elif positive_count == negative_count:
                score += 8
                reasons.append("Neutral news sentiment")
            else:
                score += 2
                reasons.append("Mixed news sentiment")

            # Recent news volume
            if len(news) > 5:
                score += 5
                reasons.append("High news volume")

            return score, reasons

        except Exception as e:
            return 5, [f"News analysis error: {e}"]

    def _market_context_analysis(self, ticker):
        """Analyze market context and sector performance."""
        score = 0
        reasons = []

        try:
            # Get sector information
            stock = yf.Ticker(ticker)
            info = stock.info

            sector = info.get('sector', '')
            industry = info.get('industry', '')

            # Sector performance (simplified - in real implementation would check sector ETFs)
            strong_sectors = ['Technology', 'Healthcare', 'Consumer Cyclical', 'Communication Services']
            weak_sectors = ['Energy', 'Utilities', 'Real Estate']

            if sector in strong_sectors:
                score += 8
                reasons.append(f"Strong sector: {sector}")
            elif sector in weak_sectors:
                score += 2
                reasons.append(f"Weak sector: {sector}")
            else:
                score += 5
                reasons.append(f"Neutral sector: {sector}")

            # Market cap context
            market_cap = info.get('marketCap', 0)
            if market_cap > 10000000000:  # Large cap
                score += 3
                reasons.append("Large cap stability")
            elif market_cap > 1000000000:  # Mid cap
                score += 6
                reasons.append("Mid cap growth potential")
            else:  # Small cap
                score += 4
                reasons.append("Small cap volatility")

            return score, reasons

        except Exception as e:
            return 5, [f"Market context error: {e}"]

    def _momentum_volume_analysis(self, ticker):
        """Analyze momentum and volume patterns."""
        score = 0
        reasons = []

        try:
            data = download_intraday(ticker, interval="15m", period="10d")

            if data.empty or len(data) < 50:
                return 0, ["Insufficient momentum data"]

            # Price momentum
            returns = data['close'].pct_change()
            recent_momentum = returns.tail(20).mean()

            if recent_momentum > 0.001:  # Positive momentum
                score += 8
                reasons.append("Positive price momentum")
            elif recent_momentum < -0.001:
                score += 2
                reasons.append("Negative momentum")

            # Volume trend
            volume_trend = data['volume'].tail(20).pct_change().mean()

            if volume_trend > 0.1:
                score += 6
                reasons.append("Increasing volume trend")
            elif volume_trend > 0:
                score += 3
                reasons.append("Stable volume")

            # Volatility analysis
            volatility = returns.tail(20).std()
            avg_volatility = data['close'].pct_change().tail(100).std()

            if volatility > avg_volatility * 1.2:
                score += 4
                reasons.append("Above average volatility")

            return score, reasons

        except Exception as e:
            return 0, [f"Momentum analysis error: {e}"]

    def get_next_day_predictions(self):
        """Get the current next-day predictions."""
        return self.next_day_predictions

    def _agent_analysis(self, stock_result):
        """Advanced agent analysis for stocks with moderate to strong conviction."""
        if not stock_result:
            return None

        ticker = stock_result.get('raw_ticker', stock_result['ticker'])
        confidence_score = 0
        reasons = []

        try:
            # Get recent data for analysis
            data = download_intraday(ticker, interval="5m", period="2d")
            if data.empty or len(data) < 50:
                return None

            # Add technical indicators
            indicators = build_feature_matrix(data)
            if indicators.empty or len(indicators) < 5:
                return None

            latest = indicators.iloc[-1]

            # RSI Analysis (25% weight)
            current_rsi = latest.get('rsi_14', 50)
            avg_rsi = indicators['rsi_14'].tail(20).mean()

            if current_rsi < 35 and current_rsi < avg_rsi:
                confidence_score += 25
                reasons.append("RSI oversold with downward trend")
            elif current_rsi > 65 and current_rsi > avg_rsi:
                confidence_score += 20
                reasons.append("RSI overbought with upward momentum")

            # Volume Analysis (20% weight)
            volume_avg = data['volume'].tail(20).mean()
            current_volume = data['volume'].iloc[-1]

            if current_volume > volume_avg * 1.8:
                confidence_score += 20
                reasons.append("Volume spike detected")

            # Price Action (25% weight)
            recent_prices = data['close'].tail(10)
            price_change = (recent_prices.iloc[-1] - recent_prices.iloc[0]) / recent_prices.iloc[0] * 100

            if abs(price_change) > 2.5:
                confidence_score += 25
                direction = "upward" if price_change > 0 else "downward"
                reasons.append(f"Strong {direction} price movement")

            # Bollinger Bands (15% weight)
            bb_upper = latest.get('bb_upper', current)
            bb_lower = latest.get('bb_lower', current)

            if bb_upper > bb_lower:
                if current < bb_lower:
                    confidence_score += 15
                    reasons.append("Price below lower Bollinger Band")
                elif current > bb_upper:
                    confidence_score += 10
                    reasons.append("Price above upper Bollinger Band")

            # MACD Analysis (15% weight)
            macd = latest.get('macd', 0)
            signal = latest.get('macd_signal', 0)

            if macd > signal and macd > 0:
                confidence_score += 15
                reasons.append("MACD bullish crossover")

            # Only include stocks with moderate conviction (60+ score)
            if confidence_score >= 60 and len(reasons) >= 2:
                direction = "UP" if any("upward" in r or "bullish" in r or "below lower" in r for r in reasons) else "DOWN"

                return {
                    'ticker': stock_result['ticker'],
                    'direction': direction,
                    'confidence_score': confidence_score,
                    'price': stock_result['price'],
                    'change_percent': stock_result['change_percent'],
                    'reasons': reasons,
                    'timestamp': datetime.now()
                }

        except Exception as e:
            print(f"Agent analysis error for {ticker}: {e}")

        return None

    def _analyze_stock(self, ticker, data=None):
        """Analyze a single stock for trading signals."""
        if data is None:
            data = download_intraday(ticker, interval="15m", period="5d")
        if data.empty or len(data) < 50:  # Need minimum data
            return None

        # Add direction labels and build features
        labeled = data.copy()
        labeled["next_close"] = labeled["close"].shift(-1)
        labeled["direction"] = (labeled["next_close"] > labeled["close"]).astype(int)
        labeled = labeled.dropna()

        if len(labeled) < 20:
            return None

        dataset = build_feature_matrix(labeled)
        if dataset.empty:
            return None

        # Get latest features for prediction
        latest = dataset.tail(1).drop(columns=["direction"])

        if self.model is None:
            return None

        # Make prediction
        direction, probability = predict_direction(self.model, latest)
        up_probability = probability
        down_probability = 1 - probability
        current_price = float(data["close"].iloc[-1])
        pct_changes = data["close"].pct_change() * 100
        last_10_changes = pct_changes.tail(10).dropna().round(2).tolist()

        return {
            'ticker': ticker.replace('.NS', '').replace('.BO', ''),
            'raw_ticker': ticker,
            'direction': 'UP' if direction == 1 else 'DOWN',
            'confidence': up_probability if direction == 1 else down_probability,
            'up_probability': up_probability,
            'down_probability': down_probability,
            'price': current_price,
            'change_percent': ((data["close"].iloc[-1] - data["close"].iloc[-2]) / data["close"].iloc[-2] * 100) if len(data) >= 2 else 0,
            'change_history': last_10_changes,
            'timestamp': datetime.now(),
            'signal_strength': 'STRONG' if max(up_probability, down_probability) > 0.8 else 'MODERATE'
        }

    def _add_alert(self, signal):
        """Add alert to the list."""
        self.alerts.append(signal)
        print(f"🚨 ALERT: {signal['ticker']} - {signal['direction']} ({signal['confidence']:.2f})")
        if self.enable_sound_alerts and signal['confidence'] >= self.sound_threshold:
            if signal['confidence'] >= 0.85:
                count = 2
                duration = 1450
            else:
                count = 1
                duration = 1000
            threading.Thread(target=self._play_sound_alert, args=(count, duration), daemon=True).start()

    def _play_sound_alert(self, count=1, duration=1000):
        """Play sound alert beeps based on confidence."""
        if not winsound:
            return
        try:
            for i in range(count):
                winsound.Beep(1000, duration)
                if i < count - 1:
                    time.sleep(0.1)
        except Exception as e:
            print(f"Sound alert failed: {e}")

    def get_alerts(self, limit=10):
        """Get recent alerts."""
        return self.alerts[-limit:] if self.alerts else []

    def get_high_chance_stocks(self, limit=15):
        """Get the current list of top high-chance up stocks."""
        return self.high_chance_stocks[:limit] if self.high_chance_stocks else []

    def get_strong_trend_stocks(self, limit=15):
        """Get the current list of stocks with strong trends (>1% potential)."""
        return self.strong_trend_stocks[:limit] if self.strong_trend_stocks else []

    def get_agent_analysis_stocks(self, limit=10):
        """Get the current list of stocks with moderate conviction analysis."""
        return self.agent_analysis_stocks[:limit] if self.agent_analysis_stocks else []

    def get_change_history_table(self, limit=5):
        """Get the top stocks with only positive recent change percentages."""
        return self.change_history_table[:limit] if self.change_history_table else []

    def get_active_alerts(self):
        """Get alerts from last analysis session."""
        recent_time = datetime.now() - timedelta(minutes=10)
        return [alert for alert in self.alerts if alert['timestamp'] > recent_time]

    def update_threshold(self, new_threshold):
        """Update alert threshold."""
        self.alert_threshold = new_threshold
        print(f"Alert threshold updated to {new_threshold}")

    def retrain_model(self, stock_list=None):
        """Retrain the model on new data."""
        if stock_list is None:
            stock_list = INDIAN_STOCKS[:5]  # Train on first 5 stocks for demo

        print(f"Retraining model on {len(stock_list)} stocks...")

        all_data = []
        for ticker in stock_list:
            data = download_intraday(ticker, interval="15m", period="30d")
            if not data.empty:
                labeled = data.copy()
                labeled["next_close"] = labeled["close"].shift(-1)
                labeled["direction"] = (labeled["next_close"] > labeled["close"]).astype(int)
                labeled = labeled.dropna()

                if len(labeled) > 20:
                    dataset = build_feature_matrix(labeled)
                    if not dataset.empty:
                        all_data.append(dataset)

        if all_data:
            combined_data = pd.concat(all_data, ignore_index=True)
            X = combined_data.drop(columns=["direction"])
            y = combined_data["direction"]

            from model import train_model
            model, report, accuracy = train_model(X, y, self.model_path)
            self.model = model
            print(f"Model retrained with accuracy: {accuracy:.4f}")
            return True

        return False