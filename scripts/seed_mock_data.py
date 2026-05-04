import csv
import os

# Đảm bảo thư mục tồn tại
os.makedirs('data/mock', exist_ok=True)

# 1. Populate orders.csv with refundable and non-refundable rows
orders_data = [
    ["order_id", "purchase_date", "amount", "status"],
    ["ORD-001", "2026-05-01", "500000", "DELIVERED"], # Có thể hoàn tiền
    ["ORD-002", "2026-01-10", "150000", "DELIVERED"], # Không thể hoàn (quá hạn)
    ["ORD-003", "2026-05-03", "300000", "PROCESSING"] # Không thể hoàn (chưa giao)
]
with open('data/mock/orders.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerows(orders_data)

# 2. Create empty refunds.csv with correct headers
with open('data/mock/refunds.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(["order_id", "reason", "status"])

# 3. Seed one or two ticket rows in tickets_seed.csv[cite: 2]
tickets_data = [
    ["ticket_id", "category", "priority", "description", "status"],
    ["TKT-101", "network", "high", "Mất kết nối wifi tầng 3", "OPEN"],
    ["TKT-102", "software", "medium", "Lỗi cài đặt Docker", "OPEN"]
]
with open('data/mock/tickets_seed.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerows(tickets_data)

print("Checkpoint: Demo seed data has been regenerated![cite: 2]")
