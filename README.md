# 🥛 Milk Adulteration Detection Using Edge AI on STM32

An AI-powered embedded system for detecting milk adulteration using Machine Learning, STM32 microcontrollers, and STM32Cube.AI. The project focuses on deploying lightweight ML models on embedded hardware and evaluating their inference performance through UART communication.

---

## 1. Project Overview

Milk adulteration is a major food-quality and safety concern. Traditional laboratory testing can require additional time, equipment, and resources.

This project explores an Edge AI-based approach that analyzes milk quality parameters and identifies whether a milk sample is pure or adulterated.

The system uses Machine Learning models trained using milk-quality data and explores embedded deployment on two STM32 development boards:

- **NUCLEO-F401RE (STM32F401RE)**
- **NUCLEO-L476RG (STM32L476RG)**

The project includes data preprocessing, model training, model optimization, ONNX conversion, STM32Cube.AI integration, UART-based data communication, and performance evaluation.

## 2. Project Objectives

- Develop an ML-based milk adulteration classification system.
- Analyze nine milk-quality parameters.
- Classify pure milk and identify different adulterants.
- Train and compare multiple Machine Learning algorithms.
- Optimize models for embedded deployment.
- Convert compatible models into ONNX format.
- Integrate generated AI models with STM32Cube.AI.
- Implement UART communication between a computer and STM32.
- Measure inference latency and evaluate prediction results.
- Record prediction outputs in Excel for analysis.

## 3. Technologies Used

| Category | Technologies |
|---|---|
| Programming | Python, Embedded C |
| Machine Learning | Random Forest, SVM, Decision Tree, Gradient Boosting, MLP |
| Data Processing | Pandas, NumPy |
| ML Framework | Scikit-learn |
| Model Conversion | ONNX, skl2onnx |
| Embedded AI | STM32Cube.AI |
| Microcontrollers | STM32F401RE, STM32L476RG |
| Communication | UART, USART2 |
| Development | STM32CubeIDE, STM32CubeMX |
| Data Visualization | Matplotlib |
| Excel Logging | OpenPyXL |
| Serial Communication | PySerial |

## 4. Hardware Platforms

### Board 1: NUCLEO-F401RE

- Microcontroller: STM32F401RE
- ARM Cortex-M4 architecture
- Embedded C firmware
- UART-based communication
- Intended for embedded ML deployment and evaluation.

### Board 2: NUCLEO-L476RG

- Microcontroller: STM32L476RG
- ARM Cortex-M4 architecture
- STM32Cube.AI application template included in this repository
- Generated AI network files and runtime components
- Embedded inference integration resources.

**Note:** The repository includes an STM32L476RG AI application template and supporting F401RE/L476RG documentation. It does not include two complete, independently buildable STM32CubeIDE projects. Refer to the hardware deployment documentation before attempting to build either target.

## 5. Milk Quality Parameters

The legacy Machine Learning pipeline uses nine input features.

| No. | Feature | Description |
|---|---|---|
| 1 | pH | Milk acidity or alkalinity |
| 2 | Temperature_C | Milk temperature |
| 3 | Conductivity_mS_cm | Electrical conductivity |
| 4 | VOC_ppm | Volatile organic compounds |
| 5 | Fat_pct | Fat percentage |
| 6 | Protein_pct | Protein percentage |
| 7 | SNF_pct | Solids-Not-Fat percentage |
| 8 | Lactose_pct | Lactose percentage |
| 9 | Gravity | Specific gravity |

These features are supplied to the classification models to predict milk quality and adulterant category.

## 6. Classification Categories

The legacy pipeline includes two classification approaches.

### Binary Classification

- Pure
- Adulterated

### Eight-Class Classification

1. Pure
2. Water
3. Starch
4. Urea
5. Detergent
6. Formaldehyde
7. Maltodextrin
8. Sodium Bicarbonate

The eight-class model aims to identify the specific adulterant rather than simply reporting whether the sample is adulterated.

## 7. System Architecture

The project follows a machine-learning-to-embedded deployment workflow.

