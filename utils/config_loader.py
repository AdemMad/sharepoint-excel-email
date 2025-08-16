import os
import yaml
from dotenv import load_dotenv

load_dotenv()
ENV = os.getenv("ENV", "prod")

class Config:
    def __init__(self, base_path) -> None:
        self.base_path = base_path
        self._load_and_set_config()

    def _load_config(self):
        config_path = os.path.join(self.base_path, "config", "config.yaml")
        with open(config_path, "r") as f:
            full_config = yaml.safe_load(f)
        return full_config[ENV]

    def _load_and_set_config(self):
        config = self._load_config()

        self.SITE_URL = config.get('site_url')
        self.FOLDER_URL = config.get('folder_url')
        self.ARCHIVE_FOLDER_URL = config.get('archive_folder_url')

        self.SENDER_NAME = config.get('sender_name')
        self.SENDER_EMAIL = config.get('sender_email')
        self.SMTP_HOST = config.get('smtp_host')
        self.SMTP_PORT = config.get('smtp_port')

    @staticmethod
    def get_env_variable(key):
        return os.getenv(key)
