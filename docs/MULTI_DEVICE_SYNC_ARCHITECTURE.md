# BioAgent 三端联动架构设计

## 概述

本设计文档描述了如何实现 BioAgent 在移动端、网页端和桌面端之间的实时联动功能，让用户能够在任意设备上发起任务、查看状态并获取结果。

## 架构设计

### 整体架构

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           云端同步层 (Cloud Sync)                            │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │  Task Queue     │  Session Store    │  User Data     │  File Storage  │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────┬─────────────────┬─────────────────────────────────┘
                          │                 │
         ┌────────────────┴─────────┐       │
         │                          │       │
┌────────▼────────┐      ┌──────────▼──────────┐    ┌────────▼────────┐
│   移动端APP     │      │     桌面客户端      │    │   网页浏览器    │
│  (iOS/Android)  │      │  (Windows/macOS)   │    │   (Web UI)     │
└────────┬────────┘      └──────────┬──────────┘    └────────┬────────┘
         │                          │                        │
         └──────────────────────────┴────────────────────────┘
                          │
                  ┌───────▼───────┐
                  │   RESTful API │
                  │   WebSocket   │
                  └───────────────┘
```

### 核心组件

| 组件 | 职责 | 技术实现 |
|------|------|----------|
| TaskSync | 任务同步管理器 | Python Async |
| SyncServer | 同步服务端 | FastAPI |
| SessionManager | 会话管理 | Redis/Memory |
| DeviceRegistry | 设备注册与配对 | JWT |

## API 接口设计

### 1. 设备注册接口

**POST /api/v1/devices/register**

请求体:
```json
{
  "device_id": "string (UUID)",
  "device_name": "string",
  "device_type": "mobile | desktop | web",
  "user_token": "string"
}
```

响应:
```json
{
  "success": true,
  "device_id": "string",
  "paired_devices": ["device_id_1", "device_id_2"]
}
```

### 2. 任务创建接口

**POST /api/v1/tasks**

请求体:
```json
{
  "topic": "string",
  "pipeline_config": {
    "max_papers": 50,
    "significance_threshold": 0.05,
    "fold_change_threshold": 2.0
  },
  "source_device": "string (device_id)",
  "target_devices": ["desktop"]
}
```

响应:
```json
{
  "task_id": "string (UUID)",
  "status": "pending | running | completed | failed",
  "topic": "string",
  "created_at": "datetime",
  "source_device": "string"
}
```

### 3. 任务状态查询

**GET /api/v1/tasks/{task_id}**

响应:
```json
{
  "task_id": "string",
  "status": "pending | running | completed | failed",
  "progress": 0-100,
  "current_step": "literature | analysis | experiment | paper",
  "results": {...},
  "error": "string (optional)"
}
```

### 4. 设备配对接口

**POST /api/v1/devices/{device_id}/pair**

请求体:
```json
{
  "target_device_id": "string"
}
```

### 5. 实时状态推送 (WebSocket)

**WS /ws/v1/tasks**

消息格式:
```json
{
  "type": "task_update",
  "task_id": "string",
  "status": "string",
  "progress": 0-100,
  "timestamp": "datetime"
}
```

## 数据同步机制

### 任务同步流程

```
移动端发起任务
    │
    ▼
任务存入云端队列
    │
    ▼
桌面端轮询/推送
    │
    ▼
桌面端执行任务
    │
    ▼
状态实时同步
    │
    ▼
结果存储到云端
    │
    ▼
各端获取结果
```

### 同步策略

| 数据类型 | 同步方式 | 频率 |
|----------|----------|------|
| 任务状态 | WebSocket推送 | 实时 |
| 任务列表 | 定时轮询 | 30秒 |
| 结果文件 | 按需拉取 | 手动触发 |

## 安全设计

### 认证机制
- 使用 JWT Token 进行用户认证
- 设备注册需要用户Token验证
- 设备配对需要双向确认

### 数据加密
- 传输层: HTTPS/WSS
- 存储层: AES-256加密敏感数据
- 设备间通信: 端到端加密

### 权限控制
- 用户级: 只能访问自己的数据
- 设备级: 已配对设备才能接收任务
- 操作级: 细粒度权限控制

## 部署架构

### 本地开发模式
```
┌─────────────────┐
│  Local Sync API │ (localhost:8000)
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
  桌面端    移动端(模拟器)
```

### 云端部署模式
```
┌─────────────────────────────────────────┐
│           Cloud Server                  │
│  ┌───────────┐  ┌───────────┐          │
│  │  Sync API │  │  Database │          │
│  └─────┬─────┘  └─────┬─────┘          │
└─────────┼─────────────┼────────────────┘
          │             │
    ┌─────┴─────┐  ┌────┴────┐
    ▼           ▼  ▼         ▼
  移动端      桌面端    网页端
```

## 实现计划

| 阶段 | 任务 | 预计时间 |
|------|------|----------|
| Phase 1 | 核心API服务搭建 | 1天 |
| Phase 2 | 任务同步模块开发 | 1天 |
| Phase 3 | WebSocket实时推送 | 1天 |
| Phase 4 | 移动端适配Web界面 | 1天 |
| Phase 5 | 测试与集成 | 1天 |

## 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| 框架 | FastAPI | 0.100+ |
| 数据库 | SQLite/Redis | 最新 |
| 通信 | WebSocket | 原生 |
| 认证 | JWT | PyJWT |
| 跨端 | 响应式设计 | Tailwind CSS |

---

*文档版本: v1.0*  
*创建日期: 2026-05-13*  
*适用项目: BioAgent*