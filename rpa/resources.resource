*** Settings ***
Library           RequestsLibrary
Library           Collections
Library           DatabaseLibrary

*** Keywords ***
Connect To Workflow DB
    [Documentation]    Kết nối tới SQLite database của hệ thống.
    # Dùng Custom Params là cách chắc chắn nhất để Robot ghi đúng vào file thật
    Connect To Database Using Custom Params    sqlite3    database='data/mock/workflow.db'

Send Job Callback And Update DB
    [Arguments]    ${job_id}    ${status}    ${result}    ${callback_url}
    [Documentation]    Vừa gửi callback cho Gateway, vừa cập nhật kết thúc Job vào DB cho Dashboard.
    
    # --- CHUẨN HÓA PAYLOAD NGÀY 6 ---
    # Nếu status là FAILED, gán lỗi bằng result. Nếu SUCCEEDED, để trống.
    ${error}=      Set Variable If    '${status}' == 'FAILED'    ${result}    ${EMPTY}
    
    # Tạo JSON payload với đủ 4 trường theo yêu cầu
    ${payload}=    Create Dictionary    job_id=${job_id}    status=${status}    result=${result}    error=${error}
    
    # Gửi dữ liệu về Gateway của Hùng 
    Run Keyword And Ignore Error    POST    ${callback_url}    json=${payload}    expected_status=any
    
    # Cập nhật trạng thái cuối cùng vào workflow.db
    Connect To Workflow DB
    Execute SQL String    UPDATE job_executions SET status='${status}', result_msg='${result}', end_time=CURRENT_TIMESTAMP WHERE job_id='${job_id}';
    Disconnect From Database
    
    # In ra console để bạn dễ nhìn thấy Payload đã tạo
    Log To Console    \n[INFO] Payload prepared for Gateway: ${payload}
