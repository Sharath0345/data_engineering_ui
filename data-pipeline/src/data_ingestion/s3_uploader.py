
import os
import boto3
import streamlit as st
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

# Reusable S3 client (created once per region)
_s3_client = None
_s3_client_region = None


def get_s3_client(region="us-east-1"):
    """Return a shared S3 client for the given region, creating it only when needed."""
    global _s3_client, _s3_client_region
    if _s3_client is not None and _s3_client_region == region:
        return _s3_client
    _s3_client = boto3.client("s3", region_name=region)
    _s3_client_region = region
    return _s3_client

def create_bucket(bucket_name, region):
   # Load environment variables
    load_dotenv()
    
    # Get AWS credentials from .env file
    # bucket_name = os.getenv('AWS_S3_BUCKET_NAME')
    region = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
    
    if not bucket_name:
        st.write("ERROR: AWS_S3_BUCKET_NAME not found in .env file!")
        return False
    
    st.write(f"Bucket: {bucket_name}")
    st.write(f"Region: {region}")
    
    try:
        # Create S3 client
        # s3 = boto3.client('s3', region_name=region)
        s3 = get_s3_client(region)
        
        # Create bucket if it doesn't exist
        try:
            s3.head_bucket(Bucket=bucket_name)
            st.write(f"Bucket '{bucket_name}' exists")
        except:
            st.write(f"Creating bucket '{bucket_name}'...")
            if region == 'us-east-1':
                s3.create_bucket(Bucket=bucket_name)
            else:
                s3.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': region}
                )
            st.write(f"Bucket created!")
            return True
    except Exception as e:
        st.write(f"ERROR: Failed to create bucket: {e}")
        return False

def list_s3_bucket():

    load_dotenv()
    access_key = os.getenv("AWS_ACCESS_KEY_ID")
    secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    region = os.getenv("AWS_DEFAULT_REGION")
   # bucket_name = os.getenv("AWS_S3_BUCKET_NAME")

    st.write("Listing S3 buckets")
    try:
        # Create S3 Client
        # s3 = boto3.client("s3",aws_access_key_id = access_key,aws_secret_access_key = secret_key,region_name=region)
        s3 = get_s3_client(region)

        # List your buckets
        response = s3.list_buckets()
        st.success("Connection Successful..listing buckets")
        
        buckets = response.get("Buckets", [])
        if not buckets:
            st.info("No buckets found.")
            return True
        df = pd.DataFrame([
            {"Bucket name": b["Name"], "Creation date": str(b.get("CreationDate", ""))}
            for b in buckets
        ])
        st.table(df)
        return True
    
    except Exception as e:
        st.error(f"Connection Failed: {e}")
        return False


def get_s3_bucket_names():
    """Return list of S3 bucket names, or empty list on failure."""
    load_dotenv()
    access_key = os.getenv("AWS_ACCESS_KEY_ID")
    secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    region = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
    if not access_key or not secret_key:
        return []
    try:
        #s3 = boto3.client("s3",aws_access_key_id=access_key,aws_secret_access_key=secret_key,region_name=region)
        s3 = get_s3_client(region)
        response = s3.list_buckets()
        return [b["Name"] for b in response.get("Buckets", [])]
    except Exception:
        return []


def upload_data_to_s3(bucket_name=None):
    """Upload data from data/raw/ to S3 bucket"""
    
    st.write("Starting data upload to S3...")
    
    # Load environment variables
    load_dotenv()
    if bucket_name is None:
        bucket_name = os.getenv('AWS_S3_BUCKET_NAME')
    region = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
    
    if not bucket_name:
        st.write("ERROR: No bucket selected and AWS_S3_BUCKET_NAME not set in .env!")
        return False
    
    try:
        # Create S3 client
        # s3 = boto3.client('s3', region_name=region)
        s3 = get_s3_client(region)
        
        # Find CSV files in data/raw/
        data_folder = Path("C:/technology/AI-copilot/cursor_demo/data_engineering_course_ai/data/raw")

        if not data_folder.exists():
            data_folder = Path("../../data/raw")

        if not data_folder.exists():
            st.write("ERROR: Data folder not found!")
            st.write("Make sure you have data/raw with CSV files")
            return False

        # Get list of CSV files
        csv_files = list(data_folder.glob("*.csv"))

        if not csv_files:
            st.write(f"ERROR: No CSV files found in {data_folder}")
            return False
        
        st.write(f"Found {len(csv_files)} files to upload ...")

        # Upload each file
        uploaded_count = 0
        for csv_file in csv_files:
            s3_key = f"raw-data/{csv_file.name}"
            st.write(f"Uploading {csv_file.name}...")

            try:
                s3.upload_file(str(csv_file), bucket_name, s3_key)
                st.write(f"SUCCESS: Uploaded to s3://{bucket_name}/{s3_key}")
                uploaded_count += 1

            except Exception as upload_error:
                st.write(f"ERROR: Failed to upload {csv_file.name}: {upload_error}")


        if uploaded_count == len(csv_files):
            st.write(f"\nSUCCESS: All {uploaded_count} files uploaded to your data lake!")
            return True
        else:
            st.write(f"\nPartial Success: {uploaded_count}/{len(csv_files)} files uploaded")
            return False

    except Exception as e:
        st.write(f"ERROR: Upload failed: {e}")
        st.write("Check your AWS credentials and bucket permissions")
        return False

        # Verification

def verify_upload(bucket_name=None):
    st.write("\nVerifying upload...")

    load_dotenv()
    if bucket_name is None:
        bucket_name = os.getenv('AWS_S3_BUCKET_NAME')
    region = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
    if not bucket_name:
        st.write("ERROR: No bucket specified for verification.")
        return False

    try:
        # Create S3 client
        #s3 = boto3.client('s3', region_name=region)
        s3 = get_s3_client(region)
        response = s3.list_objects_v2(Bucket = bucket_name, Prefix = "raw-data/")

        if "Contents" not in response:
            st.write("ERROR: No files found in bucket")
            return False

        files = response["Contents"]
        st.write(f"Found {len(files)} files in S3:")

        total_size_mb = 0

        for file in files:
            size_mb = file['Size'] / (1024*1024)
            total_size_mb +=size_mb
            st.write(f" {file['Key']} ({size_mb:.2f} MB)")

        st.write(f"Total data size: {total_size_mb: .2f} MB")
        st.write("Upload verification complete!")
        return True
    
    except Exception as e:
        st.write(f"Verification Failed: {e}")
        return False
     

if __name__ == "__main__":
    # Run upload
    success = create_bucket()
    
    # Verify if upload was successful
    #if success:
   #     verify_upload()
    
    #st.write("\nNext step: Data processing and transformation!")
