import sqlite3
# Instatiate the main database connection variables.
conn = sqlite3.connect("chronos.db")
crsr = conn.cursor()
