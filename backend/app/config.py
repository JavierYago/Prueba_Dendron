import os

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/fincas",
)
CATASTRO_WFS_URL = os.environ.get(
    "CATASTRO_WFS_URL",
    "http://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx",
)