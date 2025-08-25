from stable_baselines3 import PPO
from stable_baselines3 import A2C
import stable_baselines3
from gym_enviroment_AudacIA_six_leggedRobot_virtual import Spider
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecMonitor
import torch
import gymnasium as gym

""" 
class SB3Wrapper(gym.Wrapper):
    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        done = terminated or truncated
        info['terminated'] = terminated
        info['truncated'] = truncated
        return obs, reward, done, info

    def reset(self, **kwargs):
        return self.env.reset(**kwargs)
"""

def make_env():
    env = Spider()
    return env

print("Initializing training...",flush=True)

#if __name__ == "__main__":
print("Configuring environment...",flush=True)
torch.set_num_threads(4) #---->  limitar PyTorch a un solo hilo, reduciendo overhead
max_step = Spider().max_steps
Mujoco_simulation_timestep=str(Spider().Mujoco_simulation_timestep).replace('.', 'p')
N_time_max_step=10
gym_env = DummyVecEnv([make_env for _ in range(6)])  # Vectorized
gym_env = VecMonitor(gym_env, filename="logs/monitor.csv")     

    #policy_kwargs = dict( net_arch=[128,102,82,66,53,42,34] ) # hidden layers)

    #model = A2C("MlpPolicy", gym_env, policy_kwargs=policy_kwargs,verbose=0,n_steps=8,device="cpu") 
    #model = A2C("MlpPolicy", gym_env,verbose=0,n_steps=8,device="cpu") 
    #model = PPO("MlpPolicy", gym_env,policy_kwargs=policy_kwargs, verbose=0, device="cpu",learning_rate=0.00015)
model = PPO("MlpPolicy", gym_env, verbose=0, device="cpu",learning_rate=0.00015)
print("Current working device:", model.device,flush=True)
print("Model configured",flush=True)
model.learn(total_timesteps=N_time_max_step*max_step, progress_bar=True)
print("Training completed",flush=True)
filename=f"Model_PPO_{N_time_max_step}times_max_steps_Vanilla_{Mujoco_simulation_timestep}_MujocoTimeSteps"
model.save(filename)
print("Model saved",flush=True)
gym_env.close()
print("Environment closed",flush=True)
print("All operations completed successfully.✅",flush=True)
print("The file name is:")
print(filename)