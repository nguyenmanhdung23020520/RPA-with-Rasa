# Manual Chat Tests

## Test 1: Refund Request

Input:

```text
Tôi muốn hoàn tiền đơn hàng ORD-001 vì sản phẩm bị lỗi
```

Expected:

- intent: refund_request
- entity: order_id = ORD-001
- the bot should call action_create_automation_job

## Test 2: Ticket Creation

Input:

```text
Máy tính của tôi không kết nối được mạng, cần hỗ trợ gấp
```

Expected:

- intent: ticket_creation
- the bot should call action_create_automation_job

## Test 3: KPI Report Request

Input:

```text
Cho tôi xem báo cáo KPI tuần này
```

Expected:

- intent: kpi_report_request
- the bot should call action_create_automation_job

## Commands

```bash
cd chatbot
rasa data validate
rasa train
rasa shell nlu
rasa shell
rasa run actions
```

