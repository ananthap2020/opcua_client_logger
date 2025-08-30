import time
import csv
import os
from datetime import datetime, timezone
from opcua import Client


OPC_SERVER_URL = "opc.tcp://localhost:53530/OPCUA/SimulationServer"  # Change if using remote server
NODE_IDS = [
    "ns=3;i=1007",  
    "ns=3;i=1001",  
    "ns=3;i=1002",  
    "ns=3;i=1003",  
    "ns=3;i=1004",  
    "ns=3;i=1005",  
    "ns=3;i=1006",   
    "ns=3;i=1001",  
    "ns=3;i=1002",  
    "ns=3;i=1007" 
]

OUTPUT_DIR = "logs"
INTERVAL = 60  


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


            logfile = get_current_logfile()
            write_header_if_new(logfile)


            values = []
            for node_id in NODE_IDS:
                try:
                    node = client.get_node(node_id)
                    value = node.get_value()
                    values.append(value)
                except Exception as e:
                    print(f"Error reading {node_id}: {e}")
                    values.append("N/A")


            row = [now.strftime("%H:%M:%S"), epoch_time] + values


            with open(logfile, mode="a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(row)

            print(f"[{now}] Logged data: {values}")


            time.sleep(INTERVAL)

    except Exception as e:
        print("Error:", e)

    finally:
        client.disconnect()
        print("Disconnected from OPC UA server.")


if __name__ == "__main__":
    main()
