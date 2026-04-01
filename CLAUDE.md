# 專案：電商訂單 Queue API

## 專案描述
電商下訂單系統，用戶登入後可以瀏覽商品、下訂單，下單後觸發非同步任務處理（發確認信、扣庫存）。
定時任務自動取消超時未付款的訂單並還原庫存。
主要學習目的是實作 Celery 非同步任務、Celery Beat 定時任務，以及 RabbitMQ Broker 切換體驗。

## 功能需求
- 用戶登入（複用上個專案的 JWT auth，不重新學）
- 商品列表查詢與新增（Product CRUD）
- 下訂單 API（POST /orders）：同步驗證庫存 → 建立訂單（status: pending）→ 觸發非同步 task
- Celery 非同步任務：發確認信（mock）、扣庫存、建立訂單紀錄（chain 串接）
- Celery Beat 定時任務：每分鐘掃描超時訂單 → 自動取消 + 還庫存（DB transaction）
- Flower 監控介面
- 部署到 Railway（FastAPI + Celery Worker + Celery Beat 三個服務）
- GitHub Actions CD：push 後自動部署

## 技術棧
- FastAPI, PostgreSQL, Redis（Result Backend）, Docker
- Celery + Redis Broker（Week 1–2）→ 換成 RabbitMQ Broker（Week 3）
- SQLAlchemy + Alembic（ORM + migration）
- python-jose（JWT）、bcrypt（密碼 hash）
- pytest + httpx（測試）
- Flower（Task 監控）

## 學習目標（優先順序）
1. Celery 核心：.delay()、Worker log 觀察、多 Task 並行
2. chain / chord 串接 Task
3. Celery Beat 定時任務
4. DB Transaction（原子操作）
5. RabbitMQ Broker 切換與 Exchange / Queue 概念

## 學習計畫（3 週）

### Week 1 — 專案基礎 + Celery 核心（循序漸進）
- Day 1：專案初始化，加入 Celery + Redis Broker，確認 Worker 能跑起來
- Day 2：複製 JWT auth，建立 Product model，實作商品 GET / POST
- Day 3：建立 Order model，實作 POST /orders（同步部分）
- Day 4：第一個 Celery Task — send_confirmation_email（mock，.delay() 觀察）
- Day 5：第二個 Task — deduct_stock（各自獨立觸發，體驗並行）
- Day 6：chain / chord — 加入 create_order_record，三個 task 串起來
- Day 7：失敗重試機制（autoretry_for、max_retries=3、retry_backoff=True）
- 里程碑：下訂單 → chain 串接三個 Task → 失敗自動重試，全部跑通

### Week 2 — Celery Beat + 訂單超時取消
- Day 8：Celery Beat 設定，docker-compose 加入 Beat container，確認定時觸發
- Day 9：check_expired_orders task — 查出超時訂單，先只印出來
- Day 10：自動取消 + 還庫存，用 DB transaction 確保原子性
- Day 11：模擬 DB 連線失敗，觀察重試行為，加入 log
- Day 12：加入 Flower，在瀏覽器監控 task 狀態
- Day 13–14：整合測試，補強 edge case（庫存不足、重複取消），確認 docker-compose 一鍵啟動
- 里程碑：Beat 定時觸發 → 找出超時訂單 → 取消 + 還庫存 + DB 失敗重試，全部跑通

### Week 3 — 部署上線 + 換 RabbitMQ Broker
- Day 15：選擇 Railway 平台，設定環境變數與服務
- Day 16–17：部署三個服務，更新 GitHub Actions CD
- Day 18–19：換成 RabbitMQ Broker，觀察 Exchange / Queue / Routing Key
- Day 20–21：整理 README，寫下 Redis vs RabbitMQ 差異心得，更新 CLAUDE.md
- 最終里程碑：上線的電商 API + Celery 非同步任務 + Beat 定時取消 + RabbitMQ 切換體驗

## 暫時不需要實作
- 付款流程（訂單 status 只用 pending / cancelled / completed）
- 完整 logging / monitoring（Prometheus / Grafana 留給之後）
- OAuth 第三方登入
- RFC 9457 錯誤標準化

## 對 Claude 的要求
- 這是學習專案，解釋為什麼這樣做，不只是給程式碼
- 遇到我不熟的概念（尤其是 Celery 內部機制、Broker 差異）請主動說明
- 不要一次幫我做太多，讓我自己動手
- 不需要嚴守每個day的進度，可以跳
