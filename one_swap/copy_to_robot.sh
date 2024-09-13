ips=("192.168.1.194" "192.168.1.176" "192.168.1.184")

# for ip in ${ips[@]}; do
#     # ssh root@$ip 'bash -c "mkdir /project"'
#     # scp -r * root@$ip:/project/
#     # ssh root@$ip 'bash -c "wget https://bootstrap.pypa.io/pip/2.7/get-pip.py && python get-pip.py"'
#     # ssh root@$ip 'bash -c "pip2 install pathlib"'
#     # ssh root@$ip 'bash -c "pip2 install shapely"'
# done

for ip in ${ips[@]}; do
    scp -r ./client.py root@$ip:/project/one_swap/client.py
done
