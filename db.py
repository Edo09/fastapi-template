import psycopg2.extras

conn = psycopg2.connect(
    dbname="objects",
    user="postgres",
    password="123qwe",
    host="localhost",
    port="5432"
)

cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