```text
             MILK QUALITY DATASET
                      |
                      v
              DATA PREPROCESSING
                      |
                      v
             FEATURE EXTRACTION
                 (9 FEATURES)
                      |
                      v
             MACHINE LEARNING
                MODEL TRAINING
                      |
                      v
              MODEL EVALUATION
                      |
                      v
             MODEL OPTIMIZATION
                      |
                      v
                ONNX EXPORT
                      |
                      v
               STM32Cube.AI
                      |
                      v
             GENERATED AI NETWORK
                      |
                      v
              STM32 MICROCONTROLLER
                /             \
               /               \
       NUCLEO-F401RE        NUCLEO-L476RG
               \               /
                \             /
                 UART OUTPUT
                      |
                      v
                HOST COMPUTER
                      |
             PYTHON UART LOGGER
                      |
                      v
                 EXCEL REPORT
```

The diagram represents the overall development and deployment workflow. The two boards are documented as target platforms; the included AI application template specifically targets STM32L476RG.

## 8. Machine Learning Workflow

### Step 1: Dataset Preparation

The legacy pipeline uses a milk adulteration dataset containing 1,000 samples and nine sensor-related features.

The preprocessing stage prepares input features and classification labels.

### Step 2: Data Preprocessing

- Load the dataset using Pandas.
- Inspect missing and invalid values.
- Extract the nine input features.
- Encode classification labels.
- Split the dataset into training and testing subsets.
- Apply scaling where required by the selected model.

### Step 3: Model Training

The project contains training scripts for multiple algorithms:

- Random Forest
- Support Vector Machine
- Decision Tree
- Extra Trees
- Gradient Boosting
- Logistic Regression
- Multi-Layer Perceptron

### Step 4: Model Evaluation

Models are evaluated using:

- Accuracy
- Precision
- Recall
- F1-score
- Confusion matrix
- Classification report

### Step 5: Model Optimization

The project contains additional scripts for model optimization, feature selection, integer-model conversion, and embedded-oriented model preparation.

### Step 6: ONNX Conversion

Compatible trained models are exported into ONNX format for further deployment workflows.

The repository includes ONNX models and scripts for model conversion and verification.

## 9. Edge AI Deployment

The STM32L476RG application template contains generated AI network files and STM32 AI runtime components.

Important files include:

- network.c
- network.h
- network_data.c
- network_data.h
- network_details.h
- network_weights.c
- app_x-cube-ai.c
- app_x-cube-ai.h
- app_config.h

These files support the integration of the generated AI network into an STM32 embedded application.

The STM32 AI runtime libraries and headers are also included in the application-template directory.

## 10. UART Communication

UART communication connects the host computer with the STM32 development board.

The host computer reads milk-quality samples and transmits the nine input parameters through a serial connection.

### Communication Configuration

| Parameter | Configuration |
|---|---|
| Interface | USART2 |
| Baud rate | 115200 |
| Data bits | 8 |
| Stop bits | 1 |
| Parity | None |
| Flow control | None |

### Data Communication Workflow

1. Python loads a milk dataset.
2. The program extracts nine feature values.
3. Values are converted into comma-separated text.
4. The PC sends the data to the STM32 using UART.
5. The embedded application receives the input.
6. The AI inference application processes the input.
7. The STM32 transmits the prediction.
8. Python receives and displays the prediction.
9. The output can be recorded in an Excel workbook.

Example input format:

```text
6.67,28.0,4.674,112.1,4.36,3.12,8.91,4.61,1.0302
```

The actual prediction response depends on the firmware implementation and the deployed model.

## 11. Performance Evaluation

The project contains evaluation resources for classification and embedded deployment.

### Machine Learning Evaluation

- Model comparison reports
- Confusion matrices
- Classification reports
- Feature importance
- Optimization results

### Embedded Evaluation

The UART pipeline supports recording:

- Sample number
- Input features
- Actual class
- STM32 predicted class
- Prediction match status
- Inference latency

### Excel-Based Results

The Python UART scripts support saving inference results to Excel for further analysis.

**Important:** Actual embedded accuracy, inference latency, power consumption, and energy measurements must be reported from the corresponding board experiments. Do not treat PC-side serial response time as pure MCU inference time.

## 12. Complete Repository Structure

