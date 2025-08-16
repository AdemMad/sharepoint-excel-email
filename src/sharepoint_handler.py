from office365.sharepoint.client_context import ClientContext
from office365.runtime.auth.client_credential import ClientCredential
import pandas as pd
from io import BytesIO
from office365.runtime.client_request_exception import ClientRequestException


class SharePointHandler:
    def __init__(self, site_url, client_id, client_secret, folder_url, archive_folder_url):
        """
        Example values:

        site_url="https://yourtenant.sharepoint.com/sites/yoursite",
        client_id="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        client_secret="xxxxxxx",
        folder_url="/sites/yoursite/Shared Documents/YourFolder",
        archive_folder_url="/sites/yoursite/Shared Documents/YourFolder/Archive"
        """

        self.site_url = site_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.folder_url = folder_url
        self.archive_folder_url = archive_folder_url

        self.selected_file_name = None
        self.selected_file = None
        self.selected_file_server_relative_url = None

        self.ctx = ClientContext(self.site_url).with_credentials(
            ClientCredential(self.client_id, self.client_secret)
        )

    def read_file(self):
        """
        - Lists files in folder_url
        - Picks the first .xlsx file
        - Reads it into a list of rows (list[list])
        - Keeps a reference to the file so archive_file() can move it
        """
        row_list = []

        # Load folder & files
        folder = self.ctx.web.get_folder_by_server_relative_url(self.folder_url)
        files = folder.files
        self.ctx.load(files)
        self.ctx.execute_query()

        print("Files in SharePoint folder:")
        for f in files:
            print(f.properties["Name"])

        # Filter .xlsx
        excel_files = [f for f in files if f.properties["Name"].endswith(".xlsx")]
        if not excel_files:
            print("No Excel files found in the folder.")
            return None

        # Take first one (keep same behaviour as your original code)
        self.selected_file = excel_files[0]
        self.selected_file_name = self.selected_file.properties["Name"]
        self.selected_file_server_relative_url = self.selected_file.properties["ServerRelativeUrl"]
        print(f"Selected file: {self.selected_file_name}")

        # Download as binary stream
        file_obj = self.ctx.web.get_file_by_server_relative_url(self.selected_file_server_relative_url)
        file_content = file_obj.open_binary_stream().execute_query()

        # Read with pandas
        df = pd.read_excel(BytesIO(file_content.value), engine="openpyxl")

        # Convert to list of lists (like your original)
        for _, row in df.iterrows():
            row_list.append(row.tolist())

        return row_list

    def _ensure_folder_exists(self, folder_url: str):
        """
        Ensures the target folder exists (creates it if missing).
        Works relative to the current site's serverRelativeUrl.
        """
        folder_url = folder_url.rstrip("/")

        # ✅ Fix: Properly load ServerRelativeUrl
        self.ctx.load(self.ctx.web, ["ServerRelativeUrl"])
        self.ctx.execute_query()
        base = self.ctx.web.properties["ServerRelativeUrl"]  # e.g. "/sites/department-tah"

        if not folder_url.startswith(base):
            raise ValueError(f"archive_folder_url must start with site's serverRelativeUrl ({base})")

        # Proceed as before
        remaining = folder_url[len(base):].strip("/")
        parts = remaining.split("/") if remaining else []
        current = base

        for p in parts:
            current = f"{current}/{p}"
            try:
                folder = self.ctx.web.get_folder_by_server_relative_url(current)
                self.ctx.load(folder)
                self.ctx.execute_query()
            except ClientRequestException as ex:
                if ex.response and ex.response.status_code == 404:
                    parent = current.rsplit("/", 1)[0]
                    parent_folder = self.ctx.web.get_folder_by_server_relative_url(parent)
                    parent_folder.folders.add(p).execute_query()
                else:
                    raise



    def archive_file(self):
        """
        Copies the selected file into the Archive folder (not into a subfolder),
        then deletes the original file.
        """
        if not self.selected_file_name or not self.selected_file_server_relative_url:
            print("❌ No file to archive. Ensure 'read_file' is called first.")
            return

        # ✅ Define the full path INCLUDING filename (no folder ambiguity)
        dest_file_url = f"{self.archive_folder_url.rstrip('/')}/{self.selected_file_name}"

        print(f"📁 Moving file to: {dest_file_url}")

        # Get file reference
        file_obj = self.ctx.web.get_file_by_server_relative_url(self.selected_file_server_relative_url)

        # ✅ Move (copy then delete) — this prevents folder creation
        file_obj.copyto(dest_file_url, overwrite=True)
        self.ctx.execute_query()

        file_obj.delete_object()
        self.ctx.execute_query()

        print(f"✅ File moved to Archive without creating folder: {dest_file_url}")
