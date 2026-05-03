# Intent Design

## Live Intents

### 1. refund_request

Meaning: the user wants to request a refund.

Required information:

- order_id
- reason

Example inputs:

- Tôi muốn hoàn tiền đơn hàng ORD-001 vì sản phẩm bị lỗi
- Đơn hàng ORD-002 bị hỏng, tôi muốn refund
- Tôi cần hoàn tiền cho đơn ORD-003

### 2. ticket_creation

Meaning: the user wants to create an IT support ticket.

Required information:

- category
- priority
- description

Example inputs:

- Máy tính của tôi không kết nối được mạng
- Tôi không đăng nhập được tài khoản
- Hệ thống bị lỗi, cần hỗ trợ gấp

### 3. kpi_report_request

Meaning: the user wants to create or view a KPI report.

Required information:

- date_range

Example inputs:

- Cho tôi xem báo cáo KPI tuần này
- Tạo báo cáo hiệu suất tháng này
- Tôi muốn xem tỷ lệ xử lý thành công

## Entities

- order_id
- reason
- category
- priority
- date_range

## Notes for Integration

- Intent names must match the job_type values sent to the Automation Gateway.
- Do not rename intent/job_type values after Day 1 unless all team members agree.

