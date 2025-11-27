import os
import sqlite3
import shutil
import time
import re
import tempfile
import pyperclip

# ================= 配置区 =================
# 关键词过滤：只有包含这些词的短信才会被处理（防止复制垃圾短信的数字）
# 你可以根据需要增加，比如 "研发云", "登录", "验证码", "Code"
KEYWORDS = ["验证码", "代码", "code", "研发云", "校验码", "登录"]

# Windows 通知数据库路径
SOURCE_DIR = os.path.expandvars(r'%LocalAppData%\Microsoft\Windows\Notifications')
DB_NAME = "wpndatabase.db"
# ==========================================

def get_latest_sms():
    """
    复制数据库(含WAL) -> 读取 HandlerId=1045 的最新一条 -> 提取文本
    """
    # 1. 创建临时目录，打包复制 db, wal, shm
    with tempfile.TemporaryDirectory() as tmp_dir:
        files_to_copy = [DB_NAME, f"{DB_NAME}-wal", f"{DB_NAME}-shm"]
        for fname in files_to_copy:
            src_path = os.path.join(SOURCE_DIR, fname)
            dst_path = os.path.join(tmp_dir, fname)
            if os.path.exists(src_path):
                try:
                    shutil.copy2(src_path, dst_path)
                except:
                    pass # 忽略偶尔的文件锁定报错

        # 2. 连接临时数据库
        tmp_db_path = os.path.join(tmp_dir, DB_NAME)
        try:
            conn = sqlite3.connect(tmp_db_path)
            cursor = conn.cursor()
            
            # 3. 极速查询：只查 HandlerId=1045 (短信) 的最新一条 Toast
            query = """
            SELECT Id, Payload 
            FROM Notification 
            WHERE HandlerId = 1045 AND Type = 'toast'
            ORDER BY "Order" DESC 
            LIMIT 1
            """
            cursor.execute(query)
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return row[0], row[1] # ID, Payload
        except Exception:
            pass
            
    return None, None

def extract_code(payload):
    """
    从 XML Payload 中提取纯数字验证码
    """
    if isinstance(payload, bytes):
        payload = payload.decode('utf-8', errors='ignore')

    # 1. 提取 XML 中的所有文本内容 (通常在 <text>...</text> 之间)
    # XML 里的结构通常是：<text>发送者</text> <text>短信内容</text>
    text_matches = re.findall(r'<text[^>]*>(.*?)</text>', payload)
    full_text = " ".join(text_matches)
    
    # 2. 关键词检查
    if not any(k in full_text for k in KEYWORDS):
        return None, full_text

    # 3. 提取验证码
    # 逻辑：匹配 4-8 位纯数字，且前后不能是数字 (排除 11 位手机号)
    code_match = re.search(r'(?<!\d)(\d{4,8})(?!\d)', full_text)
    
    if code_match:
        return code_match.group(1), full_text
    
    return None, full_text

def main():
    print(f">>> 监控服务已启动...")
    print(f">>> 目标: HandlerId 1045 (Phone Link)")
    print(f">>> 关键词: {KEYWORDS}")
    
    last_processed_id = None
    
    # 初次运行先读取一次 ID，防止启动时重复复制旧短信
    init_id, _ = get_latest_sms()
    if init_id:
        last_processed_id = init_id
        print(f">>> 系统就绪。最后一条短信 ID: {last_processed_id} (已忽略)")

    while True:
        try:
            current_id, payload = get_latest_sms()
            
            if current_id and current_id != last_processed_id:
                # 发现新 ID，开始处理
                code, full_text = extract_code(payload)
                
                if code:
                    pyperclip.copy(code)
                    print("-" * 30)
                    print(f"⏰ {time.strftime('%H:%M:%S')}")
                    print(f"📩 短信内容: {full_text}")
                    print(f"✅ 验证码 [{code}] 已复制到剪贴板！")
                    # 这里可以加一行 beep 提示音
                    # print('\a') 
                else:
                    # 如果是短信但没提取到验证码（比如普通聊天），也可以选择打印出来看看
                    # print(f"收到非验证码短信: {full_text}")
                    pass

                last_processed_id = current_id
            
            # 轮询频率：1秒（对于本地文件复制，这个频率毫无压力）
            time.sleep(1)
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            # 容错处理，防止因临时文件占用导致崩溃
            time.sleep(1)

if __name__ == "__main__":
    main()