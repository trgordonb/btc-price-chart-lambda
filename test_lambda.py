#!/usr/bin/env python3
"""
Test Lambda function invocation and check logs.
"""
import boto3
import os
import json
import time

FUNCTION_NAME = 'btc-price-chart'
REGION = os.environ.get('AWS_REGION', 'us-east-1')

# Initialize boto3 with explicit credentials from environment variables
session = boto3.Session(
    aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
    region_name=REGION
)

lambda_client = session.client('lambda')
logs_client = session.client('logs')

def invoke_lambda():
    """Invoke the Lambda function."""
    print(f"Invoking Lambda function: {FUNCTION_NAME}...")
    try:
        response = lambda_client.invoke(
            FunctionName=FUNCTION_NAME,
            InvocationType='RequestResponse'
        )
        
        print(f"Status Code: {response['StatusCode']}")
        
        if 'FunctionError' in response:
            print(f"Function Error: {response['FunctionError']}")
        
        if 'Payload' in response:
            payload = response['Payload'].read().decode('utf-8')
            print(f"Response Payload: {payload}")
            return payload
        
        return None
        
    except Exception as e:
        print(f"Error invoking Lambda: {e}")
        return None

def get_recent_logs():
    """Get recent CloudWatch logs for the Lambda function."""
    log_group_name = f"/aws/lambda/{FUNCTION_NAME}"
    
    try:
        # List log streams
        streams = logs_client.describe_log_streams(
            logGroupName=log_group_name,
            orderBy='LastEventTime',
            descending=True,
            limit=5
        )
        
        if not streams.get('logStreams'):
            print("No log streams found")
            return
        
        print("\nRecent CloudWatch Logs:")
        print("=" * 60)
        
        for stream in streams['logStreams'][:2]:  # Get last 2 streams
            log_events = logs_client.get_log_events(
                logGroupName=log_group_name,
                logStreamName=stream['logStreamName'],
                startFromHead=False,
                limit=50
            )
            
            for event in log_events['events']:
                print(f"{event['timestamp']}: {event['message']}")
        
        print("=" * 60)
        
    except Exception as e:
        print(f"Error getting logs: {e}")

if __name__ == "__main__":
    # Invoke the function
    result = invoke_lambda()
    
    # Wait a bit for logs to be available
    time.sleep(5)
    
    # Get recent logs
    get_recent_logs()