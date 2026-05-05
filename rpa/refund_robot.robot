*** Settings ***
Documentation      Kịch bản kiểm tra Robot Framework cơ bản tích hợp Dashboard.
Library            Collections
Resource           resources.resource
Library            OperatingSystem
Library            String
Library            DatabaseLibrary

*** Variables ***
${JOB_ID}          DEFAULT_JOB
${ORDER_ID}         DEFAULT_ORD
${REASON}           Lý do mặc định
${CALLBACK_URL}     http://localhost:8000/api/v1/callbacks/executions
${ORDERS_FILE}      data/mock/orders.csv
${REFUNDS_FILE}     data/mock/refunds.csv

*** Test Cases ***
Process Refund Request Standalone
    [Documentation]    Nhiệm vụ Ngày 5 & 6: Đọc CSV, kiểm tra điều kiện và cập nhật Dashboard.
    Log To Console    \n[RPA] Checking Refund for Order: ${ORDER_ID}

    # --- BƯỚC MỚI: Ghi nhận bắt đầu Job vào DB (Ngày 1 contract) ---
    Connect To Workflow DB
    Execute SQL String    INSERT OR REPLACE INTO job_executions (job_id, robot_name, order_id, status, start_time) VALUES ('${JOB_ID}', 'refund_robot', '${ORDER_ID}', 'RUNNING', CURRENT_TIMESTAMP);
    Disconnect From Database

    # 1. Đọc nội dung file orders.csv
    ${content}=    Get File    ${ORDERS_FILE}
    @{lines}=      Split To Lines    ${content}
    ${found}=      Set Variable    ${False}

    # 2. Tìm kiếm đơn hàng và kiểm tra điều kiện (Giữ nguyên logic của bạn)
    FOR    ${line}    IN    @{lines}
        @{columns}=    Split String    ${line}    separator=,
        IF    '${columns[0]}' == '${ORDER_ID}'
            ${found}=    Set Variable    ${True}
            ${status}=   Set Variable    ${columns[3]}
            
            IF    '${status}' == 'DELIVERED'
                Log To Console    [OK] Order ${ORDER_ID} is eligible for refund.
                Append To File    ${REFUNDS_FILE}    ${ORDER_ID},${REASON},PROCESSED\n
                # Gọi keyword mới: Vừa Callback vừa Update DB
                Send Job Callback And Update DB    ${JOB_ID}    SUCCEEDED    Refund processed successfully    ${CALLBACK_URL}
            ELSE
                Log To Console    [FAILED] Order status is ${status}, not eligible.
                Send Job Callback And Update DB    ${JOB_ID}    FAILED    Order status not DELIVERED    ${CALLBACK_URL}
            END
            Exit For Loop
        END
    END

    # Trường hợp không tìm thấy đơn hàng
    IF    not ${found}
        Send Job Callback And Update DB    ${JOB_ID}    FAILED    Order ${ORDER_ID} not found    ${CALLBACK_URL}
    END
