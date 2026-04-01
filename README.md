# shopqueue-api

電商訂單 Queue API — 學習 Celery 非同步任務與定時任務的實作專案。

## 專案簡介

用戶下訂單後，由 Celery Worker 非同步處理後續流程（發確認信、扣庫存）。
Celery Beat 定時掃描超時未付款訂單，自動取消並還原庫存。

## 技術棧

| 類別 | 技術 |
|------|------|
| Web Framework | FastAPI |
| Database | PostgreSQL + SQLAlchemy + Alembic |
| Task Queue | Celery |
| Broker | Redis（開發）→ RabbitMQ（Week 3） |
| Result Backend | Redis |
| Auth | JWT（python-jose + bcrypt） |
| 監控 | Flower |
| 容器化 | Docker + Docker Compose |
| CI/CD | GitHub Actions → Railway |

## 服務架構

```
┌─────────────┐     POST /orders     ┌──────────────┐
│   FastAPI   │ ──────────────────▶  │   Celery     │
│   (API)     │    .delay() 觸發      │   Worker     │
└─────────────┘                      └──────────────┘
      │                                     │
      │                              chain 執行：
      ▼                              1. send_confirmation_email
┌─────────────┐                      2. deduct_stock
│ PostgreSQL  │ ◀────────────────── 3. create_order_record
└─────────────┘
      ▲
      │  定時掃描超時訂單
┌─────────────┐
│ Celery Beat │  → 取消訂單 + 還庫存（DB transaction）
└─────────────┘
```

## 本地啟動

```bash
# 複製環境變數範本
cp .env.example .env

# 啟動所有服務（API + Worker + Beat + Flower + DB + Redis）
docker-compose up -d

# 執行 DB migration
docker-compose exec api alembic upgrade head
```

服務對應 port：

| 服務 | Port |
|------|------|
| FastAPI | http://localhost:8000 |
| Flower（Task 監控） | http://localhost:5555 |
| PostgreSQL | 5432 |
| Redis | 6379 |

## API 端點

| Method | Path | 說明 |
|--------|------|------|
| POST | `/auth/register` | 用戶註冊 |
| POST | `/auth/login` | 用戶登入，取得 JWT |
| GET | `/products` | 商品列表 |
| POST | `/products` | 新增商品 |
| POST | `/orders` | 下訂單（觸發 Celery task） |
| GET | `/orders/{id}` | 查詢訂單狀態 |

## 學習重點

- **Celery 核心**：`.delay()`、Worker log 觀察、多 Task 並行執行
- **chain / chord**：三個 task 依序串接執行
- **失敗重試**：`autoretry_for`、`max_retries`、`retry_backoff`
- **Celery Beat**：定時任務設定、crontab / timedelta
- **DB Transaction**：原子操作確保取消訂單與還庫存一致性
- **RabbitMQ**：Exchange / Queue / Routing Key 概念，與 Redis Broker 的差異

## 測試

```bash
docker-compose exec api pytest
```
