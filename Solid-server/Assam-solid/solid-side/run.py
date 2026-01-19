from flask import Flask
from flask import request
from flask import Response
from flask import json
from datetime import datetime

import logging
import kubernetes
import db

log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

app = Flask(__name__)


def log(log_string):
    """
    A function that logs log_string into server-log.txt
    :param log_string: The string to log into server-log.txt
    """
    f = open("server-log.txt", "a+")
    f.write("[" + str(datetime.now()) + "] " + log_string + "\n")
    f.close()


@app.route("/connection", methods=['GET'])
def connection():
    """
    A function that is for endpoint /connection.
    This is for checking if REST API server is alive or not.
    """
    log_string = "[+] " + request.remote_addr + " : Tested connection"
    print(log_string)
    log(log_string)
    return Response("Connection Successful!", status=200, mimetype="application/json")


@app.route("/generate_user", methods=["POST"])
def generate_user():
    """
    A function that is for endpoint /generate_user
    This is for generating a single user.
    """
    params = request.get_json()
    d = db.DB()
    used_ports = d.get_used_ports()
    new_port = max(used_ports) + 1

    log_string = ""
    try:
        student_id = params["student_id"]
        uuid_str = params["uuid_str"]
        service_name = params["service_name"]
        volume_size = params["volume_size"]
        nfs_server_ip = params["nfs_server_ip"]
        docker_image = params["docker_image"]
        memory_limit = params["memory_limit"]
        cpu_core_limit = params["cpu_core_limit"]

        result = kubernetes.create_student(student_id, uuid_str, service_name,
                                           new_port, volume_size, nfs_server_ip, docker_image,
                                           memory_limit, cpu_core_limit)
        
        if result:
            log_string = "[+] Successfully created student : " + student_id
            log(log_string)
            print(log_string)
            external_ip = kubernetes.get_svc_ip(service_name)
            return Response(json.dumps({"ip": external_ip, "port": str(new_port)}), status=200, mimetype="application/json")
        else:
            log_string = "[-] Failed to create student : " + student_id             
            log(log_string)
            print(log_string)
            return Response("Failed to create student : " + student_id, status=500, mimetype="application/json")

    except KeyError as e:
        log_string = "[-] API POST missing some arguments"
        return Response(str(e) + " key is missing", status=400, mimetype="application/json")


@app.route("/delete_user", methods=["DELETE"])
def delete_user():
    """
    A function that is for endpoint /delete_user.
    This is for deleting a single user.
    """
    params = request.get_json()
    log_string = ""
    try:
        student_id = params["student_id"]
        service_name = params["service_name"]

        result = kubernetes.delete_student(student_id, service_name)
        if result:
            log_string = "[+] Successfully deleted student : " + student_id
            log(log_string)
            print(log_string)
            return Response("Successfully deleted student : " + student_id, status=200, mimetype="application/json")
        else:
            log_string = "[-] Failed to delete student : " + student_id
            log(log_string)
            print(log_string)
            return Response("Failed to delete student : " + student_id, status=500, mimetype="application/json")

    except KeyError as e:
        log_string = "[-] API POST missing some arguments"
        return Response(str(e) + " key is missing", status=400, mimetype="application/json")



if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)

