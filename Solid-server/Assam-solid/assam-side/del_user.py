import requests
import os
import sys


master_node_ip_addr = "http://172.20.41.156:5000/"  # For solid 6


def del_user(student_id, service_name):
    """
    @param student_id: The student's id to remove user from the cluster and delete user
    @param service_name: The service's name to remove user from.
    """
    print("[+] Deleting user from solid server... (Might take a while)")
    r = requests.delete(master_node_ip_addr + "/delete_user", json={"student_id": student_id,
                                                                    "service_name": service_name})
    print("[+] Deleting user from assam server...")
    os.system("sudo deluser --remove-home " + student_id)  # This will delete user from assam server itself.
    if r.status_code == 200:
        print("[+] Successfully removed user from server.")
    else:
        print("[-] Could not remove user from server.")


if __name__ == "__main__":
    """
    The main entry for this code.
    Needs two arguments
    1. user_id
    2. service_name
    Example usage: sudo python3 del_user.py test_user test_service
    """
    if 0 != os.geteuid():  # Check if user is root.
        print("[-] Oops! Must be root to execute this script :(")
        exit(0)  # If this was not root, exit.

    if len(sys.argv) != 2:  # Check if arguments were valid.
        print("[-] Usage : sudo python3 del_user.py user_id")
    else:
        del_user(sys.argv[1], "mse-open")

    
