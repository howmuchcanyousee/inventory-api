import os

import dj_database_url

from config.settings import *  # noqa: F403

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if TEST_DATABASE_URL:
    DATABASES["default"] = dj_database_url.parse(  # noqa: F405
        TEST_DATABASE_URL,
        conn_max_age=0,
        conn_health_checks=False,
    )
