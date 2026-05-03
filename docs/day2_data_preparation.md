# Day 2 Data Preparation

## Datasets Used

### 1. Customer Support / IT Helpdesk Tickets

Purpose:

- Used for Rasa NLU training examples for `refund_request` and `ticket_creation`.

### 2. Business Intelligence Chatbot Interaction Dataset

Purpose:

- Used for Rasa NLU training examples for `kpi_report_request`.

### 3. Business Process Event Log Dataset

Purpose:

- Contains `.xes` files and `README.txt`.
- Not used directly for Rasa NLU.
- Will be used later for workflow/KPI analysis and dashboard.

## Generated Files

- `data/processed/customer_support_intent_mapping.csv`
- `data/processed/bi_chatbot_intent_mapping.csv`
- `scripts/preprocess_rasa_nlu.py`
- `chatbot/data/nlu.yml`
- `data/processed/nlu_generation_summary.txt`

## Important Notes

- Customer Support data does not naturally provide KPI report intent.
- BI chatbot data is used to support `kpi_report_request`.
- XES event logs are for workflow/KPI layer, not NLU layer.

