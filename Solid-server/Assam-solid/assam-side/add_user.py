import subprocess
import os
import requests
import uuid
import argparse


# master_node_ip_addr = "http://172.25.244.138:5000/"  # For test cluster's master node.
# master_node_ip_addr = "http://127.0.0.1:5000/"  # For test purpose
master_node_ip_addr = "http://172.20.41.156:5000/"  # For solid 6 (The production cluster master node)
default_passwd = "M0b!leSys"


def generate_user(student_id, real_name="Unknown"):
    """
    A function that generates user with useradd.
    This will also set password to default password for the new created user.
    @param student_id: The student's id to set.
    @param real_name: The student's real name to set as finger info.
    """
    print("[+] Generating user : " + student_id)

    # Add user using useradd
    process = subprocess.Popen(["sudo", "useradd", "-ms", "/bin/bash", student_id],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")
    error = error.decode("utf-8")
    
    # Add user to ssh_users then make the user change password next time
    os.system("sudo adduser " + student_id + " ssh_users")
    os.system("sudo chfn -f \"" + real_name + "\" " + student_id)

    # If user is already existing, throw exception
    if "already exists" in error:
        raise OSError("User already exists")

    print("[+] Successfully added Assam user : " + student_id)

    # Set password to default password
    os.system("echo \'" + student_id + ":" + default_passwd + "\' | sudo chpasswd")
    os.system("sudo passwd --expire " + student_id)
    print("[+] Set default password for " + student_id)


def generate_pod(student_id, service_name, volume_size, nfs_server_ip,
                 docker_image, memory_limit, cpu_core_limit):
    """
    A function that generates pod using REST API that is hosted by master node.
    @param student_id: The student's id.
    @param service_name: The service's name that the pod will be running on.
    @param volume_size: The size of PV.
    @param nfs_server_ip: The IP address of NFS server (in our case it is nas)
    @param docker_image: The docker image
    @param memory_limit: The limit of memory size in GB.
    @param cpu_core_limit: The limit of cpu core size in core count.
    """
    uuid_str = str(uuid.uuid4())

    print("[+] Now generating pod...")

    json_data = {
                    "student_id": student_id,
                    "uuid_str": uuid_str,
                    "service_name": service_name,
                    "volume_size": volume_size,
                    "nfs_server_ip": nfs_server_ip,
                    "docker_image": docker_image,
                    "memory_limit": memory_limit,
                    "cpu_core_limit": cpu_core_limit
                }

    r = requests.post(master_node_ip_addr + "generate_user", json=json_data)
    if r.status_code == 200:
        external_ip = r.json()["ip"]
        new_port = r.json()["port"]
        set_ssh_settings(student_id, external_ip, new_port)
        print("[+] " + student_id + " 's port : " + str(new_port))
        print("[+] Successfully generated pod")
    else:
        print("[-] Failed to generate pod. Check Solid server's log")



def set_ssh_settings(student_id, external_ip, port):
    """
    A function that sets ssh settings for a single user.
    This function will do following things in order
    1. Generate a .bashrc and a script that should be executed when connection with SSH was found.
    2. Generate (replace placeholders) of assam2solid.cpp. This will generate SSH key and put the key into container.
    3. Compile new version of assam2solid.cpp.
    4. Then move the assam2solid-student_id into their diretory.
    @param student_id: The student id to process
    @param external_ip: The external IP that the user should SSH into.
    @param port: The port that the user should use SSH into.
    """
    print("[+] Setting default SSH setup")

    home_dir = "/home/" + student_id  # Store home directory

    print("[+] Writing bashrc for user : " + student_id)

    # This will generate .bashrc for the user
    # The .bashrc will figure out if this is SSH connection or not.
    # If this was SSH connection, this will execute assam2solid binary.
    ssh_expression = " if [[ -n $SSH_CONNECTION ]] ; then\n"
    ssh_expression += "./assam2solid-" + student_id + "\n"
    ssh_expression += "exit\n"
    ssh_expression += "fi\n"

    # Write .bashrc
    with open(home_dir + "/.bashrc", "a") as f:
        f.write(ssh_expression)
        f.close()

    # Open template assam2solid.cpp
    with open("./assam2solid.cpp", "r") as f:
        c_code = f.read()

    # Replace placeholders
    c_code = c_code.replace("%host_ip%", external_ip)
    c_code = c_code.replace("%host_port%", str(port))

    # Write assam2solid for student
    with open("assam2solid-" + student_id + ".cpp", "w") as f:
        f.write(c_code)
        f.close()

    # Compile the assam2solid file, then move it to the student's directory.
    os.system("g++ -o assam2solid-" + student_id + " assam2solid-" + student_id + ".cpp")
    os.system("mv ./assam2solid-" + student_id + " " + home_dir)
    os.remove("./assam2solid-" + student_id + ".cpp")

    # Let user know that it successfully was done!
    print("[+] Done writing bashrc for user : " + student_id)
    print("[+] Finished creating user : " + student_id)


def add_arguments(parser):
    """
    A function that adds arguments into the parser
    :param parser: the parser object that this script is using
    """
    required_args.add_argument("--student_id", "-si",  required=True,
                               help="The student_id to add user.")
    #required_args.add_argument("--service_name", "-sn", required=True,
    #                           help="The service name to add user into.")
    required_args.add_argument("--plan", "-p", required=True,
                               help="Which plan to set user as.")

    parser.add_argument("-vs", "--volume_size", required=False, default="10Gi",
                        help="The volume size of the container. Defaults to 10Gi")
    parser.add_argument("-ns", "--nfs_server", required=False, default="172.25.244.81",
                        help="The NFS server's ip to generate volume into.")
    parser.add_argument("-di", "--docker_image", required=False,
                        default="gooday2die/ubuntu_modified:latest",
                        help="The docker image to generate container with.")
    parser.add_argument("-ml", "--memory_limit", required=False,
                        default='2Gi',
                        help="Memory limit of the container")
    parser.add_argument("-cl", "--core_limit", required=False,
                        default="4",
                        help="CPU core count limit of the container.")
    parser.add_argument("-rn", "--real_name", required=False,
                        default="Unknown", help="The user's real name")


def process_args(arguments):
    """
    A function that processes arguments
    @param arguments: The dict object that needs to be used while generating the pod.
    """
    student_id = arguments["student_id"]
    plan = arguments["plan"]

    if plan == "lite":
        volume_size = "10Gi"
        core_limit = "2"
        memory_limit = "4Gi"
    elif plan == "many":
        volume_size = "10Gi"
        core_limit = "8"
        memory_limit = "10Gi"
    elif plan == "big":
        volume_size = "100Gi"
        core_limit = "16"
        memory_limit = "20Gi"
    elif plan == "custom":
        volume_size = arguments["volume_size"]
        memory_limit = arguments["memory_limit"]
        core_limit = arguments["core_limit"]
    else:
        print("[-] Unknown plan")

    service_name = "mse-open"
    nfs_server = arguments["nfs_server"]
    docker_image = arguments["docker_image"]
    real_name = arguments["real_name"]
    generate_user(student_id, real_name)
    generate_pod(student_id, service_name, volume_size, nfs_server, docker_image, memory_limit, core_limit)


if __name__ == "__main__":
    """
    The entry point of this script.
    Check internal document for usage of this script.
    """
    if 0 != os.geteuid():  # Check if user is root
        print("[-] Oops! Must be root to execute this script :(")
        exit(0)  # If this was not root, exit

    description_string = "Add user into Assam-Solid server cluster."

    parser = argparse.ArgumentParser(description=description_string)
    required_args = parser.add_argument_group('required arguments')
    add_arguments(parser)
    args = vars(parser.parse_args())
    process_args(args)
