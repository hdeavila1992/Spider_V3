from  gym_enviroment_AudacIA_six_leggedRobot_vreal import Spider as Real_Spider
from  ambiente_gym_spider_virtual import Spider as Virtual_Spider
import numpy as np
from Spider_dance import SpiderBot
import time
import mujoco

env_real=Real_Spider()
env_virtual=Virtual_Spider()

#For real Spider.

#env_real.IP="172.16.121.104"
#env_real.PORT=5000
#observation,info=env_real.reset()

#For virtual Spider.
Vobservation,Vinfo = env_virtual.reset()

def normalize_action_for_virtual_enviroment(action):
    action=np.array(action)*np.pi/180
    action=action-np.pi/2
    return action
#15,16,17
def change_order_vector_for_virtual_enviroment(action):
    original_action=action.copy()
    return [original_action[0],original_action[1],original_action[2],
                    original_action[6],original_action[7],original_action[8],
                    original_action[12],original_action[13],original_action[14],
                    original_action[3],original_action[4],original_action[5],
                    original_action[9],original_action[10],original_action[11],
                    original_action[15],original_action[16],original_action[17]]


bot = SpiderBot()

print("La araña se levanta...")
    #bot.move_all_legs([90, 90, 90])
    #time.sleep(0.12)
def Call_posture_1(bot):
    #print("Ajustando postura...")
    bot.move_leg("middle_right", [90, 90, 50])
    bot.move_leg("back_right", [90, 90, 50])
    bot.move_leg("front_right", [90, 90, 50])
    bot.move_leg("back_left", [90, 90, 110])
    bot.move_leg("middle_left", [130, 90, 90])
#observation, reward, terminated, truncated, info=env_real.step(bot.action)
#action_virtual=normalize_action_for_virtual_enviroment(bot.action)
#action_virtual=change_order_vector_for_virtual_enviroment(action_virtual)
#print(action_virtual)


print("Realizando un pequeño baile...")
def Call_dance():
    for _ in range(3):
        bot.move_leg("front_left", [70, 80, 90])
        bot.move_leg("front_right", [110, 100, 90])
        observation, reward, terminated, truncated, info=env_virtual.step(bot.action,correct=True)
        #print(bot.action)
        #time.sleep(0.075)
        bot.move_leg("front_left", [110, 100, 90])
        bot.move_leg("front_right", [70, 80, 90])
        observation, reward, terminated, truncated, info=env_virtual.step(bot.action,correct=True)
        #print(bot.action)
        #time.sleep(0.075)


print("Todo bien Todo bien")


# Time variables for movement
t = 0
dt =env_virtual.model.opt.timestep

# Initialize the viewer
with mujoco.viewer.launch_passive(env_virtual.model,env_virtual.data) as viewer:
    # Simulation loop
    while viewer.is_running():
        t += dt
#       mujoco.mj_step(env_virtual.model,env_virtual.data)
        
        if t>10:
            Call_posture_1(bot)
            print(bot.action)
            observation, reward, terminated, truncated, info=env_virtual.step(bot.action,correct=True)
            Call_dance()
        else:
            mujoco.mj_step(env_virtual.model,env_virtual.data) 


        viewer.sync()

"""
print("Realizando un pequeño baile...")
for _ in range(3):
    bot.move_leg("front_left", [70, 80, 90])
    bot.move_leg("front_right", [110, 100, 90])
    observation, reward, terminated, truncated, info=env_virtual.step(bot.action)
    print(bot.action)
    #time.sleep(0.075)
    bot.move_leg("front_left", [110, 100, 90])
    bot.move_leg("front_right", [70, 80, 90])
    observation, reward, terminated, truncated, info=env_virtual.step(bot.action)
    print(bot.action)
        #time.sleep(0.075)

"""
#print(observation)
#env_virtual.render()
#"""