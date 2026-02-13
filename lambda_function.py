"""
AWS Lambda function to generate BTC closing price chart and upload to S3.
"""
import json
import urllib.request
import boto3
import plotly.graph_objects as go
from datetime import datetime, timedelta
import uuid
import os

def get_btc_prices():
    """Fetch BTC closing prices from CoinGecko API for the last 30 days."""
    # CoinGecko API endpoint for market chart
    url = "https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=30&interval=daily"
    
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

def create_btc_chart(timestamps, prices):
    """Create a Plotly line chart of BTC closing prices and return HTML content."""
    if not timestamps or not prices:
        return None
    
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
    
    # Return HTML as string
    return fig.to_html(include_plotlyjs=True, full_html=True)

def upload_to_s3(html_content, bucket_name, object_name):
    """Upload HTML content to S3 bucket."""
    s3_client = boto3.client('s3')
    
    try:
        s3_client.put_object(
            Body=html_content,
            Bucket=bucket_name,
            Key=object_name,
            ContentType='text/html'
        )
        return True
    except Exception as e:
        print(f"Error uploading to S3: {e}")
        return False

def lambda_handler(event, context):
    """Main Lambda handler function."""
    # S3 bucket configuration
    S3_BUCKET = 'n8nquickstart2026'
    FILE_PREFIX = 'btc-chart-'
    
    # Generate unique filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    object_name = f"{FILE_PREFIX}{timestamp}_{unique_id}.html"
    
    print("Fetching BTC prices from CoinGecko API...")
    timestamps, prices = get_btc_prices()
    
    if not timestamps or not prices:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': 'Failed to fetch BTC prices'})
        }
    
    print(f"Retrieved {len(prices)} data points")
    
    print("Creating BTC price chart...")
    html_content = create_btc_chart(timestamps, prices)
    
    if not html_content:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': 'Failed to create chart'})
        }
    
    print(f"Uploading to S3 bucket: {S3_BUCKET}")
    if not upload_to_s3(html_content, S3_BUCKET, object_name):
        return {
            'statusCode': 500,
            'body': json.dumps({'error': 'Failed to upload to S3'})
        }
    
    # Generate S3 URL
    s3_url = f"https://{S3_BUCKET}.s3.amazonaws.com/{object_name}"
    
    print(f"Successfully uploaded chart to: {s3_url}")
    
    # Return just the S3 URL as specified
    return {
        'statusCode': 200,
        'body': s3_url
    }