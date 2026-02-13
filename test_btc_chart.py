#!/usr/bin/env python3
"""
Test script to generate BTC closing price chart from CoinGecko API.
This script will be converted to a Lambda function.
"""
import json
import urllib.request
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os

def get_btc_prices():
    """Fetch BTC closing prices from CoinGecko API for the last 30 days."""
    # Calculate date range (last 30 days)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    # CoinGecko API endpoint for market chart
    url = f"https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=30&interval=daily"
    
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))
        
        # Extract prices (each price is [timestamp, price])
        prices = data.get('prices', [])
        
        # Convert to lists for plotting
        timestamps = [datetime.fromtimestamp(price[0]/1000) for price in prices]
        closing_prices = [price[1] for price in prices]
        
        return timestamps, closing_prices
    except Exception as e:
        print(f"Error fetching BTC prices: {e}")
        return None, None

def create_btc_chart(timestamps, prices, output_file):
    """Create a Plotly line chart of BTC closing prices."""
    if not timestamps or not prices:
        print("No data available to create chart")
        return False
    
    # Create the line chart
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=timestamps,
        y=prices,
        mode='lines+markers',
        name='BTC Closing Price',
        line=dict(color='#F7931A', width=2),
        marker=dict(size=6)
    ))
    
    # Update layout for better visualization
    fig.update_layout(
        title={
            'text': 'Bitcoin (BTC) Closing Prices - Last 30 Days',
            'font': {'size': 20, 'color': '#333'}
        },
        xaxis_title='Date',
        yaxis_title='Price (USD)',
        template='plotly_white',
        hovermode='x unified',
        xaxis=dict(
            tickformat='%b %d, %Y',
            tickangle=-45
        ),
        yaxis=dict(
            tickformat='$,.0f'
        ),
        margin=dict(l=50, r=50, t=80, b=100)
    )
    
    # Save as self-contained HTML file
    fig.write_html(output_file, include_plotlyjs=True, full_html=True)
    print(f"Chart saved to: {output_file}")
    return True

def main():
    """Main function to generate BTC chart."""
    print("Fetching BTC prices from CoinGecko API...")
    timestamps, prices = get_btc_prices()
    
    if timestamps and prices:
        output_file = "/workspace/project/btc_lambda_20260213_081938/btc_chart.html"
        if create_btc_chart(timestamps, prices, output_file):
            print("Chart generated successfully!")
            print(f"File: {output_file}")
        else:
            print("Failed to create chart")
    else:
        print("Failed to fetch BTC prices")

if __name__ == "__main__":
    main()