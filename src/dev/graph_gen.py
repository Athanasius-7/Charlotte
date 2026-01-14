from sqlalchemy.engine import create_engine
import pandas as pd
from pandas.api.types import is_string_dtype
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder
from scipy.stats import linregress
DATABASE_NAME = ["ScrapedColleges", "TestArea"]
index = 1

SERVER = "WILBUR"
# Change index to 1 when testing output to a database.
DATABASE = DATABASE_NAME[index]
engine = create_engine('mssql+pyodbc://@' + SERVER + '/' + DATABASE +
                       '?trusted_connection=yes&driver=ODBC+Driver+17+for+SQL+Server')
label_encoder = LabelEncoder()


def graph_gen(table: str, dep: str, col1: str, col2: str) -> None:
    '''
    Function generates a matplot graph, returns None. 
    Parameters:
    table: str -> specifices the college to read data from.
    dep: str -> specifies which subject category to analyze.
    col1: str -> specifies the x-axis of the plot.
    col2: str -> specifies the y-axis of the plot.
    '''
    query = f'''
    WITH a as
    (SELECT ROW_NUMBER() OVER (PARTITION BY SECTION_NAME, TERM ORDER BY {col2} DESC) as rn,
    *
    FROM {table} WHERE SECTION_NAME LIKE '{dep}%')
    SELECT * from a WHERE rn = 1 and CAPACITY < 200  ORDER BY ENROLLMENTS DESC;
    '''
    # Generate new df.
    df = pd.read_sql(query, engine)

    # Sort columns in ascending order.
    if is_string_dtype(df[col1]):
        # Converting to datetime objects 
        df[col1] = pd.to_datetime(df[col1], format="%I:%M %p", errors="coerce")
        df.dropna(subset=[col1, col2], inplace=True)  # Drop rows where time or enrollments are missing
        df['x_val'] = df[col1].dt.hour + df[col1].dt.minute / 60
        x = df['x_val']
    else:
        df.dropna(subset=[col1, col2], inplace=True)
        x = df[col1]

    df.sort_values(by=x.name, inplace=True)
    df.dropna(inplace=True)
    y = df[col2]

    # Plot
    plt.scatter(x, y)

    # Regression line
    stats = linregress(x, y)
    m = stats.slope
    b = stats.intercept
    plt.plot(x, m * x + b, color='red')

    # Labels and title
    plt.xlabel(col1)
    plt.ylabel(col2)
    plt.title(f"{col2} vs {col1} for {dep}")
    plt.show()
    return None

graph_gen("harttest", "MAT", "M1_CLASSTIMESTART", "ENROLLMENTS")