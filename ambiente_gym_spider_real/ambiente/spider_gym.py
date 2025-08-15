from ambiente import Spider
from stable_baselines3 import A2C
import requests
import time

env=Spider()
env.IP="172.16.121.104"
env.PORT=5000
env.terminate_step=100

# URL del servidor
url = 'http://172.16.121.104:5000/move_spider'

observation, info = env.reset(seed=42)
print(observation)
print("Todo bien Todo bien")
#  front_left
leg1_a_motor=[90,90,70]
leg2_a_motor=[90,90,80]
leg3_a_motor=[90,90,90]
# meddle_left
leg1_b_motor=[90,130,130]
leg2_b_motor=[90,90,90]
leg3_b_motor=[90,90,90]
# back_left
leg1_c_motor=[90,90,90]
leg2_c_motor=[90,90,90]
leg3_c_motor=[90,110,110]
# front_right
leg1_d_motor=[90,90,100]
leg2_d_motor=[90,90,100]
leg3_d_motor=[90,50,90]

# meddle_right
leg1_e_motor=[90,90,90]
leg2_e_motor=[90,90,90]
leg3_e_motor=[90,50,90]
# back_right
leg1_f_motor=[90,90,90]
leg2_f_motor=[90,90,90]
leg3_f_motor=[90,50,90]
c=0
for i in leg1_a_motor:
    action= [
    leg1_a_motor[c],leg2_a_motor[c],leg3_a_motor[c], # front_left
    leg1_d_motor[c],leg2_d_motor[c],leg3_d_motor[c], # front_right
    leg1_b_motor[c],leg2_b_motor[c],leg3_b_motor[c],#meddle_left
    leg1_e_motor[c],leg2_e_motor[c],leg3_e_motor[c],#meddle_right
    leg1_c_motor[c],leg2_c_motor[c],leg3_c_motor[c],# back_left
    leg1_f_motor[c],leg2_f_motor[c],leg3_f_motor[c]]#back_right
    observation, reward, terminated, truncated, info=env.step(action)
    c+=1
    
    
#response = requests.post(url, json={'angles': angles})
    

