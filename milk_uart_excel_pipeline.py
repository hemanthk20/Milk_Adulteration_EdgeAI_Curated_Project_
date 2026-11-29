"""
Step-by-Step Milk Adulteration STM32 UART Telemetry & Excel Logger
==================================================================
Sends 9-feature sensor rows from 'milk_adulteration_dataset_1000.csv'
to STM32 over UART, captures STM32 inference output, prints live
status to the console, and logs results to 'milk_stm32_predictions.xlsx'.
"""

import os
import sys
import time
import datetime
import serial
import serial.tools.list_ports
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ==============================================================================
# CONFIGURATION
# ==============================================================================
COM_PORT = "AUTO"            # "AUTO" or specify e.g. "COM3"
BAUDRATE = 115200            # Standard STM32 USART2 baudrate
TIMEOUT_SEC = 2.0            # Max wait time for STM32 response
CSV_DATASET = "milk_adulteration_dataset_1000.csv"
OUTPUT_EXCEL = "milk_stm32_predictions.xlsx"

# The 9 sensor features deployed to STM32
FEATURE_COLUMNS = [
    "pH",
    "Temperature_C",
    "Conductivity_mS_cm",
    "VOC_ppm",
    "Fat_pct",
    "Protein_pct",
    "SNF_pct",
    "Lactose_pct",
    "Gravity"
]


# ==============================================================================
# STEP 1: AUTO-DETECT SERIAL PORT
# ==============================================================================
def find_stm32_port():
    """Detects available COM ports and searches for ST-Link / USB-UART."""
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        print("[!] No COM ports detected. Connect STM32 USB cable.")
        return None

    print("\n--- Detected Serial Ports ---")
    detected = None
    for p in ports:
        desc = p.description or ""
        print(f"  * {p.device}: {desc}")
        if any(keyword in desc.lower() for keyword in ["stlink", "st-link", "stm", "ch340", "cp210"]):
            detected = p.device

    chosen = detected if detected else ports[0].device
    print(f"[Selected Port] --> {chosen}")
    return chosen


# ==============================================================================
# STEP 2: EXCEL INITIALIZATION & STYLING
# ==============================================================================
def init_excel_sheet(filepath):
    """Initializes a formatted Excel workbook with professional styling."""
    if os.path.exists(filepath):
        return

    wb = Workbook()
    ws = wb.active
    ws.title = "Milk_Inference_Logs"

    headers = [
        "Sample #",
        "Sample ID",
        "Timestamp",
        "Sensor Features (CSV Payload)",
        "Actual Class (Dataset)",
        "STM32 Predicted Class",
        "Match Result",
        "Latency (ms)"
    ]
    ws.append(headers)

    # Style Header
    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid") # Dark Navy
    header_font = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9")
    )

    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    # Column widths
    widths = [10, 14, 22, 45, 20, 22, 14, 14]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    wb.save(filepath)
    print(f"[+] Initialized Excel file: {os.path.abspath(filepath)}")


