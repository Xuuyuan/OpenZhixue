# OpenZhixue

OpenZhixue 是一个围绕智学网家长端成绩报告接口做的 Python 探索项目。当前定位仅限于“思路展示 / 数据结构整理”，无法保证稳定、可用。

## 项目状态

### 目前实现（基于APP）

- 获取用户信息
- 获取考试列表
- 获取考试详情
- 获取科目详情
- 获取答题卡及相关分析数据
- 获取小题得分、单题年级均分，并据此计算科目年级均分

### 未实现

- 登录流程：目前需要自行登录智学网后获取 `Token`，再填入 `.env` 或环境变量中使用
- 大部分登录流程需要经过滑块/点按验证码，目前发现 `智学网APP端-短信验证码登录` 无需经过验证，未进一步开发

### 未完善

- 暂不清楚 `level_trend` 的完整计算方法
- 目前无法稳定、可靠地推出详细排名或排名百分比
- 仓库中保留了部分对 `趋势等级/offset` 的研究性解析，但误差可能偏大

### 特色

- 可以获取官方 APP / 网页通常不直接展示的单题年级均分
- 可以基于单题年级均分进一步计算科目年级均分

## 项目内容

- 如何按家长端报告接口获取用户、学年、考试、科目和答题卡相关数据
- 如何把接口返回的嵌套 JSON 解析成 Python dataclass 对象
- 如何保存报告主页、小题得分、答题卡分析、趋势、等级规则等原始数据
- 如何基于小题年级均分求和得到单科年级均分

## 免责声明

本项目仅用于学习和接口结构研究。请只在你有权限访问的账号和数据范围内使用，不要用于批量抓取、绕过平台限制、公开传播个人成绩数据或任何违反平台服务条款的场景。智学网接口、字段含义和鉴权方式都可能变化。当前仓库不承诺提供可靠的官方排名或官方百分位能力。

## 项目结构

```text
.
├── main.py                    # 交互式示例入口
├── zhixue_objects_client.py   # 接口客户端和 dataclass 数据模型
├── requirements.txt           # Python 依赖
├── .env.example               # 环境变量示例
└── .gitignore
```

运行后生成的数据会写入 `output/`。

## 快速开始

建议使用 Python 3.10 或更新版本。

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# 编辑 .env，将 ZHIXUE_TOKEN 改成你的 token
python main.py
```

macOS / Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env，将 ZHIXUE_TOKEN 改成你的 token
python main.py
```

程序会优先读取系统环境变量 `ZHIXUE_TOKEN`，其次读取项目根目录 `.env` 文件。如果两者都没有设置，启动时会提示输入。

## 当前能力

`main.py` 会以多轮对话方式运行：

1. 获取并展示用户信息
2. 选择学年
3. 选择考试
4. 保存考试报告主页、总分趋势和学科均衡度
5. 选择科目
6. 保存小题得分、答题卡分析、答题卡图片信息、单科趋势和等级规则
7. 输出并保存单科年级均分
8. 询问是否继续查询其他考试或科目
