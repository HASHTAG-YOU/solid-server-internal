import os
import sys
import csv
import io


if __name__ == "__main__":
    if 0 != os.geteuid():
        print("[-] Please run as root")
        exit(0)

    if len(sys.argv) == 4:
        # Store default values
        csv_file = sys.argv[1]
        real_names = list()
        ids = list()
        real_name_col = int(sys.argv[2])
        id_col = int(sys.argv[3])

        # Read file and process
        print("[+] Processing file : " + csv_file)
        f = io.open(csv_file, mode="r", encoding="utf-8")
        reader = csv.reader(f, delimiter=",")

        # Iterate and parse csv
        for row in reader:
            ids.append(row[id_col].replace(" ", ""))
            real_names.append(row[real_name_col])

        # Show list of users
        for i in range(1, len(ids)):
            print("[" + str(i) + "] " + real_names[i] + " : " + ids[i])
        
        # Ask user for confirmation
        user_input = input("[?] Is this input correct ? (yes/no) : ")
        if user_input == "yes":

            # Ask which plan to generate with.
            plan = input("[?] Plan name ? (lite/many/big) : ")
            if plan not in ["lite", "many", "big"]:
                print("[-] Aborting")
                exit(0)

            # Generate users
            print("[+] Creating " + str(len(ids)) + " users with plan " + plan + "...")
            for i in range(1, len(ids)):
                cur_id = ids[i]
                cur_name = real_names[i]
                # print("sudo addSolidUser " + cur_id + " " + plan + " \"" + cur_name + "\"")
                os.system("sudo addSolidUser " + cur_id + " " + plan + " \"" + cur_name + "\"")

        else:
            print("[-] Aborting")
            exit(0)

    else:
        print("[-] Usage : sudo python3 process_csv.py filename real_name_col id_col")
        print("[+] Example : sudo python3 process_csv.py sysprog.csv 2 5")
