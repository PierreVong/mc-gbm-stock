# Monte Carlo GBM Stock Price Simulator

Simple Monte Carlo GBM simulator in Python to forecast a stock's future price distribution using historical drift and volatility.

## Overview

This project uses **Geometric Brownian Motion (GBM)** to simulate thousands of possible future price paths for a stock. By running Monte Carlo simulations, we can visualize the distribution of potential outcomes and quantify uncertainty in stock price forecasts.

## Mathematical Model

GBM models stock prices as:

```
S(t+1) = S(t) × exp((μ - 0.5σ²)Δt + σ√Δt × Z(t))
```

Where:
- `S(t)` = stock price at time t
- `μ` = drift (expected return)
- `σ` = volatility (standard deviation of returns)
- `Δt` = time step (1/252 for daily steps)
- `Z(t)` = random normal variable

## Features

- Fetches historical data using `yfinance`
- Estimates drift (μ) and volatility (σ) from historical log returns
- Simulates 10,000 price paths over 252 trading days (1 year)
- Generates professional visualizations:
  - Sample simulated price paths
  - Distribution of terminal prices
  - Key statistical metrics

## Installation

```bash
git clone <your-repo-url>
cd mc-gbm-stock
python -m pip install -r requirements.txt
```

## Usage

Run the simulation:

```bash
python mc_gbm.py
```

If you're using the checked-in conda environment under `.conda/`, install and run using that interpreter:

```bash
./.conda/bin/python -m pip install -r requirements.txt
./.conda/bin/python mc_gbm.py
```

### Troubleshooting

If you see `ModuleNotFoundError: No module named 'numpy'` (or `pandas`, `matplotlib`, `yfinance`), it means you're running `python` from an environment that doesn't have dependencies installed. Re-run:

```bash
python -m pip install -r requirements.txt
```

The script will:
1. Fetch 2 years of historical data for SPY (configurable)
2. Calculate drift and volatility parameters
3. Run 10,000 Monte Carlo simulations
4. Generate visualization plots
5. Display statistical metrics

## Sample Output

### Estimated Parameters
```
Estimated Parameters:
  Drift (μ):       0.1234 (12.34% annualized)
  Volatility (σ):  0.1856 (18.56% annualized)
```

### Simulated Price Paths

![Simulated Paths](simulated_paths.png)

*Sample plot showing 50 simulated price trajectories with the mean path highlighted in red.*

### Terminal Price Distribution

![Terminal Distribution](terminal_distribution.png)

*Histogram showing the distribution of final prices after 252 trading days.*

### Key Metrics

```
============================================================
SIMULATION RESULTS
============================================================
Current price:                $450.00
Expected terminal price:      $485.32
  5th percentile:             $365.21
 50th percentile (median):    $478.45
 95th percentile:             $625.89
P(final < current):           38.50%
============================================================
```

## Interpretation

- **Expected terminal price**: The average outcome across all simulations
- **Percentiles**: Show the range of likely outcomes
  - 5th percentile: 95% of simulations end above this price
  - 95th percentile: 95% of simulations end below this price
- **P(final < current)**: Probability of losing money (ending below current price)

## Customization

Edit the configuration in `mc_gbm.py`:

```python
TICKER = "SPY"           # Change to any ticker (AAPL, TSLA, etc.)
NUM_SIMULATIONS = 10000  # Number of paths to simulate
FORECAST_DAYS = 252      # Trading days to forecast (252 ≈ 1 year)
```

## Project Structure

```
mc-gbm-stock/
├── README.md                   # This file
├── requirements.txt            # Python dependencies
├── mc_gbm.py                   # Main simulation script
├── data/                       # Optional: store CSV data
│   └── SPY.csv
├── simulated_paths.png         # Generated: sample paths
└── terminal_distribution.png   # Generated: histogram
```

## Limitations & Assumptions

- **GBM assumes**: constant drift and volatility (not realistic for all stocks)
- **No jump events**: doesn't model sudden crashes or spikes
- **Historical ≠ future**: past volatility may not predict future volatility
- **No dividends**: model doesn't account for dividend payments

Use this as a learning tool and starting point, not for actual trading decisions.

## Dependencies

- `numpy` - numerical computations
- `pandas` - data manipulation
- `matplotlib` - plotting
- `yfinance` - fetch historical stock data

## License

MIT License - feel free to use and modify.

## Contributing

Suggestions and improvements welcome! Open an issue or submit a pull request.

---

**Disclaimer**: This is for educational purposes only. Not financial advice.
