from utils.config_handler import prompts_conf
from utils.path_tool import get_abs_path
from utils.logger_handler import logger

def load_prompt(prompt_key: str) -> str:
    try:
        #1.获取提示词文件的绝对路径
        prompt_path = get_abs_path(prompts_conf[prompt_key])

        #2.读取提示词内容
        with open(prompt_path,"r", encoding="utf-8") as f:
            return f.read()

    except Exception as e:
        logger.error(f"提示词加载失败：{e}")
        raise



#加载系统提示词
def load_system_prompts():
    return load_prompt("main_prompt_path")

#加载rag提示词
def load_rag_summarize_prompts():
    return load_prompt("rag_summarize_prompt_path")

#加载报告提示词
def load_report_prompts():
    return load_prompt("report_prompt_path")



system_prompt = load_system_prompts()
rag_prompt = load_rag_summarize_prompts()
report_prompt = load_report_prompts()

if __name__ == "__main__":
    print(load_system_prompts())
    print(load_rag_summarize_prompts())
    print(load_report_prompts())