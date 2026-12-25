#pip install python-decouple
""" from decouple import config as decouple_config

DATABASE_URL = decouple_config("DATABASE_URL", default="")
DB_TIMEZONE = decouple_config("DB_TIMEZONE", default="UTC")
 """
 # modifs for render 
 
from decouple import config as decouple_config

DATABASE_URL = decouple_config("DATABASE_URL", default="")

if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://",
        "postgresql+psycopg://",
        1
    )
elif DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql+psycopg://",
        1
    )

DB_TIMEZONE = decouple_config("DB_TIMEZONE", default="UTC")