```text
Milk_Adulteration_EdgeAI/
│
├── README.md
├── README_FIRST.txt
├── requirements_baseline.txt
│
├── 00_NEW_REALTIME_DATASET/
│   └── realtime data.xlsx
│
├── 01_LEGACY_9_FEATURE_PIPELINE/
│   │
│   ├── scripts/
│   │   ├── analyze_concentration.py
│   │   ├── analyze_milk_dataset.py
│   │   ├── compare_models.py
│   │   ├── train_8class.py
│   │   ├── train_milk_model.py
│   │   ├── train_two_stage.py
│   │   ├── optimize_8class.py
│   │   ├── optimize_stage1_stm32.py
│   │   ├── optimize_stage2.py
│   │   ├── milk_uart_excel_pipeline.py
│   │   ├── send_dataset.py
│   │   ├── stm32_uart_logger.py
│   │   ├── convert_milk_to_onnx.py
│   │   ├── convert_integer_milk_onnx.py
│   │   ├── verify_milk_onnx.py
│   │   ├── verify_integer_onnx.py
│   │   └── other model utilities
│   │
│   ├── src/
│   │   ├── preprocess_data.py
│   │   ├── train_models.py
│   │   ├── train_random_forest.py
│   │   ├── train_svc.py
│   │   ├── train_decision_tree.py
│   │   ├── train_extra_trees.py
│   │   ├── train_gradient_boosting.py
│   │   ├── train_logistic_regression.py
│   │   ├── train_mlp.py
│   │   ├── export_onnx.py
│   │   ├── profile_stm32.py
│   │   ├── plot_figures.py
│   │   └── generate_ieee_paper.py
│   │
│   ├── artifacts/
│   │   ├── trained ML models
│   │   ├── ONNX models
│   │   ├── model comparison results
│   │   ├── feature importance
│   │   ├── classification reports
│   │   ├── confusion matrices
│   │   └── optimization results
│   │
│   ├── data_processed/
│   │   ├── X_train.csv
│   │   ├── X_test.csv
│   │   ├── y_train.csv
│   │   ├── y_test.csv
│   │   ├── classes.json
│   │   └── scaler.json
│   │
│   ├── logs/
│   │   └── confusion_matrices/
│   │
│   └── run_pipeline.py
│
├── 02_STM32L476RG_AI_APPLICATION_TEMPLATE/
│   │
│   ├── AI/
│   │   └── App/
│   │       ├── app_config.h
│   │       ├── app_x-cube-ai.c
│   │       ├── app_x-cube-ai.h
│   │       ├── bsp_ai.h
│   │       ├── network_weights.c
│   │       ├── network_weights.h
│   │       ├── user_init.c
│   │       └── user_init.h
│   │
│   ├── ai_generated_network/
│   │   ├── network.c
│   │   ├── network.h
│   │   ├── network_data.c
│   │   ├── network_data.h
│   │   ├── network_details.h
│   │   └── network_generate_report.txt
│   │
│   ├── Middlewares/
│   │   └── ST/
│   │       └── AI/
│   │           ├── Inc/
│   │           ├── Lib/
│   │           └── Misc/
│   │
│   └── LICENSE.txt
│
├── 03_STM32_MAIN_AND_UART/
│   ├── main.c_reference_from_main_stm.txt
│   ├── send_dataset.py
│   ├── stm32_uart_logger.py
│   ├── milk_uart_excel_pipeline.py
│   ├── STM32_1000_live_results.txt
│   ├── Confusion_Matrix_and_STM32_UART_Documentation.md
│   ├── Confusion_Matrix_and_STM32_UART_Documentation.docx
│   ├── STM32_Milk_AI_End_to_End_Deployment_Report.docx
│   ├── STM32_Milk_AI_End_to_End_Deployment_Report.pdf
│   ├── STM32_F401RE_vs_L476RG_Professional_ML_Deployment_Study.docx
│   ├── STM32_F401RE_vs_L476RG_Professional_ML_Deployment_Study.pdf
│   └── Milk_Adulteration_ML_STM32_Report.pdf
│
├── ADULTRATED SNAP.jpeg
├── PURE SNAP.jpeg
│
└── requirements_baseline.txt
```

*The structure above is a simplified overview. Some artifact and middleware folders contain additional files.*

