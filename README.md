# 🐮 Low-Cost Adaptive Dairy Monitoring System (Smart Cow Collar MVP)

## Project Goal
To provide small-to-medium dairy farms with a **Subscription-Free, Low-Cost, and Transparent** alternative to expensive commercial monitoring solutions for early health and reproductive management.

---

## 💡 Key Commercial Differentiation

| Feature | Low-Cost MVP (This Project) | Commercial Products (e.g., JioGausamruddhi) |
| :--- | :--- | :--- |
| **Intelligence** | **Transparent Fusion Logic (Z-Score):** Clear, debuggable, personalized rules. | Proprietary **Black-Box AI/ML** models. |
| **Cost Model** | **Subscription-Free, Local-Run:** Eliminates continuous operational fees. | High upfront cost + mandatory **Monthly Subscriptions**. |
| **Key Value** | **Adaptive & Accessible:** Personalized detection based on each cow's historical data. | **Scalable & Robust:** Focus on large-herd deployment and guaranteed hardware. |

---

## 🧠 Core Intelligence: The Personalized Fusion Logic

The system's strength is its reliance on a **personalized, 7-day rolling baseline ($\mu$ and $\sigma$)** calculated for each cow, ensuring accurate detection relative to the animal's own normal behavior.

### 1. Early Illness Detection (Fusing Three Negative Anomalies)
Illness is flagged by the simultaneous drop in Rumination, Activity, AND a Temperature proxy:

> **ALERT: ILLNESS** IF $\mathbf{R}_{\text{Z-Score}} < \mathbf{-1.5}$ **AND** $\mathbf{A}_{\text{Z-Score}} < \mathbf{-1.0}$ **AND** $\mathbf{T}_{\text{Drop}} > 1.0^{\circ}\text{C}$

### 2. HEAT (Estrus) Detection (Fusing Two Related Anomalies)
Estrus is flagged by a high activity spike confirmed by reduced rumination, identifying the optimal breeding window:

> **ALERT: ESTRUS** IF $\mathbf{A}_{\text{Z-Score}} > \mathbf{+2.0}$ **AND** $\mathbf{R}_{\text{Z-Score}} < \mathbf{-0.5}$

---

## 🛠️ Project Execution Files

| File | Role | Description |
| :--- | :--- | :--- |
| **`data_generator.py`** | **Phase 1: Simulation** | Creates 10 days of synthetic data including illness and estrus events. |
| **`anomaly_detector.py`** | **Phase 2: Core Logic** | Calculates Z-Scores and applies the Illness/Estrus Fusion Rules. |
| **`dashboard.py`** | **Phase 3: Visualization** | Streamlit app displaying transparent charts (data vs. alert thresholds). |
| **`requirements.txt`** | **Setup** | Lists all Python dependencies (`pandas`, `streamlit`, etc.). |

---

## **Action Plan:**

1.  **Open the file:** `nano README.md`
2.  **Paste the text above.**
3.  **Save and Exit:** Press **Control + O**, then **Enter**, then **Control + X**.
4.  **Finalize `requirements.txt`:** Run `echo "pandas\nnumpy\nstreamlit\nplotly" > requirements.txt`
5.  **Go to GitHub** and upload your **7 final files**!
