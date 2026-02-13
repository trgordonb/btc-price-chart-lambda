#!/usr/bin/env python3
"""Create Lambda deployment package zip file."""
import zipfile
import os

def create_lambda_zip(zip_name, source_file, package_dir):
    """Create a zip file with Lambda function and dependencies."""
    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add the Lambda function
        zipf.write(source_file, 'lambda_function.py')
        print(f"Added: lambda_function.py")
        
        # Add the package directory contents to the root
        for root, dirs, files in os.walk(package_dir):
            for file in files:
                file_path = os.path.join(root, file)
                # Calculate the archive name (relative to package dir, but without the package prefix)
                rel_path = os.path.relpath(file_path, package_dir)
                arcname = rel_path
                zipf.write(file_path, arcname)
                print(f"Added: {arcname}")
    
    print(f"\nZip file created: {zip_name}")
    
    # Check the size
    size_mb = os.path.getsize(zip_name) / (1024 * 1024)
    print(f"Zip file size: {size_mb:.2f} MB")

if __name__ == "__main__":
    create_lambda_zip(
        'btc_lambda.zip',
        'lambda_function.py',
        'package'
    )