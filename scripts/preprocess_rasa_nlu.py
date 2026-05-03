from __future__ import annotations

import re
from collections import OrderedDict
from pathlib import Path
from typing import Iterable

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

CUSTOMER_SUPPORT_CSV = PROJECT_ROOT / "data/raw/customer_support_tickets.csv"
CUSTOMER_SUPPORT_MAPPING_CSV = (
    PROJECT_ROOT / "data/processed/customer_support_intent_mapping.csv"
)
BI_CHATBOT_CSV = PROJECT_ROOT / "data/raw/bi_chatbot_interactions.csv"
BI_CHATBOT_MAPPING_CSV = PROJECT_ROOT / "data/processed/bi_chatbot_intent_mapping.csv"
NLU_OUTPUT = PROJECT_ROOT / "chatbot/data/nlu.yml"
SUMMARY_OUTPUT = PROJECT_ROOT / "data/processed/nlu_generation_summary.txt"

CUSTOMER_TEXT_CANDIDATES = [
    "Ticket Description",
    "description",
    "Description",
    "Issue Description",
    "initial_message",
    "message",
    "subject",
    "Ticket Subject",
]
CUSTOMER_CATEGORY_CANDIDATES = [
    "Ticket Type",
    "category",
    "Category",
    "issue_type",
    "Issue Type",
    "type",
]
BI_QUERY_CANDIDATES = [
    "user_query",
    "query",
    "question",
    "message",
    "prompt",
    "request",
]

LIVE_INTENTS = ["refund_request", "ticket_creation", "kpi_report_request"]
CUSTOMER_SUPPORT_INTENTS = {"refund_request", "ticket_creation"}
MAX_DATASET_EXAMPLES_PER_INTENT = 50
MIN_EXAMPLES_PER_INTENT = 15

MANUAL_EXAMPLES = {
    "refund_request": [
        "Tôi muốn hoàn tiền đơn hàng [ORD-001](order_id)",
        "Tôi cần refund đơn [ORD-002](order_id)",
        "Đơn hàng [ORD-003](order_id) bị lỗi, tôi muốn hoàn tiền",
        "Vui lòng xử lý hoàn tiền cho đơn [ORD-004](order_id)",
        "Tôi muốn yêu cầu refund cho đơn hàng [ORD-005](order_id)",
        "Đơn [ORD-006](order_id) giao sai sản phẩm nên tôi cần hoàn tiền",
        "Hàng trong đơn [ORD-007](order_id) bị hỏng, hãy tạo yêu cầu refund",
        "Tôi cần hệ thống RPA xử lý hoàn tiền đơn [ORD-008](order_id)",
        "Nhờ chatbot tạo job hoàn tiền cho đơn hàng [ORD-009](order_id)",
        "Tôi muốn trả hàng và nhận lại tiền cho đơn [ORD-010](order_id)",
        "Đơn hàng [ORD-011](order_id) giao trễ quá lâu, tôi muốn refund",
        "Tạo yêu cầu hoàn tiền tự động cho đơn [ORD-012](order_id)",
        "Khách hàng yêu cầu hoàn tiền cho mã đơn [ORD-013](order_id)",
        "Tôi muốn kiểm tra trạng thái refund của đơn [ORD-014](order_id)",
        "Sản phẩm của đơn [ORD-015](order_id) không dùng được nên tôi cần hoàn tiền",
    ],
    "ticket_creation": [
        "Máy tính của tôi không kết nối được mạng",
        "Tôi cần tạo ticket hỗ trợ IT",
        "Hệ thống bị lỗi, cần hỗ trợ gấp",
        "Tôi không đăng nhập được tài khoản công ty",
        "Phần mềm nội bộ bị treo, cần đội IT kiểm tra",
        "Vui lòng tạo ticket cho lỗi mạng văn phòng",
        "Tôi cần báo sự cố máy in không hoạt động",
        "Tạo phiếu hỗ trợ vì ứng dụng ERP không mở được",
        "Laptop của tôi chạy rất chậm, cần hỗ trợ kỹ thuật",
        "Tôi muốn gửi yêu cầu IT xử lý lỗi email",
        "Hệ thống automation gateway không phản hồi, hãy tạo ticket",
        "Nhờ chatbot tạo ticket khẩn cấp cho lỗi đăng nhập",
        "Tôi cần hỗ trợ đặt lại mật khẩu tài khoản",
        "Ứng dụng báo lỗi khi tôi gửi yêu cầu automation",
        "Vui lòng mở ticket cho sự cố không truy cập được dashboard",
    ],
    "kpi_report_request": [
        "Cho tôi xem báo cáo KPI tuần này",
        "Tạo báo cáo hiệu suất tháng này",
        "Tôi muốn xem tỷ lệ xử lý thành công",
        "Hiển thị automation rate hôm nay",
        "Tạo báo cáo SLA breach trong tuần này",
        "Cho tôi xem average cycle time",
        "Cho tôi xem KPI của các workflow hôm nay",
        "Tạo báo cáo số lượng job RPA đã chạy trong tuần",
        "Tôi cần dashboard KPI cho quy trình tự động hóa",
        "Hiển thị báo cáo hiệu suất xử lý yêu cầu refund",
        "Cho tôi xem tỷ lệ ticket xử lý thành công",
        "Tạo báo cáo KPI vận hành cho tháng này",
        "Tôi muốn biết số job automation bị lỗi",
        "Xem thống kê workflow logs trong hệ thống",
        "Cho tôi báo cáo kết quả xử lý tự động quý này",
        "Tạo báo cáo hiệu suất RPA theo phòng ban",
        "Tôi cần xem xu hướng xử lý ticket trong tuần",
        "Cho tôi biết thời gian xử lý trung bình của các workflow",
    ],
}


