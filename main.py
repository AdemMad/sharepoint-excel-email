
from src.sharepoint_handler import SharePointHandler
import pyodbc
import os
from src.send_email import send_email
from utils.config_loader import Config
from utils.logger import get_logger

# base path, logger
base_path = os.path.dirname(os.path. abspath(__file__))
config = Config(base_path)
logger = get_logger(__name__)

site_url = config.SITE_URL
folder_url = config.FOLDER_URL
archive_folder_url = config.ARCHIVE_FOLDER_URL

sender_name = config.SENDER_NAME
sender_email = config.SENDER_EMAIL
smtp_host = config.SMTP_HOST
smtp_port = config.SMTP_PORT

client_id = os.getenv('CLIENT_ID')
client_secret = os.getenv('CLIENT_SECRET')
connection_string = os.getenv('PROD_SQL_CONN_STR')

sf = SharePointHandler(site_url, client_id, client_secret, folder_url, archive_folder_url)


def main():
    logger.info("Reading file...")

    rows = sf.read_file()

    if rows:
        subject, name = sf.selected_file_name.replace('.xlsx', '')

    # Establish a connection to the database
    conn = pyodbc.connect(connection_string)

    # Create a cursor object
    cursor = conn.cursor()

    # Read SQL query
    with open(f'{base_path}\\query_template.sql') as f:
        query = f.read()

    sql_query = query.format(name=name)

    # Read HTML email template
    with open(f'{base_path}\\email_template.html') as f:
        html_template = f.read()

    if rows:
        for row in rows:
            email = row[0]
            if email and type(email) == str and (email.endswith('co.uk')):
                
                # Get unique link
                link = row[4] 
                html_content = html_template.format(link=link, email=email)
                send_email(sender_name, sender_email, email, subject, html_content, smtp_host, smtp_port)

        # Move to archive
        sf.archive_file()
 
if __name__ == "__main__":
    main()
