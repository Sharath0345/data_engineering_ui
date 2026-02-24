import os
import boto3
import streamlit as st
from dotenv import load_dotenv

def test_aws_connection():

    load_dotenv()

    access_key = os.getenv("AWS_ACCESS_KEY_ID")
    secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    region = os.getenv("AWS_DEFAULT_REGION")
    bucket_name = os.getenv("AWS_S3_BUCKET_NAME")

    st.write("Testing AWS Connection")

    try:
        # Create S3 Client
        s3 = boto3.client(
            "s3",
            aws_access_key_id = access_key,
            aws_secret_access_key = secret_key,
            region_name=region
        )

        # List your buckets
        response =  s3.list_buckets()
        st.success("Connection Successful..listing buckets")
        
        for bucket in response['Buckets']:
            st.write(f'  {bucket["Name"]}')
        return True
    
    except Exception as e:
        st.error(f"Connection Failed: {e}")
        return False
    
if __name__ == "__main__":
    test_aws_connection()


     