def detect_column(columns: Iterable[str], candidates: list[str], label: str) -> str:
    columns = list(columns)
    for candidate in candidates:
        if candidate in columns:
            return candidate

    normalized = {column.lower().strip(): column for column in columns}
    for candidate in candidates:
        matched = normalized.get(candidate.lower().strip())
        if matched:
            return matched

    raise ValueError(f"Could not detect {label}. Available columns: {columns}")


def clean_text(value: object) -> str:
    if pd.isna(value):
        return ""

    text = str(value)
    text = text.replace("\r", " ").replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    text = text.lstrip("- ").strip()
    return text


def has_min_words(text: str, minimum: int = 4) -> bool:
    return len(text.split()) >= minimum


def dedupe_keep_order(examples: Iterable[str]) -> list[str]:
    unique = OrderedDict()
    for example in examples:
        if example:
            unique.setdefault(example, None)
    return list(unique)


def load_customer_support_examples() -> tuple[dict[str, list[str]], dict[str, object]]:
    df = pd.read_csv(CUSTOMER_SUPPORT_CSV)
    mapping_df = pd.read_csv(CUSTOMER_SUPPORT_MAPPING_CSV)

    text_column = detect_column(
        df.columns, CUSTOMER_TEXT_CANDIDATES, "customer support text column"
    )
    category_column = detect_column(
        df.columns, CUSTOMER_CATEGORY_CANDIDATES, "customer support category column"
    )

    category_to_intent = dict(
        zip(mapping_df["original_category"], mapping_df["rasa_intent"])
    )

    examples_by_intent = {intent: [] for intent in CUSTOMER_SUPPORT_INTENTS}
    for _, row in df.iterrows():
        category = row.get(category_column)
        intent = category_to_intent.get(category)
        if intent not in CUSTOMER_SUPPORT_INTENTS:
            continue

        text = clean_text(row.get(text_column))
        if has_min_words(text):
            examples_by_intent[intent].append(text)

    for intent in examples_by_intent:
        examples_by_intent[intent] = dedupe_keep_order(examples_by_intent[intent])[
            :MAX_DATASET_EXAMPLES_PER_INTENT
        ]

    metadata = {
        "dataset": CUSTOMER_SUPPORT_CSV,
        "mapping": CUSTOMER_SUPPORT_MAPPING_CSV,
        "shape": df.shape,
        "text_column": text_column,
        "category_column": category_column,
        "mapped_categories": category_to_intent,
    }
    return examples_by_intent, metadata


def load_bi_chatbot_examples() -> tuple[dict[str, list[str]], dict[str, object]]:
    df = pd.read_csv(BI_CHATBOT_CSV)
    mapping_df = pd.read_csv(BI_CHATBOT_MAPPING_CSV)
    query_column = detect_column(df.columns, BI_QUERY_CANDIDATES, "BI query column")

    mapping_sources = set(mapping_df["source_category"].dropna().astype(str))
    use_all_selected_queries = "ALL_SELECTED_QUERIES" in mapping_sources

    selected = df
    if not use_all_selected_queries:
        category_columns = [
            column
            for column in ["query_category", "metrics_requested", "analysis_type"]
            if column in df.columns
        ]
        if category_columns:
            mask = False
            for column in category_columns:
                mask = mask | df[column].astype(str).isin(mapping_sources)
            selected = df[mask]

    examples = []
    for value in selected[query_column]:
        text = clean_text(value)
        if has_min_words(text):
            examples.append(text)

    examples_by_intent = {
        "kpi_report_request": dedupe_keep_order(examples)[
            :MAX_DATASET_EXAMPLES_PER_INTENT
        ]
    }

    metadata = {
        "dataset": BI_CHATBOT_CSV,
        "mapping": BI_CHATBOT_MAPPING_CSV,
        "shape": df.shape,
        "query_column": query_column,
        "use_all_selected_queries": use_all_selected_queries,
        "mapping_sources": sorted(mapping_sources),
    }
    return examples_by_intent, metadata


