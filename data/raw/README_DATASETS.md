# Raw Datasets

This folder contains the raw datasets used by the project.

## Customer Support / IT Helpdesk Tickets

Standard path:

```text
data/raw/customer_support_tickets.csv
```

Purpose:

- Used by Person 1 to generate Rasa NLU examples for `refund_request`.
- Used by Person 1 to generate Rasa NLU examples for `ticket_creation`.
- Recommended text column: `Ticket Description`.
- Recommended category column: `Ticket Type`.

## Business Intelligence Chatbot Interaction

Standard path:

```text
data/raw/bi_chatbot_interactions.csv
```

Purpose:

- Used by Person 1 to generate Rasa NLU examples for `kpi_report_request`.
- Recommended text column: `user_query`.
- Recommended category/context columns: `query_category`, `metrics_requested`, and `analysis_type`.

The original downloaded filename is also kept:

```text
data/raw/BI_Chatbot_Interactions.csv
```

## Business Process Event Logs

Standard folder:

```text
data/raw/event_logs/
```

Included event log files:

```text
data/raw/event_logs/12687374/InternationalDeclarations.xes
data/raw/event_logs/12692543/DomesticDeclarations.xes
data/raw/event_logs/12696722/PrepaidTravelCost.xes
data/raw/event_logs/12706886/RequestForPayment.xes
data/raw/event_logs/12718178/PermitLog.xes
```

Purpose:

- Used later for workflow analysis, process mining, and KPI/dashboard work.
- These `.xes` event logs are not used directly for Rasa NLU training.
- Do not convert the `.xes` files during the Day 2 NLU preprocessing step.

The original extracted event-log folders are also kept under `data/raw/`.

