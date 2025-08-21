import stable_baselines3
from stable_baselines3 import A2C
from stable_baselines3 import PPO
from ambiente_gym_spider_virtual import Spider
from stable_baselines3.common.vec_env import DummyVecEnv

# 1. Recreate the environment (needed!)
max_step=Spider().max_steps
env =DummyVecEnv([lambda: Spider()])

# 2. Load the saved model
model = PPO.load("PPO_spider_model_128_80p_to_34_modifie_mass", env=env)

#gym_env=Spider()#stable_baselines3.common.env_util.make_vec_env(Spider)
obs = env.reset()
print(obs)
dones=False 
c=0                       
while not (dones or c>max_step):
    action, _states = model.predict(obs)
    #observation, reward, terminated, truncated, info
    obs, rewards, dones, info = env.step(action)
    #print(obs)
    #print(rewards)
    c+=1
#print(dones)
#print(info)
env.render()


