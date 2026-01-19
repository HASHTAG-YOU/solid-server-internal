from datetime import datetime
import uuid
import sqlite3


class DB:
    """
    A class that manages DB interaction
    """
    def __init__(self):
        """
        An initializer method for class DB.
        This will generate data.db, connect DB, and generate tables.
        """
        self.conn = sqlite3.connect("data.db")
        self.cur = self.conn.cursor()
        self.generate_tables()

    def generate_tables(self):
        """
        A method that generates tables for DB if it does not exist.
        """
        self.conn.execute("CREATE TABLE IF NOT EXISTS users(student_id TEXT, uuid TEXT, created_on TEXT, port INT, svc_name TEXT, mount_volume_dir TEXT, nas_ip TEXT, memory_limit INT, cpu_core_limit INT, active INT, deleted_on TEXT)")

    def add_user(self, student_id, uuid_str, port: int, service_name, nas_ip, memory_limit, cpu_core_limit):
        """
        A method that adds user to the DB.
        @param student_id: The student id to add.
        @param uuid_str: The UUID of the student.
        @param port: The integer value of port to for the student.
        @param service_name: The service name for the student's pod.
        @param nas_ip: The NFS server's storage IP.
        @param memory_limit: The memory limit for user in GB.
        @param cpu_core_limit: The CPU core limit for user's pod.
        """
        created = str(datetime.date(datetime.now()))
        mount_path = "/volume1/kubernetes1/" + service_name + "/" + uuid_str
        self.cur.execute("INSERT INTO users VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (student_id, uuid_str, created, port, service_name, mount_path, nas_ip, memory_limit, cpu_core_limit, 1, "N/A"))
        self.conn.commit()

    def remove_user(self, student_id, service_name):
        """
        A method that removes student from DB.
        This actually sets the student's id as disabled.
        @param student_id: The student id to set student as disabled.
        @param service_name: The service where student's pod is running on.
        """
        deleted = str(datetime.date(datetime.now()))
        self.cur.execute("UPDATE users SET active=0, deleted_on=\"" + deleted + "\" WHERE student_id=\"" + student_id + "\"")
        self.conn.commit()

    def get_used_ports(self):
        """
        A method that gets used ports.
        @return list object that represents all used ports
        """
        self.cur.execute("SELECT port FROM users WHERE active=1")
        rows = self.cur.fetchall()
        used_ports = list()
        for row in rows:
            used_ports.append(row[0])
        return used_ports

    def get_user_port(self, student_id):
        """
        A method that gets student's port.
        param student_id: The student_id to look for port information.
        @return The port which the student is using
        """
        self.cur.execute("SELECT port FROM users WHERE student_id=\"" + student_id + "\"")
        rows = self.cur.fetchall()
        port = rows[0]
        return port

    def close(self):
        """
        A method that closes connection between db.
        """
        self.conn.close()


if __name__ == "__main__":
    """
    If this db.py was executed solely, this will be considered as initializing the db.
    The ports start from 20100 and this will set the 20100 port as used. 
    """
    d = DB()
    d.add_user("initial_user", str(uuid.uuid4()), 50000, "test-ubuntu", "172.25.244.138", 2, 2)
    print(d.get_used_ports())
    
