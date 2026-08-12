from pathlib import Path
import sqlite3
import time

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "user_behavior_clean.csv"
)
DATABASE_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "ecommerce.db"
)

TABLE_NAME = "user_behavior"
CHUNK_SIZE = 100_000


CREATE_TABLE_SQL = """
CREATE TABLE user_behavior (
    user_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    behavior_type TEXT NOT NULL,
    timestamp INTEGER NOT NULL,
    event_time TEXT NOT NULL,
    behavior_label TEXT NOT NULL,
    event_date TEXT NOT NULL,
    event_hour INTEGER NOT NULL,
    weekday_num INTEGER NOT NULL,
    weekday TEXT NOT NULL,
    is_weekend INTEGER NOT NULL
);
"""


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"找不到清洗数据：{INPUT_FILE}")

    start_time = time.time()

    # 删除旧数据库，确保每次运行结果一致
    if DATABASE_FILE.exists():
        DATABASE_FILE.unlink()

    connection = sqlite3.connect(DATABASE_FILE)

    try:
        connection.execute(CREATE_TABLE_SQL)

        total_rows = 0

        reader = pd.read_csv(
            INPUT_FILE,
            chunksize=CHUNK_SIZE,
            dtype={
                "user_id": "int64",
                "item_id": "int64",
                "category_id": "int64",
                "behavior_type": "string",
                "timestamp": "int64",
                "behavior_label": "string",
                "event_date": "string",
                "event_hour": "int64",
                "weekday_num": "int64",
                "weekday": "string",
            },
        )

        for chunk_number, chunk in enumerate(reader, start=1):
            # SQLite使用0和1保存布尔值
            chunk["is_weekend"] = (
                chunk["is_weekend"]
                .astype(str)
                .str.lower()
                .map({"true": 1, "false": 0})
                .astype("int64")
            )

            chunk.to_sql(
                TABLE_NAME,
                connection,
                if_exists="append",
                index=False,
            )

            total_rows += len(chunk)

            print(
                f"分块 {chunk_number} 导入完成，"
                f"累计 {total_rows:,} 行"
            )

        print("正在创建索引……")

        connection.executescript(
            """
            CREATE INDEX idx_behavior_user
            ON user_behavior(user_id);

            CREATE INDEX idx_behavior_type
            ON user_behavior(behavior_type);

            CREATE INDEX idx_behavior_date
            ON user_behavior(event_date);

            CREATE INDEX idx_behavior_user_time
            ON user_behavior(user_id, event_time);

            CREATE INDEX idx_behavior_category
            ON user_behavior(category_id);
            """
        )

        connection.commit()

        database_rows = connection.execute(
            "SELECT COUNT(*) FROM user_behavior"
        ).fetchone()[0]

        unique_users = connection.execute(
            """
            SELECT COUNT(DISTINCT user_id)
            FROM user_behavior
            """
        ).fetchone()[0]

        behavior_counts = connection.execute(
            """
            SELECT behavior_type, COUNT(*) AS record_count
            FROM user_behavior
            GROUP BY behavior_type
            ORDER BY record_count DESC
            """
        ).fetchall()

        elapsed = time.time() - start_time

        print("\n数据库创建成功")
        print(f"数据库位置：{DATABASE_FILE}")
        print(f"数据库记录数：{database_rows:,}")
        print(f"用户数：{unique_users:,}")
        print(f"耗时：{elapsed:.1f}秒")
        print("\n行为分布：")

        for behavior_type, count in behavior_counts:
            print(f"{behavior_type}: {count:,}")

        if database_rows != total_rows:
            raise ValueError(
                f"记录数不一致：读取{total_rows:,}行，"
                f"数据库中有{database_rows:,}行"
            )

    finally:
        connection.close()


if __name__ == "__main__":
    main()