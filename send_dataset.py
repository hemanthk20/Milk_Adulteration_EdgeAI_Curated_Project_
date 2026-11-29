import csv
import serial
import time

PORT = "COM8"
BAUDRATE = 115200
CSV_FILE = "milk_adulteration_dataset_1000.csv"
RESULT_FILE = "STM32_1000_live_results.txt"

DONE_TIMEOUT = 20
RETRY_COUNT = 2

# ---------------------------------------------------------
# READ DATASET
# ---------------------------------------------------------

with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

# ---------------------------------------------------------
# OPEN SERIAL
# ---------------------------------------------------------

ser = serial.Serial(
    PORT,
    BAUDRATE,
    timeout=0.2
)

time.sleep(2)
ser.reset_input_buffer()

log = open(RESULT_FILE, "w", encoding="utf-8")

print("=" * 70)
print("STM32 LIVE AI DATASET PROCESSING")
print("=" * 70)
print("TOTAL SAMPLES :", len(rows))
print("PORT          :", PORT)
print("BAUDRATE      :", BAUDRATE)
print("=" * 70)

completed = 0
failed = 0
failed_samples = []

# ---------------------------------------------------------
# PROCESS ALL SAMPLES
# ---------------------------------------------------------

for number, row in enumerate(rows, 1):

    sample_id = row["Sample_ID"]

    csv_line = ",".join([
        row["Sample_ID"],
        row["pH"],
        row["Temperature_C"],
        row["Conductivity_mS_cm"],
        row["VOC_ppm"],
        row["Fat_pct"],
        row["Protein_pct"],
        row["SNF_pct"],
        row["Lactose_pct"],
        row["Gravity"],
        row["Adulterant_Type"],
        row["Adulterant_Conc_pct"],
        row["Label"]
    ])

    print()
    print("=" * 70)
    print(f"SAMPLE {number}/{len(rows)} : {sample_id}")
    print("=" * 70)

    success = False

    # -----------------------------------------------------
    # TRY SAMPLE
    # -----------------------------------------------------

    for attempt in range(1, RETRY_COUNT + 1):

        if attempt > 1:
            print(
                f"Retrying {sample_id} "
                f"(attempt {attempt}/{RETRY_COUNT})..."
            )

            ser.reset_input_buffer()
            time.sleep(0.5)

        # Send sample
        ser.write(
            (csv_line + "\r\n").encode("utf-8")
        )
        ser.flush()

        response = ""
        start = time.time()

        # Wait for DONE
        while time.time() - start < DONE_TIMEOUT:

            data = ser.readline()

            if data:

                text = data.decode(
                    "utf-8",
                    errors="ignore"
                )

                print(text, end="")

                log.write(text)
                log.flush()

                response += text

                if "DONE" in response:

                    success = True
                    completed += 1

                    print()
                    print(f"[OK] {sample_id} completed")

                    break

            else:
                time.sleep(0.005)

        if success:
            break

        print()
        print(
            f"*** TIMEOUT for {sample_id} "
            f"(attempt {attempt}/{RETRY_COUNT}) ***"
        )

    # -----------------------------------------------------
    # FAILED SAMPLE
    # -----------------------------------------------------

    if not success:

        failed += 1
        failed_samples.append(sample_id)

        print()
        print(f"[SKIPPED] {sample_id}")
        print("Continuing with next sample...")
        print()

        # IMPORTANT:
        # Clear any old data before next sample.
        ser.reset_input_buffer()

        time.sleep(0.5)

        continue


# ---------------------------------------------------------
# FINAL SUMMARY
# ---------------------------------------------------------

print()
print("=" * 70)
print("1000 SAMPLE PROCESSING FINISHED")
print("=" * 70)

print("Total samples :", len(rows))
print("Completed     :", completed)
print("Failed        :", failed)
print("Remaining     :", len(rows) - completed)

if failed_samples:

    print()
    print("FAILED SAMPLE IDs:")

    for sample in failed_samples:
        print(" -", sample)

print("=" * 70)

log.write("\n")
log.write("=" * 70 + "\n")
log.write("FINAL SUMMARY\n")
log.write("=" * 70 + "\n")
log.write(f"Total samples : {len(rows)}\n")
log.write(f"Completed     : {completed}\n")
log.write(f"Failed        : {failed}\n")
log.write(f"Remaining     : {len(rows) - completed}\n")

if failed_samples:

    log.write("\nFAILED SAMPLE IDs:\n")

    for sample in failed_samples:
        log.write(f"{sample}\n")

log.close()
ser.close()

print()
print("Results saved to:")
print(RESULT_FILE)