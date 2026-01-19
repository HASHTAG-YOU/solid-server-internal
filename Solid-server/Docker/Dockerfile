FROM ubuntu
MAINTAINER gooday2die
RUN DEBIAN_FRONTEND=noninteractive
RUN apt-get update -y
RUN apt-get install -y sudo build-essential nano vim git openssh-server systemctl
RUN echo "               ___     __" > /etc/motd-solid
RUN echo "   _________  / (_____/  ________  ______   _____  _____" >> /etc/motd-solid
RUN echo "  / ___/ __ \/ / / __   / ___/ _ \/ ___| | / / _ \/ ___/" >> /etc/motd-solid
RUN echo " (__  / /_/ / / / /_/  (__  /  __/ /   | |/ /  __/ /" >> /etc/motd-solid
RUN echo "/____/\____/_/_/\__,_ /____/\___/_/    |___/\___/_/" >> /etc/motd-solid
RUN echo "                                  MSE Cloud Server " >> /etc/motd-solid
RUN echo "" >> /etc/motd-solid
RUN echo "        ** For educational purpose only ** " >> /etc/motd-solid
RUN echo "" >> /etc/motd-solid
RUN groupadd solid -g 1024
RUN useradd -ms /bin/bash solid -u 1024 -g 1024
RUN sed -i "s/#PubkeyAuthentication yes/PubkeyAuthentication yes/g" /etc/ssh/sshd_config 
RUN sed -i "s/#Banner none/Banner \/etc\/motd-solid/g" /etc/ssh/sshd_config
RUN echo "solid ALL=(ALL) ALL" >> /etc/sudoers
RUN echo "root:M0b!leSys" | chpasswd
RUN echo "solid:M0b!leSys" | chpasswd
RUN echo "ALL:ALL" >> /etc/hosts.allow
RUN mkdir shared
EXPOSE 22
RUN apt-get clean && rm -rf /var/lib/apt/lists/* /var/tmp/*
ENTRYPOINT service ssh restart && bash
RUN sudo -u solid mkdir -p /home/solid/.ssh/
RUN sudo -u solid mkdir -p /shared