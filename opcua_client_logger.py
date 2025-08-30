import time
import csv
import os
from datetime import datetime, timezone
from opcua import Client

# ==============================
# OPC UA Client Configuration
# ==============================
OPC_SERVER_URL = "opc.tcp://localhost:53530/OPCUA/SimulationServer"  # Change if using remote server
NODE_IDS = [
    "ns=3;i=1007",  # Constant
    "ns=3;i=1001",  # Counter
    "ns=3;i=1002",  # Random
    "ns=3;i=1003",  # Sawtooth
    "ns=3;i=1004",  # Sinusoid
    "ns=3;i=1005",  # Square
    "ns=3;i=1006",   # Triangle
    "ns=3;i=1001",  # Counter (duplicate to reach 10 tags)
    "ns=3;i=1002",  # Random (duplicate to reach 10 tags)
    "ns=3;i=1007" 
]

OUTPUT_DIR = "logs"  # Directory where CSV files will be stored
INTERVAL = 60  # Seconds between reads (1 minute)


def get_current_logfile():
    """Generate filename based on current hour."""
    now = datetime.now()
    filename = f"OPC_Log_{now.strftime('%Y-%m-%d_%H')}.csv"
    return os.path.join(OUTPUT_DIR, filename)


def write_header_if_new(file_path):
    """Write header if file is newly created."""
    if not os.path.exists(file_path):
        with open(file_path, mode="w", newline="") as f:
            writer = csv.writer(f)
            header = ["Timestamp", "EpochTimeUTC"] + [f"Tag{i+1}" for i in range(10)]
            writer.writerow(header)


def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    client = Client(OPC_SERVER_URL)

    try:
        print(f"Connecting to OPC UA server at {OPC_SERVER_URL}...")
        client.connect()
        print("Connected successfully!")

        while True:
            now = datetime.now()
            epoch_time = int(datetime.now(timezone.utc).timestamp())

            # Ensure correct logfile for current hour
            logfile = get_current_logfile()
            write_header_if_new(logfile)

            # Read all 10 tag values
            values = []
            for node_id in NODE_IDS:
                try:
                    node = client.get_node(node_id)
                    value = node.get_value()
                    values.append(value)
                except Exception as e:
                    print(f"Error reading {node_id}: {e}")
                    values.append("N/A")

            # Prepare row
            row = [now.strftime("%H:%M:%S"), epoch_time] + values

            # Write row to CSV
            with open(logfile, mode="a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(row)

            print(f"[{now}] Logged data: {values}")

            # Wait for next interval
            time.sleep(INTERVAL)

    except Exception as e:
        print("Error:", e)

    finally:
        client.disconnect()
        print("Disconnected from OPC UA server.")


if __name__ == "__main__":
    main()