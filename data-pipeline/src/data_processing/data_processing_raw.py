"""
TUTORIAL: Data Processing Pipeline
Download data from S3, clean it, transform it, and upload results back to S3.
"""

import os
import boto3
import pandas as pd
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
import tempfile

def process_ecommerce_data(bucket_name=None):
    """Download, process, and upload e-commerce data"""
    
    st.write("Starting data processing...")
    
    # Load environment variables
    load_dotenv()
    if bucket_name is None:
        bucket_name = os.getenv('AWS_S3_BUCKET_NAME')
    region = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
    
    if not bucket_name:
        st.write("ERROR: AWS_S3_BUCKET_NAME not found in .env file!")
        return False
    
    st.write(f"Processing data from bucket: {bucket_name}")
    
    try:
        # Create S3 client
        s3 = boto3.client('s3',region_name=region)
        
        # Step 1: Download data from S3
        print("\nStep 1: Downloading data from S3...")
        datasets = download_data_from_s3(s3, bucket_name)
        
        # Step 2: Clean and transform data
        st.write("\nStep 2: Cleaning and transforming data...")
        processed_datasets = transform_data(datasets)
        
        # Step 3: Create business metrics
        st.write("\nStep 3: Creating business metrics...")
        business_metrics = create_business_metrics(processed_datasets)
        
        # Step 4: Upload processed data back to S3
        st.write("\nStep 4: Uploading processed data to S3...")
        upload_success = upload_processed_data(s3, bucket_name, processed_datasets, business_metrics)
        
        if upload_success:
            st.write("\nSUCCESS: Data processing pipeline completed!")
            return True
        else:
            st.write("\nERROR: Failed to upload processed data")
            return False
            
    except Exception as e:
        st.write(f"ERROR: Data processing failed: {e}")
        return False

if __name__ == "__main__":
    #TODO: Call process_ecommerce_data() and handle the results
    pass
