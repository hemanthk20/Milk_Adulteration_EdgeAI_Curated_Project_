"""
STM32 UART Data Sender & Receiver with Console & Excel Logging
==============================================================
Description:
    This script connects to an STM32 microcontroller via UART (serial port),
    sends data (interactive, automated loop, or sensor payload),
    reads incoming responses from the STM32, prints them in real-time
    to the console, and logs all communication to an Excel (.xlsx) file.

Dependencies:
    pip install pyserial pandas openpyxl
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
# CONFIGURATION SETTINGS
# ==============================================================================
# Update 'PORT' to match your STM32 ST-Link VCP / USB-UART COM port (e.g., 'COM3')
# If set to 'AUTO', the script attempts to auto-detect STMicroelectronics COM port.
PORT = "AUTO"          # e.g., "COM3", "COM4", or "AUTO"
BAUDRATE = 115200      # Match STM32 USART configuration (standard 115200)
TIMEOUT = 1.0          # Read timeout in seconds
LINE_TERMINATOR = "\n" # STM32 line ending: "\n", "\r\n", or ""

# Excel Log file path
DEFAULT_EXCEL_PATH = "stm32_uart_log.xlsx"
EXCEL_SHEET_NAME = "UART_Logs"

# ==============================================================================
# PORT DETECTION HELPER
# ==============================================================================
def detect_stm32_port():
    """Scans available serial ports and looks for ST-Link / STM32 devices."""
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        print("[!] No serial COM ports detected on this system.")
        return None

    print("\n--- Available COM Ports ---")
    stm_candidate = None
    for p in ports:
        desc = p.description or ""
        hwid = p.hwid or ""
        print(f"  * {p.device}: {desc} [{hwid}]")
        # ST-Link Virtual COM Port typical keywords
        if any(keyword in desc.lower() or keyword in hwid.lower() for keyword in ["stlink", "st-link", "stm", "ch340", "cp210"]):
            stm_candidate = p.device

    if stm_candidate:
        print(f"--> Auto-detected probable STM32 device on: {stm_candidate}")
        return stm_candidate
    return ports[0].device


# ==============================================================================
# EXCEL LOGGER CLASS
# ==============================================================================
class ExcelUARTLogger:
    """Handles thread-safe or sequential appending of UART transactions to an Excel sheet."""

    def __init__(self, filename=DEFAULT_EXCEL_PATH, sheet_name=EXCEL_SHEET_NAME):
        self.filename = filename
        self.sheet_name = sheet_name
        self.headers = [
            "Entry #",
            "Timestamp",
            "Direction",
            "Data Sent",
            "Data Received",
            "Round-Trip Time (ms)",
            "Status / Notes"
        ]
        self._init_excel_file()

    def _init_excel_file(self):
        """Creates the Excel file with styled header formatting if it doesn't exist."""
        if not os.path.exists(self.filename):
            wb = Workbook()
            ws = wb.active
            ws.title = self.sheet_name

            # Styling definitions
            header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid") # Dark Navy
            thin_border = Border(
                left=Side(style="thin", color="CCCCCC"),
                right=Side(style="thin", color="CCCCCC"),
                top=Side(style="thin", color="CCCCCC"),
                bottom=Side(style="thin", color="CCCCCC")
            )

            ws.append(self.headers)

            for col_idx, _ in enumerate(self.headers, start=1):
                cell = ws.cell(row=1, column=col_idx)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border = thin_border

            # Adjust column widths
            col_widths = [10, 22, 14, 28, 35, 22, 25]
            for i, width in enumerate(col_widths, start=1):
                ws.column_dimensions[get_column_letter(i)].width = width

            wb.save(self.filename)
            print(f"[+] Initialized new Excel log file: {os.path.abspath(self.filename)}")

    def log_entry(self, entry_num, direction, sent_data, recv_data, rtt_ms, notes=""):
        """Appends a new communication log row into the Excel sheet."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        
        row_data = [
            entry_num,
            timestamp,
            direction,
            sent_data,
            recv_data,
            round(rtt_ms, 2) if rtt_ms is not None else "-",
            notes
        ]

        try:
            wb = load_workbook(self.filename)
            if self.sheet_name in wb.sheetnames:
                ws = wb[self.sheet_name]
            else:
                ws = wb.create_sheet(title=self.sheet_name)
                ws.append(self.headers)

            ws.append(row_data)

            # Style the newly appended row
            last_row = ws.max_row
            status_fill = None
            if "ERR" in notes.upper() or "TIMEOUT" in notes.upper():
                status_fill = PatternFill(start_color="FFD2D2", end_color="FFD2D2", fill_type="solid") # soft red
            elif "OK" in notes.upper() or "SUCCESS" in notes.upper():
                status_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid") # soft green

            for col_idx in range(1, len(row_data) + 1):
                cell = ws.cell(row=last_row, column=col_idx)
                cell.font = Font(name="Calibri", size=10)
                cell.alignment = Alignment(horizontal="center" if col_idx in [1, 2, 6] else "left")
                if status_fill and col_idx == 7:
                    cell.fill = status_fill

            wb.save(self.filename)
        except Exception as e:
            print(f"[!] Warning: Failed to write to Excel ({e}). Check if the file is open in another program.")


# ==============================================================================
# MAIN UART COMMUNICATOR
# ==============================================================================
class STM32Communicator:
    """Manages serial connection, packet transmission, reception, and logging."""

    def __init__(self, port=PORT, baudrate=BAUDRATE, timeout=TIMEOUT, excel_path=DEFAULT_EXCEL_PATH):
        self.port = detect_stm32_port() if port == "AUTO" else port
        self.baudrate = baudrate
        self.timeout = timeout
        self.ser = None
        self.logger = ExcelUARTLogger(filename=excel_path)
        self.transaction_count = 0

    def connect(self):
        """Establishes serial communication with the STM32 board."""
        if not self.port:
            print("[ERROR] No valid serial port specified or detected.")
            return False

        print(f"\n[Connecting] Opening {self.port} at {self.baudrate} baud...")
        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=self.timeout
            )
            # Flush existing hardware buffers
            self.ser.reset_input_buffer()
            self.ser.reset_output_buffer()
            time.sleep(0.5) # Allow STM32 serial interface to stabilize
            print(f"[SUCCESS] Connected to STM32 on {self.port} (Baud: {self.baudrate}, 8N1)")
            return True
        except serial.SerialException as e:
            print(f"[ERROR] Could not open port {self.port}: {e}")
            return False

    def send_and_receive(self, message_str, wait_for_response=True):
        """
        Sends a string to the STM32, waits for a line-delimited response,
        prints formatted logs to the console, and logs to the Excel file.
        """
        if not self.ser or not self.ser.is_open:
            print("[ERROR] Serial port is not open.")
            return None

        self.transaction_count += 1
        entry_idx = self.transaction_count

        # Append newline terminator for STM32 line parsing
        payload_to_send = message_str + LINE_TERMINATOR
        start_time = time.time()
        
        # 1. Send data
        try:
            self.ser.write(payload_to_send.encode("utf-8"))
            self.ser.flush()
        except Exception as e:
            print(f"[ERROR] Write failed: {e}")
            self.logger.log_entry(entry_idx, "TX_FAIL", message_str, "", 0, f"Write Error: {e}")
            return None

        print(f"\n[{datetime.datetime.now().strftime('%H:%M:%S.%f')[:-3]}] TX >>> {message_str}")

        received_str = ""
        rtt_ms = 0.0
        status_note = "OK"

        # 2. Receive response
        if wait_for_response:
            try:
                # Read line until '\n' or timeout
                raw_bytes = self.ser.readline()
                rtt_ms = (time.time() - start_time) * 1000.0

                if raw_bytes:
                    received_str = raw_bytes.decode("utf-8", errors="replace").strip()
                    print(f"[{datetime.datetime.now().strftime('%H:%M:%S.%f')[:-3]}] RX <<< {received_str} (RTT: {rtt_ms:.1f} ms)")
                    status_note = "OK - Success"
                else:
                    received_str = "<NO RESPONSE / TIMEOUT>"
                    print(f"[{datetime.datetime.now().strftime('%H:%M:%S.%f')[:-3]}] RX <<< [TIMEOUT] No response within {self.timeout}s")
                    status_note = "TIMEOUT"
            except Exception as e:
                received_str = f"<READ_ERROR: {e}>"
                print(f"[ERROR] Read failed: {e}")
                status_note = f"Read Error: {e}"

        # 3. Log to Excel
        direction = "TX/RX" if wait_for_response else "TX_ONLY"
        self.logger.log_entry(
            entry_num=entry_idx,
            direction=direction,
            sent_data=message_str,
            recv_data=received_str,
            rtt_ms=rtt_ms,
            notes=status_note
        )

        return received_str

    def listen_continuous(self):
        """Continuously listens for incoming asynchronous data from STM32."""
        print("\n--- Listening for Incoming STM32 UART Data (Press Ctrl+C to Stop) ---")
        try:
            while True:
                if self.ser.in_waiting > 0:
                    raw_line = self.ser.readline()
                    text = raw_line.decode("utf-8", errors="replace").strip()
                    if text:
                        self.transaction_count += 1
                        ts = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
                        print(f"[{ts}] RX <<< {text}")
                        self.logger.log_entry(
                            entry_num=self.transaction_count,
                            direction="RX_ASYNC",
                            sent_data="-",
                            recv_data=text,
                            rtt_ms=0,
                            notes="Async Stream"
                        )
                time.sleep(0.01) # Low CPU usage sleep
        except KeyboardInterrupt:
            print("\n[Stopped] Continuous listening ended by user.")

    def close(self):
        """Closes the serial connection cleanly."""
        if self.ser and self.ser.is_open:
            self.ser.close()
            print(f"[Closed] Disconnected from {self.port}.")


# ==============================================================================
# MENU / INTERACTIVE INTERFACE
# ==============================================================================
def main():
    print("=" * 70)
    print("        STM32 UART COMMUNICATOR & EXCEL LOGGER")
    print("=" * 70)

    comm = STM32Communicator(port=PORT, baudrate=BAUDRATE, timeout=TIMEOUT)
    if not comm.connect():
        sys.exit(1)

    try:
        while True:
            print("\nSelect Operation:")
            print("  1. Send Custom String / Command")
            print("  2. Send Sample Milk Sensor Test Vector (9 features)")
            print("  3. Automated Stress / Loop Test (Send 5 packets)")
            print("  4. Listen Continuously (Incoming STM32 Stream)")
            print("  5. Exit")
            
            choice = input("Enter choice [1-5]: ").strip()

            if choice == "1":
                msg = input("Enter string/command to send: ").strip()
                if msg:
                    comm.send_and_receive(msg)

            elif choice == "2":
                # Sample sensor features vector: pH, Temp, Cond, VOC, Fat, Protein, SNF, Lactose, Gravity
                sample_features = "6.65,24.5,4.82,0.12,3.85,3.22,8.55,4.60,1.030"
                print(f"\nSending 9-feature sensor vector: {sample_features}")
                comm.send_and_receive(sample_features)

            elif choice == "3":
                count = 5
                print(f"\nStarting automated loop of {count} test transmissions...")
                for i in range(1, count + 1):
                    test_payload = f"PING_ID_{i}_{int(time.time())}"
                    comm.send_and_receive(test_payload)
                    time.sleep(0.5)
                print(f"[Done] Sent {count} test packets. Check {DEFAULT_EXCEL_PATH}.")

            elif choice == "4":
                comm.listen_continuous()

            elif choice == "5" or choice.lower() in ["exit", "q", "quit"]:
                print("Exiting...")
                break
            else:
                print("Invalid selection. Please choose 1, 2, 3, 4, or 5.")

    except KeyboardInterrupt:
        print("\nSession interrupted by user.")
    finally:
        comm.close()
        print(f"\n[Completed] Communication log saved to: {os.path.abspath(DEFAULT_EXCEL_PATH)}")


if __name__ == "__main__":
    main()
