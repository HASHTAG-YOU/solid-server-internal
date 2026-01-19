import subprocess
import os
import time
import db


def create_student(student_id, uuid_str, service_name, port: int, volume_size, nfs_server_ip="172.25.244.81",
                     docker_image="gooday2die/ubuntu_modified:latest", memory_limit="2Gi", cpu_core_limit="2"):
    """
    A function that does following things.
    1. Generate mount path in NAS for PV storage.
    2. Generate PV according to the mount path that was generated.
    3. Generate PVC with the PV that was generate right before
    4. Generate Deployment pod for student
    5. kubectl patch the deployment pod and port into service.
    :param student_id: The student's id. (Example: isukim16)
    :param uuid_str: The UUID string to use when generating student's mount path
    :param service_name: The service that we are going to put pod into.
    :param port: The port of the student's pod SSH server.
    :param volume_size: The volume size that is allocated to the user.
    :param nfs_server_ip: The NFS (NAS)'s server IP.
    :param docker_image: The docker image to use
    :param memory_limit: The memory limit of the student's pod's RAM size.
    :param cpu_core_limit: The CPU core limit of the student's pod's count.
    :return: True if generating user was successful, false if any process failed.
    """
    pv_name = service_name + "-" + student_id + "-" + "pv"
    pvc_name = service_name + "-" + student_id + "-" + "pvc"

    print("[+] Now generating deployment pod for : " + student_id)

    # Generate directory in NAS 1.
    mount_path = "/volume1/kubernetes1/" + service_name + "/" + uuid_str

    try:
        generate_dir_nas(mount_path, nfs_server_ip, "admin", 2022)  # Generate directory in nas
        generate_volume(pv_name, mount_path, nfs_server_ip, volume_size)  # Generate PV
        generate_volume_claim(pvc_name, pv_name, volume_size)  # Generate PVC
        deploy_student(student_id, service_name, pvc_name, docker_image, memory_limit, cpu_core_limit)  # Deploy student

        # Apply new pod into service using kubectl path
        json_data = "{\"spec\":{\"ports\": [{\"name\": \"%s\", \"port\": %d, \"targetPort\": \"%s\"}]}}" % \
                    (student_id, port, student_id)
        process = subprocess.Popen(["kubectl", "patch", "service", service_name, "-p", json_data],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        output, error = process.communicate()
        output = output.decode("utf-8")
        if "patched" in output:
            print("[+] Successfully generated a new user : " + student_id + " / port : " + str(port))
            d = db.DB()
            d.add_user(student_id, uuid_str, port, service_name, nfs_server_ip, memory_limit, cpu_core_limit)
            d.close()
            return True
        else:
            print("[-] Could not generate user : " + student_id + " / port : " +
                  str(port) + " Please generate it manually.")
            return False
    except OSError as e:
        print("[-] Could not generate user : " + student_id)
        print("    Reason: " + str(e))
        return False


def delete_student(student_id, service_name):
    """
    A function that deletes a single student pod and all its pv and pvc.
    This function will NOT delete data on NAS.
    :param student_id: The student's id to delete.
    :param service_name: The service's name that the student is in.
    :return: True if deleting student is successful, False if not.
    """
    
    # Generate PV and PVC's name
    pv_name = service_name + "-" + student_id + "-" + "pv"
    pvc_name = service_name + "-" + student_id + "-" + "pvc"

    print("[+] Now deleting user deployment : " + student_id)

    try:
    
        # Check if student's name exists.
        process = subprocess.Popen(["kubectl", "get", "deployments"],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        output, error = process.communicate()
        output = output.decode("utf-8")

        if student_id not in output:  # When student has no deployment
            raise OSError("Student has no deployment : " + student_id)

        # Try deleting user's deployment
        process = subprocess.Popen(["kubectl", "delete", "deployment", student_id],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        output, error = process.communicate()
        output = output.decode("utf-8")

        print("[+] Deleted deployment for student : " + student_id)

        if "deleted" in output:
            delete_volume_claim(pvc_name)
            delete_volume(pv_name)
            print("[+] Successfully removed user : " + student_id)
            d = db.DB()
            d.remove_user(student_id, service_name)
            d.close()
            return True
        else:
            raise OSError("Could not delete deployment for student : " + student_id)
    except OSError as e:
        print("[-] Could not delete user : " + student_id)
        print("    Reason: " + str(e))
        return False
        


def generate_dir_nas(mount_path, server_ip, server_user, ssh_port=22):
    """
    A function that generates directory into nas that the pv will be mounted to.
    :param mount_path: The mount path to generate in NAS.
    :param server_ip: The IP of NAS.
    :param server_user: The user to generate folder with.
    :param ssh_port: The SSH port of NAS.
    :return: True if generating directory was successful, false if not.
    :raise: OSError when generating volume directory in NAS failed.
    """
    # mkdir with ssh
    subprocess.Popen(["ssh", "-p", str(ssh_port), server_user + "@" + server_ip, "mkdir -p " + mount_path],
                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    # check if mkdir was successful with ssh
    process = subprocess.Popen(["ssh", "-p", str(ssh_port), server_user + "@" + server_ip, "mkdir -p "
                                + mount_path + " | wc -l"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")

    if output != "0":
        print("[+] Generated mount directory in NAS : " + mount_path)
    else:
        raise OSError("Could not generate mount directory in NAS : " + mount_path)


def deploy_student(student_id, service_name, volume_claim_name, docker_image="gooday2die/ubuntu_modified:latest",
                   memory_limit="2Gi", cpu_core_limit="2"):
    """
    A function that deploys a pod for a single student using information.
    :param student_id: The student's id. (Example: isukim16)
    :param service_name: The service's name. (Example: mse-ssh)
    :param volume_claim_name: The pvc's name.
    :param docker_image: The docker image's name (defaults to gooday2die/ubuntu_modified:latest
    :param memory_limit: The RAM limit of this pod (defaults to 2Gi)
    :param cpu_core_limit: The CPU core limit of this pod (defaults to 2 cores)
    :return: True if deployment was successful. False if not.
    :raise: OSError when deploying pod for student failed.
    """

    # Check if service with name exists.
    process = subprocess.Popen(["kubectl", "get", "svc"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")

    # If service with name does not exist, generate one.
    if service_name not in output:
        print("[+] Service is not running right now. Generating a service.")
        init_service(service_name)

    # Open deployment template and deploy user
    with open("deploys/deploy_template.yaml", "r") as file:
        content = file.read()

    # Replace placeholders
    result = content.replace("%service_name%", service_name)
    result = result.replace("%docker_image%", docker_image)
    result = result.replace("%student_id%", student_id)
    result = result.replace("%memory_limit%", memory_limit)
    result = result.replace("%cpu_core_limit%", cpu_core_limit)
    result = result.replace("%volume_claim_name%", volume_claim_name)

    # Store yaml file
    with open(student_id + "-deploy.yaml", "w") as file:
        file.write(result)

    # Apply
    process = subprocess.Popen(["kubectl", "apply", "-f", student_id + "-deploy.yaml"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")
    error = error.decode("utf-8")
    os.remove(student_id + "-deploy.yaml")  # Clean up file.

    if "created" in output:
        print("[+] Successfully created deployment : " + student_id)
    else:
        if student_id in output:
            return
        else:
            raise OSError("Could not generate deployment : " + student_id)


def init_service(service_name):
    """
    A function that initializes service with service_name
    :param service_name: The service name to generate service if it does not exist.
    :return: True if svc was successfully generated.
    :raise: OSError when initializing a new service failed.
    """
    with open("svc/init_svc_template.yaml", "r") as file:
        content = file.read()

    result = content.replace("%service_name%", service_name)

    with open(service_name + "-svc-init.yaml", "w") as file:
        file.write(result)

    # Apply kubectl and generate pv
    process = subprocess.Popen(["kubectl", "apply", "-f", service_name + "-svc-init.yaml"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    output, error = process.communicate()
    response = output.decode("utf-8")  # Need utf-8 decoding since this is bin response
    os.remove(service_name + "-svc-init.yaml")  # Clean up file.

    # Check if service with generated name exists.
    process = subprocess.Popen(["kubectl", "get", "svc"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")

    if service_name in output:
        print("[+] Successfully created service : " + service_name)
    else:
        raise OSError("Could not generate service : " + service_name)


def generate_volume(pv_name, mount_path, ip, size="25Gi"):
    """
    A function that generates volume by replacing placeholders.
    :param pv_name: The persistent volume's name.
    :param mount_path: The place where persistent voluem should be mounted to.
    :param ip: The IP of NFS server.
    :param size: The total size of this volume. Defaults to 25GB.
    :raise: OSError when generating pv failed.
    """
    # Check if volume with same pv name exists
    process = subprocess.Popen(["kubectl", "get", "pv"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")
    if pv_name in output:
        raise OSError("Volume with same name exists")

    with open("pv/pv_template.yaml", "r") as file:
        content = file.read()

    # Translate placeholders accordingly
    result = content.replace("%pv_name%", pv_name)
    result = result.replace("%size%", size)
    result = result.replace("%ip%", ip)
    result = result.replace("%mount_path%", mount_path)

    # Write pv file yaml as a file.
    with open(pv_name + "-pv.yaml", "w") as file:
        file.write(result)

    # Apply kubectl and generate pv
    process = subprocess.Popen(["kubectl", "apply", "-f", pv_name + "-pv.yaml"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    output, error = process.communicate()
    response = output.decode("utf-8")  # Need utf-8 decoding since this is bin response
    os.remove(pv_name + "-pv.yaml")  # Clean up file.

    # Check if pv with generated name exists.
    process = subprocess.Popen(["kubectl", "get", "pv"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")

    if pv_name in output:
        print("[+] Successfully created persistent volume: " + pv_name)
    else:
        raise OSError("Could not generate pv : " + pv_name)


def delete_volume(pv_name):
    """
    A function that removes persistent volume from kubernetes system
    :param pv_name: The persistent volume's name to remove
    :raise: OSError when deleting pv failed.
    """
    # Check if persistent volume with name exists
    process = subprocess.Popen(["kubectl", "get", "pv"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")
    if pv_name not in output:
        raise OSError("Volume with name does not exist : " + pv_name)

    process = subprocess.Popen(["kubectl", "delete", "pv", pv_name],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    output, error = process.communicate()
    output = output.decode("utf-8")

    if "deleted" not in output:
        raise OSError("Could not delete pv : " + pv_name)

    print("[+] Deleted PV : " + pv_name)


def generate_volume_claim(pvc_name, pv_name, size="25Gi"):
    """
    A function mthat generates volume claim with name.
    :param pvc_name: The persistent volume claim's name.
    :param pv_name: The persistent volume to attach claim to.
    :param size: The total size of this volume. Defaults to 25GB.
    :raise: OSError when generating pvc failed.
    """
    process = subprocess.Popen(["kubectl", "get", "pv"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")
    if pvc_name in output:
        raise OSError("Volume Claim with same name exists")

    with open("pvc/pvc_template.yaml", "r") as file:
        content = file.read()

    # Translate placeholders accordingly
    result = content.replace("%pv_name%", pv_name)
    result = result.replace("%pvc_name%", pvc_name)
    result = result.replace("%size%", size)

    with open(pv_name + "-pvc.yaml", "w") as file:
        file.write(result)

    # Apply kubectl and generate pv
    process = subprocess.Popen(["kubectl", "apply", "-f", pv_name + "-pvc.yaml"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    output, error = process.communicate()
    response = output.decode("utf-8")  # Need utf-8 decoding since this is bin response
    os.remove(pv_name + "-pvc.yaml")  # Clean up file.

    # Check if pvc with generated name exists.
    process = subprocess.Popen(["kubectl", "get", "pvc"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")

    if pvc_name in output:
        print("[+] Successfully created persistent volume claim : " + pvc_name)
        return True
    else:
        raise OSError("Could not generate pvc : " + pvc_name)


def delete_volume_claim(pvc_name):
    """
    A function that removes persistent volume claim from kubernetes system
    :param pvc_name: The persistent volume claim's name to remove
    :raise: OSError when deleting pvc failed.
    """

    # Check if persistent volume with name exists
    process = subprocess.Popen(["kubectl", "get", "pvc"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")
    if pvc_name not in output:
        raise OSError("Volume claim with name does not exist : " + pvc_name)

    process = subprocess.Popen(["kubectl", "delete", "pvc", pvc_name],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    output, error = process.communicate()
    output = output.decode("utf-8")

    if "deleted" not in output:
        raise OSError("Could not delete PVC : " + pvc_name)
    print("[+] Deleted PVC : " + pvc_name)


def get_svc_ip(service_name):
    """
    A function that gets external ip for a single service that was assigned by MetalLB.
    :param service_name: The service name to look External IP for.
    :return: Returns an external IP for the service
    """
    process = subprocess.Popen(["kubectl", "get", "svc"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate()
    output = output.decode("utf-8")

    result = output.split("\n")[1:]
    ip_dict = dict()
    rows = list()
    for row in result:
        rows.append(row.split())

    try:
        for row in rows:
            ip_dict[row[0]] = row[3]
    except IndexError:
        pass
    
    return ip_dict[service_name]


if __name__ == "__main__":
    import uuid
    uuid_string = str(uuid.uuid4())
    #create_student("isu-test1", uuid_string, "isu-ubuntu-test", 30100, "10Gi", "172.25.244.138")
    #delete_student("isu-test1", "isu-ubuntu-test")
    print(get_svc_ip("isu-ubuntu-test"))

