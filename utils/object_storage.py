from flask import current_app, request, jsonify
from oci.object_storage import ObjectStorageClient
from oci.config import from_file
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage
import uuid
from datetime import datetime, timezone
from io import BytesIO
from oci.object_storage import ObjectStorageClient


def upload_file():
    # Check if a file was uploaded
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400

    file = request.files['file']

    # Ensure the file is selected
    if file.filename == '':
        return jsonify({"error": "No file selected for uploading"}), 400

    # Check if the file type is allowed
    if not allowed_image_upload_file_type(file.filename):
        return jsonify({"error": "File type not allowed"}), 400

    try:
        # Secure the filename
        filename = secure_filename(file.filename)

        # Fetch object storage details from the configuration
        namespace = current_app.config.get('NAMESPACE')
        bucket_name = current_app.config.get('BUCKET_NAME')
        region = current_app.config.get('TENANCYHOMEREGION')

        # Validate the configuration
        if not (namespace and bucket_name and region):
            return jsonify({"error": "Object storage configuration is missing"}), 500

        # Create an object storage client
        object_storage_client = create_object_storage_client()

        # Upload the file to the object storage
        object_storage_client.put_object(namespace, bucket_name, filename, file.stream)

        # Construct the public URL
        image_url = f"https://objectstorage.{region}.oraclecloud.com/n/{namespace}/b/{bucket_name}/o/{filename}"

        return jsonify({"message": "File uploaded successfully", "filename": filename, "image_url": image_url}), 200

    except Exception as e:
        # Log the exception for debugging purposes
        current_app.logger.error(f"Error occurred during file upload: {e}")
        return jsonify({"error": "An error occurred while uploading the file"}), 500
    
def allowed_image_upload_file_type(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS'] # Extensions allowed for image upload to bucket

def process_uploaded_files(image_fields):
    """
    Process uploaded FileFields and upload to object storage.
    Returns a list of file info dicts on success, or dict with 'error' key on failure.
    """
    uploaded_files_info = []

    try:
        object_storage_client = create_object_storage_client()

        for field_name_str, field_value in image_fields:
            file_storage_obj = field_value.data

            if isinstance(file_storage_obj, FileStorage) and file_storage_obj.filename:
                raw_filename = file_storage_obj.filename.strip().replace(" ", "")
                filename = secure_filename(raw_filename)

                object_key = build_object_key(filename)

                image_url = (
                    f"https://objectstorage.{current_app.config['TENANCYHOMEREGION']}.oraclecloud.com/"
                    f"n/{current_app.config['NAMESPACE']}/b/{current_app.config['BUCKET_NAME']}/o/{object_key}"
                )

                mimetype = file_storage_obj.mimetype

                file_storage_obj.stream.seek(0, 2)
                file_size = file_storage_obj.stream.tell()
                file_storage_obj.stream.seek(0)

                # Ensure we have a valid readable stream
                file_stream = (
                    BytesIO(file_storage_obj.read())
                    if not hasattr(file_storage_obj.stream, 'read')
                    else file_storage_obj.stream
                )

                object_storage_client.put_object(
                    namespace_name=current_app.config['NAMESPACE'],
                    bucket_name=current_app.config['BUCKET_NAME'],
                    object_name=object_key,
                    put_object_body=file_stream
                )

                file_stream.seek(0)

                uploaded_files_info.append({
                    'field': field_name_str,
                    'filename': filename,
                    'mimetype': mimetype,
                    'size': file_size,
                    'object_key': object_key,
                    'file_stream': file_stream,
                    'image_url': image_url,
                })
        return uploaded_files_info

    except Exception as e:
        current_app.logger.exception("Error processing uploaded files")
        return {"error": f"There was a problem uploading the images to the cloud: {str(e)}"}
    

    
def create_object_storage_client():
    config = from_file(current_app.config['OCI_CONFIG_PATH'])
    return ObjectStorageClient(config)
    
def generate_item_slug(upload_date):
    """
    Generate a unique slug for the item.
    :param upload_date: The upload date and time.
    :return: A unique slug.
    """

    time_stamp_seperator = "0tstmp0"
    UUI_seperator = "0uid0"

    # Generate a unique prefix using UUID
    unique_prefix = uuid.uuid4().hex[:8]
    # Format the timestamp
    timestamp = upload_date.strftime('%Y%m%d%H%M%S')
    # Return the final slug
    return f"{time_stamp_seperator}{timestamp}{UUI_seperator}{unique_prefix}"

def build_object_key(image_field_data_filename):
    filename = secure_filename(image_field_data_filename)
    filename_separator = "0fname0"
    upload_date = datetime.now(timezone.utc)
    slug = generate_item_slug(upload_date)
    object_key = f"{slug}{filename_separator}{filename}"
    return object_key
