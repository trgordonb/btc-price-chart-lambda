#!/usr/bin/env python3
"""
Deploy Lambda function to AWS using boto3.
"""
import boto3
import os
import json
from datetime import datetime

# Configuration
LAMBDA_ZIP_FILE = 'btc_lambda.zip'
S3_BUCKET = 'n8nquickstart2026'
FUNCTION_NAME = 'btc-price-chart'
ROLE_ARN = os.environ.get('AWS_EXECUTION_ROLE_ARN', 'arn:aws:iam::141122764470:role/LambdaDemoRole')
REGION = os.environ.get('AWS_REGION', 'us-east-1')

# Initialize boto3 with explicit credentials from environment variables
session = boto3.Session(
    aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
    region_name=REGION
)

s3_client = session.client('s3')
lambda_client = session.client('lambda')

def upload_to_s3(s3_client, zip_file, bucket, key):
    """Upload the Lambda deployment package to S3."""
    print(f"Uploading {zip_file} to S3 bucket {bucket}...")
    try:
        s3_client.upload_file(zip_file, bucket, key)
        print(f"Successfully uploaded {zip_file} to s3://{bucket}/{key}")
        return True
    except Exception as e:
        print(f"Error uploading to S3: {e}")
        return False

def create_lambda_function(lambda_client, function_name, role_arn, s3_bucket, s3_key, region):
    """Create the Lambda function."""
    print(f"Creating Lambda function: {function_name}...")
    
    try:
        # Check if function already exists
        try:
            response = lambda_client.get_function(FunctionName=function_name)
            print(f"Function {function_name} already exists. Updating code instead...")
            
            # Update existing function
            with open(LAMBDA_ZIP_FILE, 'rb') as f:
                zip_content = f.read()
            
            lambda_client.update_function_code(
                FunctionName=function_name,
                ZipFile=zip_content
            )
            print(f"Updated function code for {function_name}")
            return True
        except lambda_client.exceptions.ResourceNotFoundException:
            pass
        
        # Create new function
        response = lambda_client.create_function(
            FunctionName=function_name,
            Runtime='python3.12',
            Role=role_arn,
            Handler='lambda_function.lambda_handler',
            Code={
                'S3Bucket': s3_bucket,
                'S3Key': s3_key
            },
            Timeout=30,
            MemorySize=1024,
            Publish=True
        )
        
        print(f"Successfully created Lambda function: {function_name}")
        print(f"Function ARN: {response['FunctionArn']}")
        return True
        
    except Exception as e:
        print(f"Error creating Lambda function: {e}")
        return False

def create_function_url(lambda_client, function_name, region):
    """Create a function URL for the Lambda function."""
    print(f"Creating function URL for {function_name}...")
    
    try:
        # Check if URL config already exists
        try:
            response = lambda_client.get_function_url_config(FunctionName=function_name)
            print(f"Function URL already exists: {response['FunctionUrl']}")
            return response['FunctionUrl']
        except lambda_client.exceptions.ResourceNotFoundException:
            pass
        
        # Create new function URL
        response = lambda_client.create_function_url_config(
            FunctionName=function_name,
            AuthType='NONE'
        )
        
        function_url = response['FunctionUrl']
        print(f"Successfully created function URL: {function_url}")
        
        # Add permission for public invocation
        try:
            lambda_client.add_permission(
                FunctionName=function_name,
                StatementId='FunctionURLAllowPublicAccess',
                Action='lambda:InvokeFunctionUrl',
                Principal='*',
                FunctionUrlAuthType='NONE'
            )
            print("Added permission for public invocation")
        except lambda_client.exceptions.ResourceConflictException:
            print("Permission already exists")
        
        return function_url
        
    except Exception as e:
        print(f"Error creating function URL: {e}")
        return None

def main():
    """Main deployment function."""
    print("=" * 60)
    print("AWS Lambda Deployment Script")
    print("=" * 60)
    
    # Upload zip file to S3
    s3_key = f"lambda-uploads/{FUNCTION_NAME}/{datetime.now().strftime('%Y%m%d_%H%M%S')}/{LAMBDA_ZIP_FILE}"
    if not upload_to_s3(s3_client, LAMBDA_ZIP_FILE, S3_BUCKET, s3_key):
        return
    
    # Create Lambda function
    if not create_lambda_function(lambda_client, FUNCTION_NAME, ROLE_ARN, S3_BUCKET, s3_key, REGION):
        return
    
    # Create function URL
    function_url = create_function_url(lambda_client, FUNCTION_NAME, REGION)
    
    if function_url:
        print("\n" + "=" * 60)
        print("Deployment Complete!")
        print("=" * 60)
        print(f"Function Name: {FUNCTION_NAME}")
        print(f"Function URL: {function_url}")
        print("\nYou can invoke the function by visiting the URL above.")
    else:
        print("\nDeployment failed: Could not create function URL")

if __name__ == "__main__":
    main()