def merge_examples(
    dataset_examples: dict[str, list[str]], manual_examples: dict[str, list[str]]
) -> dict[str, list[str]]:
    merged = {}
    for intent in LIVE_INTENTS:
        merged[intent] = dedupe_keep_order(
            [*manual_examples.get(intent, []), *dataset_examples.get(intent, [])]
        )
        if len(merged[intent]) < MIN_EXAMPLES_PER_INTENT:
            raise ValueError(
                f"Intent {intent} has only {len(merged[intent])} examples; "
                f"minimum required is {MIN_EXAMPLES_PER_INTENT}."
            )
    return merged


def write_nlu_yml(examples_by_intent: dict[str, list[str]]) -> None:
    lines = ['version: "3.1"', "", "nlu:"]
    for intent in LIVE_INTENTS:
        lines.append(f"  - intent: {intent}")
        lines.append("    examples: |")
        for example in examples_by_intent[intent]:
            lines.append(f"      - {example}")
        lines.append("")

    NLU_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    NLU_OUTPUT.write_text("\n".join(lines), encoding="utf-8")


def write_summary(
    examples_by_intent: dict[str, list[str]],
    dataset_counts: dict[str, int],
    customer_metadata: dict[str, object],
    bi_metadata: dict[str, object],
) -> None:
    lines = [
        "Rasa NLU Generation Summary",
        "===========================",
        "",
        "Generated file:",
        f"- {NLU_OUTPUT.relative_to(PROJECT_ROOT)}",
        "",
        "Important note:",
        "- Business Process Event Log .xes files were not used for Rasa NLU.",
        "- XES files are reserved for workflow/KPI dashboard work later.",
        "",
        "Customer Support dataset:",
        f"- path: {Path(customer_metadata['dataset']).relative_to(PROJECT_ROOT)}",
        f"- mapping: {Path(customer_metadata['mapping']).relative_to(PROJECT_ROOT)}",
        f"- shape: {customer_metadata['shape']}",
        f"- detected text column: {customer_metadata['text_column']}",
        f"- detected category column: {customer_metadata['category_column']}",
        f"- mapped categories: {customer_metadata['mapped_categories']}",
        "",
        "BI Chatbot dataset:",
        f"- path: {Path(bi_metadata['dataset']).relative_to(PROJECT_ROOT)}",
        f"- mapping: {Path(bi_metadata['mapping']).relative_to(PROJECT_ROOT)}",
        f"- shape: {bi_metadata['shape']}",
        f"- detected query column: {bi_metadata['query_column']}",
        f"- use all selected queries: {bi_metadata['use_all_selected_queries']}",
        "",
        "Example counts:",
    ]

    for intent in LIVE_INTENTS:
        total_count = len(examples_by_intent[intent])
        manual_count = len(MANUAL_EXAMPLES.get(intent, []))
        dataset_count = dataset_counts.get(intent, 0)
        lines.append(
            f"- {intent}: {total_count} total "
            f"({manual_count} manual, {dataset_count} dataset)"
        )

    SUMMARY_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    customer_examples, customer_metadata = load_customer_support_examples()
    bi_examples, bi_metadata = load_bi_chatbot_examples()

    dataset_examples = {intent: [] for intent in LIVE_INTENTS}
    for intent, examples in customer_examples.items():
        dataset_examples[intent].extend(examples)
    for intent, examples in bi_examples.items():
        dataset_examples[intent].extend(examples)

    dataset_examples = {
        intent: dedupe_keep_order(examples)[:MAX_DATASET_EXAMPLES_PER_INTENT]
        for intent, examples in dataset_examples.items()
    }

    examples_by_intent = merge_examples(dataset_examples, MANUAL_EXAMPLES)
    write_nlu_yml(examples_by_intent)

    dataset_counts = {intent: len(dataset_examples[intent]) for intent in LIVE_INTENTS}
    write_summary(
        examples_by_intent,
        dataset_counts,
        customer_metadata,
        bi_metadata,
    )

    print("Generated Rasa NLU examples:")
    for intent in LIVE_INTENTS:
        print(f"- {intent}: {len(examples_by_intent[intent])}")
    print(f"Saved: {NLU_OUTPUT.relative_to(PROJECT_ROOT)}")
    print(f"Summary: {SUMMARY_OUTPUT.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
