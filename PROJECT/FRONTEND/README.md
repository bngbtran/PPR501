# Hướng dẫn clone và commit code

## 1. Clone repo về máy

```bash
git clone https://github.com/bngbtran/Traffic-Monitoring-FrontEnd.git
cd traffic-monitoring-frontend
```
Cài các dependencies:

```
npm install
```

Chạy dự án local:

```
npm run dev
```

Thư viện Chart

```
https://sakai.primevue.org/uikit/charts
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


### Bước 1: Chạy Frontend

```powershell
# Terminal 2 - Frontend
cd g:\HRMTs\MSI-AI\Traffic-Monitoring-FrontEnd

# Install dependencies (chỉ lần đầu)
npm install

# Chạy dev server
npm run dev
```

### Bước 2: Truy cập ứng dụng

- **Frontend:** http://localhost:5173 (Vite dev server)
- **Live Camera:** http://localhost:5173/live-camera
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
