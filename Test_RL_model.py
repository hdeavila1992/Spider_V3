import stable_baselines3
from stable_baselines3 import A2C
from stable_baselines3 import PPO
from gym_enviroment_AudacIA_six_leggedRobot_virtual import Spider
from stable_baselines3.common.vec_env import DummyVecEnv
import sys

#if len(sys.argv) < 2:
#    print("Error: Should pass <filename> as argument")
#    sys.exit(1)

filename="Model_PPO_10times_max_steps_Vanilla_0p0002_MujocoTimeSteps"
print("Loading the model")
# 1. Recreate the environment (needed!)
max_step=Spider().max_steps
env =DummyVecEnv([lambda: Spider()])
print("Loading the model")
# 2. Load the saved model
model = PPO.load(filename, env=env)

#gym_env=Spider()#stable_baselines3.common.env_util.make_vec_env(Spider)
obs = env.reset()
print(obs)
dones=False 
c=0
print("recording...")
while not (dones or c>max_step):
    action, _states = model.predict(obs)
    #observation, reward, terminated, truncated, info
    obs, rewards, dones, info = env.step(action)
    #print(obs)
    #print(rewards)
    c+=1
#print(dones)
#print(info)
print("rendering...")
env.render()
print("All operations completed successfully.✅")
