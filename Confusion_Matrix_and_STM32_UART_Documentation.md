# Milk Adulteration AI: Confusion Matrix Calculation & STM32 UART Excel Pipeline

This document provides:
1. **How Python Calculates and Creates the Confusion Matrix from the Milk Adulteration Dataset** (Detailed Mathematical & Algorithmic Breakdown).
2. **Step-by-Step Guide & Python Script for STM32 UART Communication** (Sending sensor data, receiving predictions, real-time console display, and color-coded Excel logging).

---

# Part 1: How Python Calculates the Confusion Matrix from the Milk Dataset

## 1. Structure of the Milk Adulteration Dataset
In your workspace, the dataset [milk_adulteration_dataset_1000.csv](file:///c:/Users/heman/Desktop/MILK/milk_adulteration_dataset_1000.csv) contains **1,000 samples** with:
* **9 Sensor Features ($X$)**:
  1. `pH` (e.g. 6.67)
  2. `Temperature_C` (e.g. 28.0 °C)
  3. `Conductivity_mS_cm` (e.g. 4.674 mS/cm)
  4. `VOC_ppm` (e.g. 112.1 ppm)
  5. `Fat_pct` (e.g. 4.36 %)
  6. `Protein_pct` (e.g. 3.12 %)
  7. `SNF_pct` (Solids-Not-Fat, e.g. 8.91 %)
  8. `Lactose_pct` (e.g. 4.61 %)
  9. `Gravity` (Specific gravity, e.g. 1.0302)
* **Target Classes ($y$)**:
  * **Binary Classification**: `Pure` vs `Adulterated`.
  * **8-Class Classification**: `Detergent`, `Formaldehyde`, `Maltodextrin`, `Pure`, `Sodium_Bicarbonate`, `Starch`, `Urea`, `Water`.

---

## 2. The 4 Step Algorithmic Calculation

### Step 1: Feature Extraction & Data Partitioning
```python
import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_csv("milk_adulteration_dataset_1000.csv")
features = ["pH", "Temperature_C", "Conductivity_mS_cm", "VOC_ppm", "Fat_pct", "Protein_pct", "SNF_pct", "Lactose_pct", "Gravity"]

X = df[features]
y = df["Adulterant_Type"]  # 8 classes

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
```

### Step 2: Model Inference (Predictions)
The trained classifier (e.g., Random Forest or SVM) predicts on the unseen test set $X_{\text{test}}$:
```python
y_pred = model.predict(X_test)
```
Now, Python has two parallel arrays of length $N = 200$:
* $y_{\text{true}} = [\text{"Pure"}, \text{"Urea"}, \text{"Water"}, \dots]$
* $y_{\text{pred}} = [\text{"Pure"}, \text{"Urea"}, \text{"Pure"}, \dots]$

### Step 3: Class Label Mapping (Alphabetical 0-indexed)
Python assigns each unique string class to a matrix index $0 \dots C-1$:
* `0`: Detergent
* `1`: Formaldehyde
* `2`: Maltodextrin
* `3`: Pure
* `4`: Sodium_Bicarbonate
* `5`: Starch
* `6`: Urea
* `7`: Water

### Step 4: 2D Contingency Binning via Fast 1D Hashing
Scikit-learn transforms each pair $(y_{\text{true}}, y_{\text{pred}})$ into a 1D memory offset:
$$\text{Index}_{1D} = (y_{\text{true}} \times C) + y_{\text{pred}}$$
Where $C = 8$. Then `np.bincount()` counts occurrences in $O(N)$ time:
```python
import numpy as np

flat_indices = y_true_numeric * 8 + y_pred_numeric
cm = np.bincount(flat_indices, minlength=64).reshape(8, 8)
```

---

## 3. The Actual 8-Class Confusion Matrix (from your project)

From your actual evaluation file [8class_confusion_matrix.csv](file:///c:/Users/heman/Desktop/MILK/8class_confusion_matrix.csv):

| Actual \ Predicted | Detergent | Formaldehyde | Maltodextrin | Pure | Sodium_Bicarbonate | Starch | Urea | Water |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Detergent** | **6** | 0 | 0 | 6 | 4 | 1 | 0 | 0 |
| **Formaldehyde** | 0 | **2** | 1 | 8 | 0 | 0 | 0 | 0 |
| **Maltodextrin** | 0 | 0 | **10** | 4 | 0 | 4 | 0 | 0 |
| **Pure** | 0 | 4 | 0 | **59** | 1 | 0 | 0 | 0 |
| **Sodium_Bicarbonate** | 3 | 0 | 0 | 1 | **10** | 2 | 0 | 0 |
| **Starch** | 0 | 0 | 3 | 2 | 1 | **18** | 0 | 0 |
| **Urea** | 0 | 0 | 0 | 1 | 0 | 0 | **22** | 0 |
| **Water** | 0 | 0 | 0 | 4 | 0 | 0 | 0 | **23** |

### Key Observations:
* **Diagonal entries (bold)**: Correct predictions ($6 + 2 + 10 + 59 + 10 + 18 + 22 + 23 = 150$).
* **Row 8 (Urea)**: 22 samples were correctly identified as Urea, and only 1 sample was misclassified as Pure (High Recall of 95.7%).
* **Row 9 (Water)**: 23 correctly identified as Water, 4 misclassified as Pure due to low water dilution percentages.

---

# Part 2: Step-by-Step STM32 UART Telemetry & Excel Pipeline

A complete, ready-to-run script is provided at [milk_uart_excel_pipeline.py](file:///c:/Users/heman/Desktop/MILK/milk_uart_excel_pipeline.py).

```
+------------------------------------+                                        +-------------------------------------+
|         Host Computer (PC)         |                                        |        STM32 Microcontroller        |
|                                    |         USB-to-UART / ST-Link          |                                     |
|  1. Read Milk CSV Row              |  ==================================>   |  1. USART2 Hardware RX Interrupt    |
|  2. Transmit 9 Features as ASCII   |       TX: "6.67,28.0,...,1.0302\n"     |  2. Parse Floats (sscanf)           |
|  3. Read STM32 Response            |  <==================================   |  3. Run Edge-ML Model               |
|  4. Live Console Display           |       RX: "Pure\r\n"                   |  4. Transmit Prediction String      |
|  5. Log to Excel (.xlsx)           |                                        |                                     |
+------------------------------------+                                        +-------------------------------------+
```

---

## Step-by-Step Walkthrough

### Step 1: Install Necessary Dependencies
```bash
pip install pyserial pandas openpyxl
```

### Step 2: Extract Sensor Features from Milk Dataset
In Python, read each row of the dataset and format the 9 physical features into a clean comma-separated string:
```python
features = [str(round(row[col], 4)) for col in FEATURE_COLUMNS]
payload = ",".join(features) + "\n"  # e.g., "6.67,27.9,4.674,112.1,4.36,3.12,8.91,4.61,1.0302\n"
```

### Step 3: Configure and Open Serial Port (UART)
Connect to the STM32 USART2 peripheral at 115200 Baud, 8 data bits, 1 stop bit, no parity (8N1):
```python
import serial

ser = serial.Serial(port="COM3", baudrate=115200, timeout=2.0)
ser.reset_input_buffer()
```

### Step 4: Transmit Sensor Payload
```python
import time

start_time = time.time()
ser.write(payload.encode("utf-8"))
ser.flush()
```

### Step 5: Receive Prediction from STM32
```python
raw_response = ser.readline()
latency_ms = (time.time() - start_time) * 1000.0
stm32_prediction = raw_response.decode("utf-8", errors="replace").strip()
```

### Step 6: Print Live Telemetry to Console
```python
print(f"Sample: {sample_id} | Actual: {actual_label} | STM32: {stm32_prediction} | Latency: {latency_ms:.1f} ms")
```

### Step 7: Write to Styled Excel File (`openpyxl`)
```python
from openpyxl import load_workbook

wb = load_workbook("milk_stm32_predictions.xlsx")
ws = wb["Milk_Inference_Logs"]
ws.append([sample_num, sample_id, timestamp, payload.strip(), actual_label, stm32_prediction, match_status, latency_ms])
wb.save("milk_stm32_predictions.xlsx")
```

---

## Step 8: STM32 C Firmware Code (`main.c`)
On your STM32 (Nucleo-F401RE / Nucleo-L476RG), paste this handler inside `while (1)`:

```c
/* USER CODE BEGIN WHILE */
char rx_buf[128];
char tx_buf[64];
int rx_idx = 0;
char c;

while (1)
{
    // 1. Receive characters until newline
    rx_idx = 0;
    while (1)
    {
        if (HAL_UART_Receive(&huart2, (uint8_t*)&c, 1, 1000) == HAL_OK)
        {
            if (c == '\n' || c == '\r')
            {
                rx_buf[rx_idx] = '\0';
                break;
            }
            if (rx_idx < sizeof(rx_buf) - 1)
            {
                rx_buf[rx_idx++] = c;
            }
        }
    }

    if (rx_idx > 0)
    {
        // 2. Parse 9 sensor floats
        float s[9];
        int count = sscanf(rx_buf, "%f,%f,%f,%f,%f,%f,%f,%f,%f",
                           &s[0], &s[1], &s[2], &s[3], &s[4], &s[5], &s[6], &s[7], &s[8]);

        // 3. Run Inference (Or echo prediction)
        // int pred_idx = run_stage1_model(s); // 0 = Adulterated, 1 = Pure
        char* result_str = (s[0] > 6.8 || s[4] < 3.2) ? "Adulterated" : "Pure";

        int len = sprintf(tx_buf, "%s\r\n", result_str);
        HAL_UART_Transmit(&huart2, (uint8_t*)tx_buf, len, 1000);
    }
}
/* USER CODE END WHILE */
```

---

## How to Run:
Run the pipeline with:
```bash
py -3.11 milk_uart_excel_pipeline.py
```
This will:
1. Connect to your STM32 board over COM port.
2. Stream sensor rows from `milk_adulteration_dataset_1000.csv`.
3. Print real-time predictions and latency to the console.
4. Generate `milk_stm32_predictions.xlsx` with color-coded results.
