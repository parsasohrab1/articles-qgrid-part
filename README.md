# articles-qgrid-part
```markdown
# aeticles-qgrid-part.md

## SRS — کیوگرید: تقسیم شبکه‌ی برق با QAOA

### 1. Introduction
- **Purpose:** تعریف چارچوبی برای مقایسه‌ی QAOA با روش‌های کلاسیک (greedy، spectral) در تقسیم شبکه‌ی برق به دو جزیره (MaxCut وزنی) روی توپولوژی‌های IEEE.
- **Scope:** شبیه‌سازی دقیق QAOA برای شبکه‌های تا ۱۴ باس، با معیار کیفیت تقسیم و منابع کوانتومی مصرفی.
- **Definitions:** QAOA، MaxCut، bisection، approximation ratio، IEEE 14-bus.

### 2. Overall Description
- **Product Functions:** بارگذاری گراف شبکه، فرموله‌سازی MaxCut، اجرای QAOA (p=1..3)، اجرای greedy و spectral، محاسبه‌ی نسبت تقریب، گزارش مقایسه‌ای.
- **User Characteristics:** پژوهشگر بهینه‌سازی کوانتومی یا مهندس برق با دانش پایتون.
- **Constraints:** شبیه‌سازی دقیق (statevector) برای تعداد کیوبیت محدود؛ بدون سخت‌افزار کوانتومی.
- **Assumptions:** شبکه به‌صورت گراف وزن‌دار بدون جهت نمایش داده می‌شود.

### 3. Specific Requirements
- **Functional:**
  - FR-01: بارگذاری گراف از فایل edge list (source, target, weight).
  - FR-02: ساخت هامیلتونی MaxCut برای گراف.
  - FR-03: اجرای QAOA با عمق p و بهینه‌سازی پارامترها (مثلاً COBYLA).
  - FR-04: اجرای الگوریتم greedy و spectral bisection.
  - FR-05: محاسبه‌ی نسبت تقریب (QAOA / بهترین شناخته‌شده) و ثبت منابع (تعداد کیوبیت، عمق مدار).
  - FR-06: تولید جدول مقایسه‌ای و نمودار (اختیاری).
- **External Interfaces:** ورودی edge list؛ خروجی CSV با متریک‌ها.
- **Performance:** اجرای QAOA با p=3 روی ۱۴ کیوبیت در کمتر از ۱ دقیقه.
- **Design Constraints:** پایتون، NumPy، SciPy؛ در صورت امکان استفاده از Qiskit یا PennyLane.

### 4. قابلیت ثبت اختراع و نوآوری پیشنهادی
- **ارزیابی اولیه:** قابلیت ثبت اختراع **پایین**. QAOA برای islanding شبکه‌ی برق موضوع فعالی در ادبیات و پتنت‌ها است.
- **نوآوری پیشنهادی برای SRS:** افزودن **«پس‌پردازش ساختاریافته با قید تعادل تولید-مصرف»** به‌عنوان یک گام فنی که خروجی QAOA را به یک تقسیم عملیاتی معتبر تبدیل می‌کند. ادعای بالقوه: «روش ترکیبی که در آن QAOA یک راه‌حل اولیه تولید می‌کند و سپس یک الگوریتم ترمیم گراف (graph repair) با قیدهای فیزیکی، تقسیم نهایی را اصلاح می‌کند.» اما با توجه به پیشینه‌ی موجود، ثبت اختراع همچنان بعید است.
- **اقدام لازم:** SRS را به‌عنوان یک **بنچمارک شفاف** طراحی کنید و از ادعای ثبت اختراع صرف‌نظر کنید.

---

## پیوست: کد تولید داده مصنوعی

```python
#!/usr/bin/env python3
"""تولید گراف‌های شبکه برق مصنوعی (شبیه IEEE) برای QGrid-Part."""
import numpy as np
import os

def random_power_graph(n_nodes=14, edge_prob=0.25, seed=42):
    rng = np.random.default_rng(seed)
    edges = []
    edge_set = set()
    for i in range(n_nodes):
        for j in range(i + 1, n_nodes):
            if rng.random() < edge_prob:
                w = float(rng.uniform(1, 10))  # وزن خط
                edges.append((i, j, w))
                edge_set.add((i, j))

    # تضمین اتصال: اتصال زنجیره‌ای
    for i in range(n_nodes - 1):
        if (i, i + 1) not in edge_set:
            w = float(rng.uniform(1, 10))
            edges.append((i, i + 1, w))
            edge_set.add((i, i + 1))
    return edges

if __name__ == "__main__":
    out_dir = "data/qgrid"
    os.makedirs(out_dir, exist_ok=True)
    for n in [14, 30, 57]:
        edges = random_power_graph(n_nodes=n, edge_prob=0.2, seed=300 + n)
        with open(f"{out_dir}/graph_{n}bus.csv", "w") as f:
            f.write("source,target,weight\n")
            for u, v, w in edges:
                f.write(f"{u},{v},{w:.4f}\n")
    print(f"گراف‌های شبکه در {out_dir} تولید شد.")
