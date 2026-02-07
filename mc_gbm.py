"""
Monte Carlo GBM Stock Price Simulator
Simulates future price paths using Geometric Brownian Motion
"""

from __future__ import annotations

from datetime import datetime
import sys


def _missing_deps_exit(missing: list[str]) -> "None":
    missing_str = ", ".join(sorted(missing))
    py = sys.executable or "python"
    raise SystemExit(
        f"Missing dependency(ies): {missing_str}\n\n"
        "Install project dependencies with:\n"
        f"  {py} -m pip install -r requirements.txt\n"
    )


missing: list[str] = []

try:
    import numpy as np
except ModuleNotFoundError:
    missing.append("numpy")

try:
    import pandas as pd
except ModuleNotFoundError:
    missing.append("pandas")

try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError:
    missing.append("matplotlib")

try:
    import yfinance as yf
except ModuleNotFoundError:
    missing.append("yfinance")

if missing:
    _missing_deps_exit(missing)


def load_stock_data(ticker, period="2y"):
    """Load historical stock data using yfinance"""
    print(f"Fetching data for {ticker}...")
    stock = yf.Ticker(ticker)
    df = stock.history(period=period)
    return df['Close']


def estimate_parameters(prices):
    """
    Estimate drift (mu) and volatility (sigma) from historical prices

    Returns:
        mu: drift (annualized)
        sigma: volatility (annualized)
    """
    # Calculate log returns
    log_returns = np.log(prices / prices.shift(1)).dropna()

    # Estimate parameters from daily returns
    mu_daily = log_returns.mean()
    sigma_daily = log_returns.std()

    # Annualize (assuming 252 trading days per year)
    mu = mu_daily * 252
    sigma = sigma_daily * np.sqrt(252)

    return mu, sigma, log_returns


def simulate_gbm_paths(S0, mu, sigma, T, steps, num_simulations):
    """
    Simulate stock price paths using Geometric Brownian Motion

    Parameters:
        S0: initial stock price
        mu: drift (annualized)
        sigma: volatility (annualized)
        T: time horizon in years
        steps: number of time steps
        num_simulations: number of paths to simulate

    Returns:
        numpy array of shape (steps+1, num_simulations)
    """
    dt = T / steps  # time step

    # Initialize price paths array
    prices = np.zeros((steps + 1, num_simulations))
    prices[0] = S0

    # Generate random shocks
    Z = np.random.standard_normal((steps, num_simulations))

    # Simulate price paths using GBM formula
    for t in range(1, steps + 1):
        prices[t] = prices[t-1] * np.exp(
            (mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z[t-1]
        )

    return prices


def plot_simulation_paths(prices, num_paths=50):
    """Plot a sample of simulated price paths"""
    plt.figure(figsize=(12, 6))

    # Plot sample paths
    for i in range(min(num_paths, prices.shape[1])):
        plt.plot(prices[:, i], alpha=0.3, linewidth=0.8)

    # Plot mean path
    mean_path = prices.mean(axis=1)
    plt.plot(mean_path, color='red', linewidth=2, label='Mean Path')

    plt.xlabel('Trading Days')
    plt.ylabel('Stock Price ($)')
    plt.title(f'Monte Carlo Simulation: {num_paths} Sample Price Paths')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('simulated_paths.png', dpi=300, bbox_inches='tight')
    print("Saved: simulated_paths.png")


def plot_terminal_distribution(terminal_prices, current_price):
    """Plot histogram of terminal prices"""
    plt.figure(figsize=(12, 6))

    plt.hist(terminal_prices, bins=100, alpha=0.7, edgecolor='black')
    plt.axvline(current_price, color='red', linestyle='--', linewidth=2,
                label=f'Current Price: ${current_price:.2f}')
    plt.axvline(terminal_prices.mean(), color='green', linestyle='--', linewidth=2,
                label=f'Expected Price: ${terminal_prices.mean():.2f}')

    plt.xlabel('Terminal Stock Price ($)')
    plt.ylabel('Frequency')
    plt.title('Distribution of Terminal Prices (252 Trading Days)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('terminal_distribution.png', dpi=300, bbox_inches='tight')
    print("Saved: terminal_distribution.png")


def calculate_metrics(terminal_prices, current_price):
    """Calculate and display key metrics"""
    expected_price = terminal_prices.mean()
    p5 = np.percentile(terminal_prices, 5)
    p50 = np.percentile(terminal_prices, 50)
    p95 = np.percentile(terminal_prices, 95)
    prob_below_current = (terminal_prices < current_price).sum() / len(terminal_prices)

    print("\n" + "="*60)
    print("SIMULATION RESULTS")
    print("="*60)
    print(f"Current price:                ${current_price:.2f}")
    print(f"Expected terminal price:      ${expected_price:.2f}")
    print(f"  5th percentile:             ${p5:.2f}")
    print(f" 50th percentile (median):    ${p50:.2f}")
    print(f" 95th percentile:             ${p95:.2f}")
    print(f"P(final < current):           {prob_below_current:.2%}")
    print("="*60 + "\n")

    return {
        'current': current_price,
        'expected': expected_price,
        'p5': p5,
        'p50': p50,
        'p95': p95,
        'prob_below': prob_below_current
    }


def main():
    # Configuration
    TICKER = "SPY"
    NUM_SIMULATIONS = 10000
    FORECAST_DAYS = 252  # 1 year of trading days
    T = 1.0  # 1 year

    # Load data
    prices = load_stock_data(TICKER)
    current_price = prices.iloc[-1]

    # Estimate parameters
    mu, sigma, log_returns = estimate_parameters(prices)
    print(f"\nEstimated Parameters:")
    print(f"  Drift (μ):       {mu:.4f} ({mu*100:.2f}% annualized)")
    print(f"  Volatility (σ):  {sigma:.4f} ({sigma*100:.2f}% annualized)")

    # Run simulation
    print(f"\nRunning {NUM_SIMULATIONS:,} simulations...")
    np.random.seed(42)  # For reproducibility
    simulated_prices = simulate_gbm_paths(
        S0=current_price,
        mu=mu,
        sigma=sigma,
        T=T,
        steps=FORECAST_DAYS,
        num_simulations=NUM_SIMULATIONS
    )

    # Extract terminal prices
    terminal_prices = simulated_prices[-1, :]

    # Generate plots
    print("\nGenerating visualizations...")
    plot_simulation_paths(simulated_prices, num_paths=50)
    plot_terminal_distribution(terminal_prices, current_price)

    # Calculate and display metrics
    metrics = calculate_metrics(terminal_prices, current_price)

    print("Done! Check the generated PNG files for visualizations.")


if __name__ == "__main__":
    main()
