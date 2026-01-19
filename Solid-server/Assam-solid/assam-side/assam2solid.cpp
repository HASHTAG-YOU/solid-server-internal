//
// @file : assam2solid.cpp
// @author : Isu Kim @ dev.gooday2die@gmail.com / https://github.com/gooday2die
// @brief: A template code that is meant to be filled by python script (add_user.py)
//         This will generate ssh public key and put the public key into the Ubuntu container.
//

#include <iostream>
#include <string>
#include <fstream>
#include <stdbool.h>
#include <string>
#include <cstdlib>
#include <unistd.h>
#include <signal.h>


// Define HOST_PORT and HOST_IP then replace them with placeholders
// The placeholders will be replaced by python script
#define HOST_PORT "%host_port%"
#define HOST_IP "%host_ip%"


using namespace std;

/**
 * A function that checks if ~/.ssh/.sshdone file exists.
 * When the process of SCPing keys to solid server container is done, there will be a new file generated as
 * ~/.ssh/.sshdone so that the program knows whether or not this execution is the first execution or not.
 * @return true if key processing was done before, false if not.
 */
bool keyProcessDone() {
	ifstream f("./.ssh/.sshdone");
	return f.good();
}

/**
 * A function that connects using SSH.
 * This will connect to designated Solid-server container.
 * Since we would like to hide the Solid server IP and Server Port, we are making an binary that automatically
 * connects into the ssh.
 */
void sshConnect() {
    // This will generate "ssh -o StrictHostKeyChecking=no -p HOST_PORT solid@HOST_IP" command.
    // The reason for using StrictHostKeyChecking=no is to remove the footprint warning when executing new SSH.
	string sshCommand = "ssh -o StrictHostKeyChecking=no -p ";
	sshCommand += HOST_PORT;
	sshCommand += "  -o \"ProxyCommand=nc -X connect -x 172.20.41.156:3128 %h %p\"";
	sshCommand += " solid@";
	sshCommand += HOST_IP;
	system("clear");

    // Show notice messages.
    // This is always subject to change.
	cout << "---------------=[ Notice ]=--------------- " << endl;
	cout << " Solid server is currently in BETA testing." << endl;
	cout << " Service might be unstable or might fail." << endl;
	cout << " Make backups of your files on a regular basis." << endl;
	cout << " Check https://github.com/mosl-dku/solid-server-repo for more info" << endl;
	system(sshCommand.c_str()); // Execute ssh command
}

/**
 * This function is for avoiding user "ctrl + c" ing and exiting the process while initializing.
 * @param sig_num The SIGINT that was caught.
 */
void catch_int(int sig_num) {
	cout << "[+] Do not try ctrl + c :b" << endl;
	return;
}

/**
 * The min function for the template code.
 * @return 0 (If successfully executed)
 */
int main() {
    // Signal is for avoiding users doing "ctrl + c" while the sending ssh keys to solid container.
    // The code below will disable this process to be exited if ctrl + c was executed.
	signal(SIGINT, catch_int);

	if (keyProcessDone()) { // If ssh key was moved before, just connect SSH.
		cout << "[+] Key exists, continuing..." << endl;
		sshConnect();
	} else { // If ssh key was not moved before, then move file to solid container.
		// Need to wait some seconds since generating pod takes some time.
		system("clear");
		cout << "[+] Seems like this is your first time visiting solid!" << endl;
		cout << "[+] Please wait a bit while we set up your environment!" << endl;
		cout << "[+] Shouldn't take more than 5 seconds" << endl;

        // The reason of sleeping 5 seconds is that the container might be still in ContainerCreating process.
        // If this code was executed before the container was generated, and tried to ssh-keygen and scp the pub file,
        // There might be some errors and faults while SCPing the pub key file. Thus, wait 5 seconds.
		sleep(5);

		// This will generate ssh public key using ssh-keygen.
        // Then move the public ssh key into the container using SCP
		system("ssh-keygen -t rsa -f ~/.ssh/id_rsa -q -N \"\"");

        // scpCommand will eventually generate
        // sshpass -p 'M0b!leSys' scp -P HOST_PORT -o StrictHostKeyChecking=no -pr ~/.ssh/id_rsa.pub solid@HOST_IP:/home/solid/authorized_keys
        // This will scp the id_rsa.pub into the container.
		string scpCommand = "sshpass -p \'M0b!leSys\' scp -P ";
		scpCommand += HOST_PORT;
	        scpCommand += " -o \"ProxyCommand=nc -X connect -x 172.20.41.156:3128 %h %p\"";
		scpCommand += " -o StrictHostKeyChecking=no -pr ~/.ssh/id_rsa.pub solid@";
		scpCommand += HOST_IP;
		scpCommand += ":/home/solid/authorized_keys";
		
		system(scpCommand.c_str()); // Execute command.
		
		// Set file permission to 700 for .ssh and 644 for authorized_keys file.
		// If permission was not set properly, the automatic logging in using key file will not be successful.
		string chmodCommand = "sshpass -p \'M0b!leSys\' ssh -p ";
		chmodCommand += HOST_PORT;
	        chmodCommand += " -o \"ProxyCommand=nc -X connect -x 172.20.41.156:3128 %h %p\"";
		chmodCommand += " -o StrictHostKeyChecking=no solid@";
		chmodCommand += HOST_IP;
		chmodCommand += " \"mkdir ~/.ssh && mv ~/authorized_keys ~/.ssh && chmod 700 ~/.ssh && chmod 644 ~/.ssh/authorized_keys\"";

		system(chmodCommand.c_str()); // Execute command.
		system("echo \"\" > ~/.ssh/.sshdone"); // Generate ~/.ssh/.sshdone to let this program know that init finished.

		// Connect using SSH
		sshConnect();
	}
	return 0;
}

