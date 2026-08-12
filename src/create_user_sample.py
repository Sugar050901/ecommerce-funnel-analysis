from pathlib import Path
import time

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "UserBehavior.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "interim" / "UserBehavior_sample.csv"

COLUMN_NAMES = [
    "user_id",
    "item_id",
    "category_id",
    "behavior_type",
    "timestamp",
]

DTYPES = {
    "user_id": "int64",
    "item_id": "int64",
    "category_id": "int64",
    "behavior_type": "category",
    "timestamp": "int64",
}

CHUNK_SIZE = 1_000_000

# user_id除以200余0：预计保留约1/200的用户及其全部行为
SAMPLE_MODULUS = 200


def main():
    start_time = time.time()
    total_rows = 0
    sampled_rows = 0
    first_write = True

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"找不到原始数据：{INPUT_FILE}")

    if OUTPUT_FILE.exists():
        OUTPUT_FILE.unlink()

    reader = pd.read_csv(
        INPUT_FILE,
        header=None,
        names=COLUMN_NAMES,
        dtype=DTYPES,
        chunksize=CHUNK_SIZE,
    )

    for chunk_number, chunk in enumerate(reader, start=1):
        total_rows += len(chunk)

        # 按用户ID抽样，保证入选用户的行为记录全部保留
        sample = chunk[chunk["user_id"] % SAMPLE_MODULUS == 0]
        sampled_rows += len(sample)

        if not sample.empty:
            sample.to_csv(
                OUTPUT_FILE,
                mode="w" if first_write else "a",
                header=first_write,
                index=False,
            )
            first_write = False

        elapsed = time.time() - start_time
        print(
            f"分块 {chunk_number:>3} | "
            f"已扫描 {total_rows:>11,} 行 | "
            f"已保留 {sampled_rows:>9,} 行 | "
            f"耗时 {elapsed:>7.1f} 秒"
        )

    sample_rate = sampled_rows / total_rows if total_rows else 0

    print("\n抽样完成")
    print(f"原始记录：{total_rows:,}")
    print(f"样本记录：{sampled_rows:,}")
    print(f"抽样比例：{sample_rate:.4%}")
    print(f"输出文件：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()