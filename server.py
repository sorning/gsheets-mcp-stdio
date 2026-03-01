import os
import json
from mcp.server.fastmcp import FastMCP
from google.oauth2 import service_account
from googleapiclient.discovery import build

# 1. 初始化 FastMCP
mcp = FastMCP("Google Sheets Pro Server")

# 2. 配置 Google 认证
# 容器内路径，后续通过 Docker 挂载
CREDS_PATH = "/app/credentials.json"
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

def get_service():
    if not os.path.exists(CREDS_PATH):
        raise FileNotFoundError(f"未找到凭证文件: {CREDS_PATH}")
    creds = service_account.Credentials.from_service_account_file(CREDS_PATH, scopes=SCOPES)
    return build('sheets', 'v4', credentials=creds)

# 3. 定义通用 MCP 工具
@mcp.tool()
def manage_spreadsheet(spreadsheet_id: str, range_name: str, action: str, values_json: str = "[]"):
    """
    高度通用的 Google Sheets 管理工具。
    :param spreadsheet_id: 电子表格的 ID (从 URL 中获取)
    :param range_name: 操作范围 (例如 'Sheet1!A1:B10')
    :param action: 操作类型，可选: 'read' (读取), 'append' (追加), 'update' (覆盖), 'clear' (清空)
    :param values_json: JSON 格式的数据列表, 例如 '[[1, "A"], [2, "B"]]'
    """
    service = get_service()
    sheet = service.spreadsheets().values()
    
    try:
        if action == "read":
            result = sheet.get(spreadsheetId=spreadsheet_id, range=range_name).execute()
            return f"读取成功: {result.get('values', [])}"
        
        # 将字符串解析为 Python 列表
        data = json.loads(values_json)
        body = {'values': data}

        if action == "append":
            res = sheet.append(spreadsheetId=spreadsheet_id, range=range_name, 
                               valueInputOption="USER_ENTERED", body=body).execute()
            return f"追加成功，更新了 {res.get('updates').get('updatedCells')} 个单元格"
            
        elif action == "update":
            res = sheet.update(spreadsheetId=spreadsheet_id, range=range_name, 
                               valueInputOption="USER_ENTERED", body=body).execute()
            return f"更新成功: {res.get('updatedCells')} 个单元格"
            
        elif action == "clear":
            sheet.clear(spreadsheetId=spreadsheet_id, range=range_name).execute()
            return "指定范围已清空"
        
        return "错误: 未知的 action 类型"
    except Exception as e:
        return f"Google Sheets API 报错: {str(e)}"

if __name__ == "__main__":
    # stdio 模式启动，不要设置 host/port
    mcp.run()