## 13. Installation and Setup

### Requirements

- Python 3.10 or later (use a compatible Python environment for the supplied scripts).
- Git
- Visual Studio Code or another Python IDE
- STM32CubeIDE
- STM32CubeMX
- STM32Cube.AI
- STM32 development board
- USB connection and serial terminal

### Clone Repository

```bash
git clone https://github.com/hemanthk20/Milk_Adulteration_EdgeAI.git

cd Milk_Adulteration_EdgeAI
```

### Create Virtual Environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

### Install Python Dependencies

```bash
pip install -r requirements_baseline.txt
```

For UART communication:

```bash
pip install pyserial
```

For ONNX conversion and inference:

```bash
pip install skl2onnx onnx onnxruntime
```

## 14. Running the Python Pipeline

The legacy pipeline includes a master runner:

```bash
python 01_LEGACY_9_FEATURE_PIPELINE/run_pipeline.py
```

Before execution, inspect the dataset path, feature list, target column, and dependencies in the individual scripts.

The scripts are retained as a legacy reference pipeline and are not guaranteed to be mutually compatible.

**Dataset separation is important:**

- The legacy pipeline uses the earlier 1,000-sample dataset with nine features.
- The new realtime workbook contains 969 rows and 536 columns, including 518 SPC spectral columns and an Ingredient target with six classes.
- The new realtime dataset has not yet been trained or validated using a dedicated pipeline.
- Do not run the legacy nine-feature scripts on the new realtime workbook without developing the appropriate preprocessing and training workflow.

## 15. UART Execution

Install the serial communication dependencies:

```bash
pip install pyserial pandas openpyxl
```

Configure the correct COM port in the UART Python script.

Example:

```python
import serial

ser = serial.Serial(
    port="COM3",
    baudrate=115200,
    timeout=2
)
```

Run the appropriate UART script after flashing compatible firmware to the target board.

```bash
python 03_STM32_MAIN_AND_UART/milk_uart_excel_pipeline.py
```

The exact firmware and host-side script must use matching input and output protocols.

## 16. Project Documentation

The repository includes the following supporting documents:

- Confusion Matrix and STM32 UART Documentation
- STM32 Milk AI End-to-End Deployment Report
- STM32F401RE vs STM32L476RG Professional ML Deployment Study
- Milk Adulteration ML STM32 Report
- STM32 live results reference

These documents provide additional information about model evaluation, embedded deployment, board comparison, and serial communication.

## 17. Current Package Limitations

The following limitations should be considered when reproducing the project:

1. The supplied package is a curated collection of source code, artifacts, reports, and AI application-template files.
2. It does not include a complete STM32CubeIDE project with `.ioc`, `.project`, `.cproject`, complete `Core/Src`, and HAL driver tree.
3. The L476RG AI template is available, but the F401RE complete application project is not included.
4. The new realtime dataset requires a separate training and validation pipeline.
5. Old model evaluation metrics must not be presented as results from the new realtime dataset.
6. Embedded performance results must be verified on the actual target hardware.

## 18. Future Improvements

- Develop a dedicated ML pipeline for the new realtime dataset.
- Investigate feature reduction for embedded deployment.
- Compare model accuracy and computational requirements.
- Complete model conversion and quantization.
- Integrate the final model into both STM32 target applications.
- Validate model output against the Python reference implementation.
- Measure MCU inference latency using a hardware timer.
- Measure power consumption and energy per inference.
- Improve UART error handling and data validation.
- Develop a real-time milk-quality monitoring interface.
- Evaluate the system using independently collected milk samples.

## 19. Applications

- Milk quality monitoring
- Food safety analysis
- Embedded Machine Learning
- Edge AI research
- Smart agriculture
- IoT-based quality monitoring
- Portable milk testing systems

## 20. Author

**Hemanth Kolagani**

B.Tech – Internet of Things

Project Domain: Artificial Intelligence | Machine Learning | Embedded Systems | Edge AI

GitHub: https://github.com/hemanthk20

---

## License

Refer to the individual software and STM32 AI runtime license files included in the repository. Add a root-level project license only after confirming the licensing of all included components.

---

**If you find this project interesting, consider giving the repository a star!**