# ==============================================================================
# STEP 3: APPEND ENTRY TO EXCEL
# ==============================================================================
def log_to_excel(filepath, sample_num, sample_id, features_str, actual_cls, pred_cls, latency_ms):
    """Appends a single sample's telemetry record to the Excel file."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    match_status = "CORRECT" if str(actual_cls).strip().lower() == str(pred_cls).strip().lower() else "MISMATCH"

    row = [
        sample_num,
        sample_id,
        timestamp,
        features_str,
        actual_cls,
        pred_cls,
        match_status,
        round(latency_ms, 2)
    ]

    try:
        wb = load_workbook(filepath)
        ws = wb["Milk_Inference_Logs"]
        ws.append(row)

        last_row = ws.max_row
        # Color match result
        match_cell = ws.cell(row=last_row, column=7)
        if match_status == "CORRECT":
            match_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid") # soft green
            match_cell.font = Font(name="Segoe UI", size=9, bold=True, color="006100")
        else:
            match_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid") # soft red
            match_cell.font = Font(name="Segoe UI", size=9, bold=True, color="9C0006")

        # Basic font for data
        for c in range(1, 9):
            ws.cell(row=last_row, column=c).font = Font(name="Segoe UI", size=9)

        wb.save(filepath)
    except Exception as e:
        print(f"[!] Warning: Could not write row to Excel ({e})")


# ==============================================================================
# STEP 4: RUN UART COMMUNICATION PIPELINE
# ==============================================================================
def run_pipeline(num_samples=10):
    print("=" * 75)
    print("      MILK ADULTERATION - STM32 UART TELEMETRY & EXCEL LOGGER")
    print("=" * 75)

    # 1. Load Milk Dataset
    if not os.path.exists(CSV_DATASET):
        print(f"[ERROR] Dataset {CSV_DATASET} not found.")
        return

    df = pd.read_csv(CSV_DATASET)
    print(f"[+] Loaded dataset: {CSV_DATASET} ({len(df)} samples)")

    # 2. Setup Excel
    init_excel_sheet(OUTPUT_EXCEL)

    # 3. Setup Serial Port
    port = find_stm32_port() if COM_PORT == "AUTO" else COM_PORT
    if not port:
        return

    print(f"\n[Opening Port] Connecting to {port} @ {BAUDRATE} baud...")
    try:
        ser = serial.Serial(port=port, baudrate=BAUDRATE, timeout=TIMEOUT_SEC)
        ser.reset_input_buffer()
        ser.reset_output_buffer()
        time.sleep(0.5) # Wait for STM32 reset/ready
        print(f"[Connected] Serial communication active on {port}.\n")
    except Exception as e:
        print(f"[ERROR] Failed to open serial port: {e}")
        return

    # 4. Stream samples to STM32
    print(f"--- Sending First {num_samples} Samples from Dataset to STM32 ---")
    print(f"{'#':<4} | {'Sample ID':<10} | {'Actual Class':<15} | {'STM32 Prediction':<18} | {'Latency':<9} | {'Match'}")
    print("-" * 75)

    try:
        for idx in range(min(num_samples, len(df))):
            row = df.iloc[idx]
            sample_id = row.get("Sample_ID", f"S_{idx+1}")
            actual_class = row.get("Adulterant_Type", row.get("Label", "Unknown"))

            # Format 9 features as comma-delimited string
            features = [str(round(row[f], 4)) for f in FEATURE_COLUMNS]
            payload = ",".join(features) + "\n"

            # Transmit to STM32
            start_time = time.time()
            ser.write(payload.encode("utf-8"))
            ser.flush()

            # Read response from STM32
            raw_rx = ser.readline()
            latency = (time.time() - start_time) * 1000.0

            if raw_rx:
                stm32_pred = raw_rx.decode("utf-8", errors="replace").strip()
            else:
                stm32_pred = "TIMEOUT"

            match_str = "OK" if str(actual_class).strip().lower() == str(stm32_pred).strip().lower() else "MISMATCH"

            # Print formatted row on console
            print(f"{idx+1:<4} | {sample_id:<10} | {actual_class:<15} | {stm32_pred:<18} | {latency:6.1f} ms | {match_str}")

            # Log to Excel
            log_to_excel(OUTPUT_EXCEL, idx+1, sample_id, payload.strip(), actual_class, stm32_pred, latency)

            time.sleep(0.2) # Small inter-packet delay

    except KeyboardInterrupt:
        print("\n[Halted] Stopped by user.")
    finally:
        ser.close()
        print("-" * 75)
        print(f"[Done] Communication finished.")
        print(f"[Excel Output] Saved to: {os.path.abspath(OUTPUT_EXCEL)}")


if __name__ == "__main__":
    # Specify how many samples to stream (e.g., 15)
    run_pipeline(num_samples=10)
