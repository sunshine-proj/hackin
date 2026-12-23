"""Settings of the ferry bookings while the new website is tested.

Made up for a Hackin lab. This copy is deliberately weak: do not reuse it.
"""

import os

DEBUG = True  # TODO: switch off before the website goes live.
RELEASE = "HACKIN{b67698315a12f383f9821962e6947169}"
EXPORT_TOKEN = "d44eedeba54aa240a1454917"
DB_HOST = os.environ["DB_HOST"]
DB_NAME = os.environ["DB_NAME"]
DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]
