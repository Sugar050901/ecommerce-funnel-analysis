from pathlib import Path
import sqlite3

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_FILE = (
    PROJECT_ROOT / "data" / "processed" / "ecommerce.db"
)
SQL_DIR = PROJECT_ROOT / "sql"
REPORT_DIR = PROJECT_ROOT / "reports"
OUTPUT_DIR = PROJECT_ROOT / "dashboard"

OUTPUT_DIR.mkdir(exist_ok=True)


def run_sql_file(connection, filename):
    query = (SQL_DIR / filename).read_text(
        encoding="utf-8"
    )
    return pd.read_sql_query(query, connection)


def save_csv(dataframe, filename):
    output_file = OUTPUT_DIR / filename

    dataframe.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig",
    )

    print(
        f"{filename}: "
        f"{len(dataframe):,}行"
    )


def main():
    connection = sqlite3.connect(DATABASE_FILE)

    try:
        overview = run_sql_file(
            connection,
            "01_overview_metrics.sql",
        )

        funnel = run_sql_file(
            connection,
            "03_user_funnel.sql",
        )

        daily = run_sql_file(
            connection,
            "04_daily_trends.sql",
        )

        hourly = run_sql_file(
            connection,
            "05_hourly_trends.sql",
        )

        categories = run_sql_file(
            connection,
            "06_category_funnel.sql",
        )

        buyers = run_sql_file(
            connection,
            "08_repurchase_analysis.sql",
        )

    finally:
        connection.close()

    segments = pd.read_csv(
        REPORT_DIR / "user_segment_summary.csv",
        encoding="utf-8-sig",
    )

    overview_row = overview.iloc[0]
    funnel_row = funnel.iloc[0]

    # KPI卡片数据
    multi_day_buyers = (
        buyers["purchase_days"] >= 2
    ).sum()

    cross_day_repurchase_rate = (
        multi_day_buyers / len(buyers) * 100
    )

    kpi_summary = pd.DataFrame([
        {
            "metric_order": 1,
            "metric": "总用户数",
            "value": overview_row["total_users"],
            "unit": "人",
            "definition": "观察期内发生任意行为的去重用户数",
        },
        {
            "metric_order": 2,
            "metric": "总事件数",
            "value": overview_row["total_events"],
            "unit": "次",
            "definition": "观察期内全部用户行为事件数",
        },
        {
            "metric_order": 3,
            "metric": "购买用户数",
            "value": overview_row["purchasing_users"],
            "unit": "人",
            "definition": "观察期内至少发生一次购买行为的用户数",
        },
        {
            "metric_order": 4,
            "metric": "严格漏斗转化率",
            "value": funnel_row["overall_conversion_rate"],
            "unit": "%",
            "definition": "依次完成浏览、收藏或加购、购买的用户占浏览用户比例",
        },
        {
            "metric_order": 5,
            "metric": "跨日复购率",
            "value": cross_day_repurchase_rate,
            "unit": "%",
            "definition": "在至少两个不同日期发生购买的用户占购买用户比例",
        },
        {
            "metric_order": 6,
            "metric": "人均浏览事件",
            "value": overview_row["pv_per_user"],
            "unit": "次/人",
            "definition": "浏览事件数除以全部用户数",
        },
    ])

    # 漏斗数据
    funnel_data = pd.DataFrame([
        {
            "stage_order": 1,
            "stage": "浏览",
            "users": funnel_row["view_users"],
            "overall_stage_rate": 100.0,
            "previous_stage_rate": 100.0,
        },
        {
            "stage_order": 2,
            "stage": "收藏/加购",
            "users": funnel_row["intent_users"],
            "overall_stage_rate":
                funnel_row["view_to_intent_rate"],
            "previous_stage_rate":
                funnel_row["view_to_intent_rate"],
        },
        {
            "stage_order": 3,
            "stage": "购买",
            "users": funnel_row["purchase_users"],
            "overall_stage_rate":
                funnel_row["overall_conversion_rate"],
            "previous_stage_rate":
                funnel_row["intent_to_purchase_rate"],
        },
    ])

    # 只保留至少100名浏览用户的类目
    category_dashboard = (
        categories[
            categories["view_users"] >= 100
        ]
        .copy()
        .sort_values(
            [
                "purchase_users",
                "overall_conversion_rate",
            ],
            ascending=False,
        )
    )

    # 复购指标
    repurchase_summary = pd.DataFrame([
        {
            "metric": "购买用户数",
            "users": len(buyers),
            "rate": 100.0,
        },
        {
            "metric": "至少2次购买事件",
            "users": int(
                (buyers["buy_events"] >= 2).sum()
            ),
            "rate": (
                (buyers["buy_events"] >= 2).mean()
                * 100
            ),
        },
        {
            "metric": "跨日复购用户",
            "users": int(multi_day_buyers),
            "rate": cross_day_repurchase_rate,
        },
    ])

    # 数据口径和限制
    data_notes = pd.DataFrame([
        {
            "item": "数据期间",
            "value": "2017-11-25至2017-12-03",
        },
        {
            "item": "时区",
            "value": "Asia/Shanghai",
        },
        {
            "item": "样本方式",
            "value": "按user_id取模抽样，保留入选用户完整行为",
        },
        {
            "item": "类目筛选",
            "value": "类目转化分析仅保留至少100名浏览用户的类目",
        },
        {
            "item": "留存限制",
            "value": "首次观察不等于注册，不将D7观察回访率作为核心KPI",
        },
    ])

    # 一致性检查
    assert int(overview_row["total_events"]) == 498870
    assert int(overview_row["total_users"]) == 4931
    assert int(overview_row["purchasing_users"]) == 3347

    assert int(funnel_data.iloc[0]["users"]) >= int(
        funnel_data.iloc[1]["users"]
    )
    assert int(funnel_data.iloc[1]["users"]) >= int(
        funnel_data.iloc[2]["users"]
    )

    assert int(segments["users"].sum()) == 4931
    assert len(buyers) == 3347
    assert int(buyers["buy_events"].sum()) == 9989
    assert category_dashboard["view_users"].min() >= 100

    print("全部指标一致性检查通过\n")

    save_csv(kpi_summary, "kpi_summary.csv")
    save_csv(funnel_data, "funnel.csv")
    save_csv(daily, "daily_trends.csv")
    save_csv(hourly, "hourly_trends.csv")
    save_csv(
        category_dashboard,
        "category_funnel.csv",
    )
    save_csv(segments, "user_segments.csv")
    save_csv(
        repurchase_summary,
        "repurchase_summary.csv",
    )
    save_csv(data_notes, "data_notes.csv")

    print("\nPower BI数据导出完成")


if __name__ == "__main__":
    main()