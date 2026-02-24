# app.py (conceptual structure)
import sys
import streamlit as st
import os
import sys
from pathlib import Path

# Add data-pipeline to path so "tests" and "src" resolve
_data_pipeline_dir = Path(__file__).resolve().parent
if str(_data_pipeline_dir) not in sys.path:
    sys.path.insert(0, str(_data_pipeline_dir))
    
# Add src to path so you can import existing modules
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

def main():
    st.set_page_config(page_title="Data Pipeline", layout="wide")
    st.title("Data Pipeline")

    task = st.sidebar.radio(
        "Task",
        ["List S3 buckets","Create S3 bucket", "Data ingestion", "Data processing", "Orchestration (Prefect)"]
    )

    if task == "List S3 buckets":
        if st.button("List S3 bucket"):
            from data_ingestion.s3_uploader import list_s3_bucket
            success = list_s3_bucket()
            if success:
                st.success("Bucket listed!")
            else:
                st.error("Bucket listing failed")
                
    elif task == "Create S3 bucket":
        # bucket = st.text_input("Bucket name", value=os.getenv("AWS_S3_BUCKET_NAME", ""))
        region = st.text_input("Region", value=os.getenv("AWS_DEFAULT_REGION", "us-east-1"))
        # Create a single-line text input box
        bucket = st.text_input("Enter bucket name", "")
        if st.button("Create bucket"):
            # Call your bucket-creation logic (refactored from s3_uploader)
            from data_ingestion.s3_uploader import create_bucket
            success = create_bucket(bucket, region)
            if success:
                st.success("Bucket created!")
            else:
                st.error("Bucket creation failed")

    elif task == "Data ingestion":
        from data_ingestion.s3_uploader import get_s3_bucket_names, upload_data_to_s3, verify_upload
        bucket_names = get_s3_bucket_names()
        if not bucket_names:
            st.warning("No buckets found or AWS credentials not configured. Check .env and connection.")
        else:
            selected_bucket = st.selectbox(
                "Choose S3 bucket to upload data to",
                options=bucket_names,
                index=0,
                key="data_ingestion_bucket"
            )
            st.caption(f"Selected: **{selected_bucket}**")

        if st.button("Upload raw data to S3"):
            if not bucket_names:
                st.error("Select a bucket first (list buckets above).")
            else:
                with st.spinner("Uploading..."):
                    success = upload_data_to_s3(bucket_name=selected_bucket)
                    if success:
                        verify_upload(bucket_name=selected_bucket)
                    if success:
                        st.success("Upload complete!")
                    else:
                        st.error("Upload failed")

    elif task == "Data processing":
        from data_ingestion.s3_uploader import get_s3_bucket_names, upload_data_to_s3, verify_upload
        bucket_names = get_s3_bucket_names()
        if not bucket_names:
            st.warning("No buckets found or AWS credentials not configured. Check .env and connection.")
        else:
            selected_bucket = st.selectbox(
                "Choose S3 bucket to upload data to",
                options=bucket_names,
                index=0,
                key="data_ingestion_bucket"
            )
            st.caption(f"Selected: **{selected_bucket}**")

        if st.button("Run processing"):
            with st.spinner("Processing..."):
                from data_processing.data_processing import process_ecommerce_data
                success = process_ecommerce_data(bucket_name=selected_bucket)
                if success:
                   st.success("Processing complete!")
                else:
                   st.error("Processing failed")

    elif task == "Orchestration (Prefect)":
        from data_ingestion.s3_uploader import get_s3_bucket_names
        bucket_names = get_s3_bucket_names()
        if not bucket_names:
            st.warning("No buckets found or AWS credentials not configured. Check .env and connection.")
        else:
            selected_bucket = st.selectbox(
                "Choose S3 bucket for the pipeline",
                options=bucket_names,
                index=0,
                key="orchestration_bucket",
            )
            st.caption(f"Selected: **{selected_bucket}**")
        if st.button("Run Prefect flow"):
            if not bucket_names:
                st.error("Select a bucket first.")
            else:
                with st.spinner("Running Prefect pipeline..."):
                    from orchestration.prefect_flows import process_ecommerce_data as prefect_process
                    success = prefect_process(bucket_name=selected_bucket)
                    if success:
                        st.success("Prefect pipeline complete!")
                    else:
                        st.error("Prefect pipeline failed")

if __name__ == "__main__":
    main()