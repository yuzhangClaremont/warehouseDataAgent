import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """应用配置类"""
    
    # OpenAI 配置
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # Mode API 配置
    MODE_API_TOKEN = os.getenv('MODE_API_TOKEN')
    MODE_API_HOST = os.getenv('MODE_API_HOST', 'https://app.mode.com')
    
    # 数据库配置
    DATABASE_URL = os.getenv('DATABASE_URL')
    
    # 应用配置
    DEFAULT_WAREHOUSE = os.getenv('DEFAULT_WAREHOUSE', 'LA')
    DEFAULT_TIME_RANGE = int(os.getenv('DEFAULT_TIME_RANGE', 7))
    
    # PDF 报告配置
    PDF_REPORT_TITLE = "仓库数据报告"
    PDF_REPORT_AUTHOR = "仓库管理 CLI Agent"
    
    @classmethod
    def validate_config(cls):
        """验证配置是否完整"""
        missing_configs = []
        
        if not cls.OPENAI_API_KEY:
            missing_configs.append("OPENAI_API_KEY")
        
        if not cls.MODE_API_TOKEN:
            missing_configs.append("MODE_API_TOKEN")
        
        if missing_configs:
            raise ValueError(f"缺少必要的配置项: {', '.join(missing_configs)}")
        
        return True