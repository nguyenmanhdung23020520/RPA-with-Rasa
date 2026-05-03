# AI Agent for Business Process Automation with RPA

## Project Scope

This project is a 2-week demo of an AI Agent for Business Process Automation with RPA.

The goal is to show how a chatbot can understand business requests, call an automation gateway, trigger RPA workflows, store workflow logs, and display KPI results in a dashboard.

## Demo Stack

- Rasa: AI Agent / NLU
- FastAPI: Automation Gateway
- Robot Framework: RPA execution
- SQLite/CSV: workflow logs and mock systems
- Streamlit: KPI dashboard

## Live Use Cases

The demo will support these live use cases:

1. `refund_request`
2. `ticket_creation`
3. `kpi_report_request`

## Person 1 Scope

Person 1 is responsible for the Rasa AI Agent part of the project.

Person 1 work includes:

- Rasa NLU
- Intent and entity design
- Chatbot domain, rules, and stories
- Custom action calling the FastAPI Gateway
- NLU testing
- Rasa screenshots and report section

## Out Of Scope For The 2-Week Demo

The following items are not included in this demo:

- OpenRPA/OpenCore runtime deployment
- Kafka/RabbitMQ
- JWT authentication
- Production Kubernetes deployment
- Advanced LLM integration

## Expected Demo Flow

1. A user sends a business request to the Rasa chatbot.
2. Rasa detects the intent and extracts useful entities.
3. A custom Rasa action calls the FastAPI Automation Gateway.
4. The gateway triggers the correct Robot Framework workflow.
5. The workflow writes logs or results to SQLite/CSV.
6. Streamlit displays KPI data and workflow status.

