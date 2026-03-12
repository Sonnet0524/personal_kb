# Personal Knowledge Base Assistant

个人知识管理与写作助手，集成邮件和外部Web系统文件检索功能。

## 功能特性

### 知识管理
- 笔记和文档管理（Markdown支持）
- 智能语义搜索
- 内容采集（网页、PDF等）

### 写作助手
- AI智能续写/改写/润色
- 语法和风格检查
- 写作模板库
- 大纲自动生成

### 文件检索
- 企业邮箱集成（自动同步）
- 外部Web系统文件搜索
- 多系统统一检索接口

## 安装

下载安装包后双击运行即可，无需配置环境。

## 配置

首次运行会启动配置向导：
1. 配置内网大模型API
2. 配置企业邮箱（可选）
3. 添加外部Web系统（可选）

## 技术栈

- Python 3.11+
- Flet (UI)
- LangChain + LlamaIndex (AI)
- ChromaDB (向量数据库)
- Playwright (浏览器自动化)
- PyInstaller (打包)

## 开发

```bash
# 安装依赖
pip install -r requirements.txt

# 安装Playwright浏览器
playwright install chromium

# 运行
python src/main.py

# 打包
python build/build.py
```

## 目录结构

```
personal_kb/
├── src/                    # 源代码
│   ├── main.py            # 入口
│   ├── ui/                # 界面
│   ├── core/              # 核心功能
│   ├── browser/           # 浏览器自动化
│   ├── auth/              # 认证
│   ├── ai/                # AI模块
│   ├── storage/           # 存储层
│   └── config/            # 配置
├── data/                   # 数据目录
├── tools/                  # 工具脚本
├── build/                  # 打包配置
└── requirements.txt
```

## License

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

This project is licensed under the GNU Affero General Public License v3.0 (AGPL v3.0).
