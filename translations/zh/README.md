[English](../../README.md) · [Русский](../ru/README.md) · [中文](README.md)

# Old TG Bot

一个归档版 Telegram 机器人，用于收集参与者的照片和文件，并提供简单的管理员审核与导出工具。

## 功能

- 将上传内容与参与者姓名关联
- 接收照片和文档
- 使用时间戳在本地保存文件
- 为管理员列出已收集文件
- 将全部上传内容导出为 ZIP
- 支持受控清理存储文件

## 技术栈

`Python` · `python-telegram-bot` · 本地文件系统

## 运行

```bash
pip install -r requirements.txt
cp .env.example .env
python bot.py
```

环境变量：`BOT_TOKEN` 和以逗号分隔 Telegram 用户 ID 的 `ADMIN_IDS`。

## 归档状态

这是早期生产机器人的清理版快照。运行时上传、导出、用户数据和密钥不会提交到 Git。
