
from sqlalchemy import text
from database import engine


def get_database_schema():

    schema = []

    with engine.connect() as connection:

        tables = connection.execute(
            text("SHOW FULL TABLES")
        ).fetchall()

        for table in tables:

            table_name = table[0]
            table_type = table[1]

            schema.append(
                f"\nTable/View: {table_name}"
            )

            schema.append(
                f"Type: {table_type}"
            )

            columns = connection.execute(
                text(f"DESCRIBE `{table_name}`")
            ).fetchall()

            for column in columns:

                column_name = column[0]
                data_type = column[1]
                key = column[3]

                schema.append(
                    f"{column_name} | {data_type} | Key: {key}"
                )

    return "\n".join(schema)


if __name__ == "__main__":

    print(get_database_schema())
