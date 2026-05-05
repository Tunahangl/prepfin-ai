# 🚀 Institutional SMC AI-Trading Engine (PyTorch + LSTM)

## 📌 Overview
This project bridges the gap between **Institutional Smart Money Concepts (SMC)** and **Deep Learning**. Instead of relying on rigid, hardcoded trading rules or basic indicators (RSI/MACD), this architecture utilizes a custom-built **LSTM Neural Network** to analyze market structure context, liquidity proximity, and momentum over a 60-candle rolling window.

The engine acts as a highly selective filter: It generates raw SMC trade setups using a top-down Multi-Timeframe (MTF) analysis, and then feeds those setups into the PyTorch LSTM brain. The AI evaluates the 3D Tensor context and outputs a probabilistic confidence score, allowing the system to filter out liquidity traps and execute only high-probability "sniper" trades.

## 🧠 Architecture

### 1. The Raw SMC Engine (`algo_core/`)
- **Data Engine:** Processes M1 tick data and generates MTF matrices (5M, 15M, 1H) using vectorized Pandas operations.
- **Structure Engine:** Maps market conditions using Bos/CHoCH state machines and identifies Higher Timeframe (1H) Premium/Discount zones.
- **Liquidity Engine:** Dynamically calculates Fair Value Gaps (FVG) and Order Blocks, tracking liquidity sweeps.

### 2. The AI Preprocessor (`ai_preprocessor.py`)
Converts raw price action into Machine Learning-ready 3D Tensors `(Batch, Time_Steps, Features)`.
- **Features Engineered (F=8):**
  - Return Percentage (Normalized Volatility)
  - Time Cyclicality (Sine/Cosine of the session clock)
  - Distance to Major Highs/Lows (Proximity to Liquidity Pools)
  - FVG Size Normalization
- **Window Size:** $T = 60$ (A 5-hour chronological lookback for context).

### 3. The Deep Learning Brain (`ai_trainer.py`)
Built with **PyTorch**, the neural network is designed to understand sequential market momentum.
- **Layer 1:** LSTM (Macro Context) -> Dropout (Anti-overfitting)
- **Layer 2:** LSTM (Micro Decision) -> Dropout
- **Output:** Dense Layer with Sigmoid Activation (Confidence Probability)
- **Loss Function:** `BCEWithLogitsLoss` utilizing dynamic Class Weights to solve the massive class imbalance inherent in trading data.

## 📊 Walk-Forward Validation
The model was trained on 1 year of EURUSD 1M/5M data. It employs strict chronological splitting (80% Train, 20% Validation) to prevent data leakage and look-ahead bias, backed by an `EarlyStopping` mechanism to preserve generalization in live markets.

## 🔮 Future Roadmap (Phase 2)
- **Dynamic Trade Management:** AI-controlled trailing stops and partial profit taking.
- **Advanced ICT Features:** Integration of Volume Profile and Session Killzones.
- **NLP News Analyzer:** Scraping macroeconomic news sentiment to feed as an additional feature into the LSTM tensor.

## 🛠 Tech Stack
- **Python 3.x**
- **PyTorch** (Deep Learning Architecture)
- **Pandas / NumPy** (Data Manipulation & Tensor operations)
- **Matplotlib** (Learning Curve Visualization)

---
*Developed by Tunahan - Data Scientist & Quant Developer*
