# Hướng dẫn clone và commit code

## 1. Clone repo về máy

```bash
git clone https://github.com/bngbtran/Traffic-Monitoring-BackEnd.git
cd traffic-monitoring-backend
```

---

## 2. Quy ước commit / push code

### 2.1. Nhánh làm việc

* Checkout ra **nhánh riêng của mình**.
* Quy tắc đặt tên nhánh:

```
tên/tên-nhánh
```

**Ví dụ:**

```
tranbnb/chart-logic
```

### 2.2. Commit code

* Luôn commit trên **nhánh của mình**.
* Quy tắc đặt message commit:

```
type: description
```

**Ví dụ:**

```
feat: Add new chart
fix: Correct chart rendering bug
```

#### Các type commit chính

| Type | Khi nào dùng                               |
| ---- | ------------------------------------------ |
| feat | Khi implement một **function mới**         |
| fix  | Khi **sửa bug** hoặc chỉnh sửa file có sẵn |

### 2.3. Push code

* Push nhánh của mình lên remote:

```bash
git push origin <tên-nhánh-của-mình>
```

* Message khi push **giống commit message**.

### 2.4. Merge request (MR)

* Sau khi push, **tạo MR (Merge Request)** để merge vào `main`.

---

# Quick Start Guide - Local Development

### Bước 1: Chạy Backend

```powershell
# Terminal 1 - Backend
cd g:\HRMTs\MSI-AI\Traffic-Monitoring-BackEnd

# Đảm bảo dependencies đã cài
pip install -r requirements.txt

# Chạy server
uvicorn app.main:app --host 0.0.0.0 --port 8000
```