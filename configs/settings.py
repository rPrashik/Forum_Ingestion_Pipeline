import os

# Elasticsearch
ELASTICSEARCH_HOST = os.getenv("ELASTICSEARCH_HOST", "http://localhost:9200")
INDEX_NAME = "forum_profiles"


# Login Credentials
USERNAME = os.getenv("FORUM_USERNAME") or os.getenv("USERNAME")
PASSWORD = os.getenv("FORUM_PASSWORD") or os.getenv("PASSWORD")


# Forum Configuration
BASE_URL = "https://raidforums.as"
PROFILE_URL = BASE_URL + "/member?action=profile&uid={uid}"
LOGIN_URL = BASE_URL + "/member.php?action=login"


# Crawling Configuration
START_UID = 1

END_UID = 714019

REQUEST_DELAY = 2        # seconds

MAX_RETRIES = 3

TIMEOUT = 20


# Elasticsearch (Alias for compatibility)
ES_HOST = ELASTICSEARCH_HOST


# Files
LOG_FOLDER = "logs"
DATA_FOLDER = "data"
CHECKPOINT_FILE = "data/checkpoint.json"


# User Agent
USER_AGENT = (
    "Mozilla/5.0 "
    "(Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 "
    "(KHTML, like Gecko) "
    "Chrome/138.0 Safari/537.36"
)