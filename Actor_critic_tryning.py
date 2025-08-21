from stable_baselines3 import PPO
from stable_baselines3 import A2C
import stable_baselines3
from ambiente_gym_spider_virtual import Spider
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecMonitor
import torch
import gymnasium as gym


class SB3Wrapper(gym.Wrapper):
    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        done = terminated or truncated
        info['terminated'] = terminated
        info['truncated'] = truncated
        return obs, reward, done, info

    def reset(self, **kwargs):
        return self.env.reset(**kwargs)

def make_env():
    env = Spider()
    return env



if __name__ == "__main__":
    torch.set_num_threads(4) #---->  limitar PyTorch a un solo hilo, reduciendo overhead
    max_step = Spider().max_steps
    N_time_max_step=10
    gym_env = DummyVecEnv([make_env for _ in range(6)])  # Vectorized
    gym_env = VecMonitor(gym_env, filename="logs/monitor.csv")     

    #policy_kwargs = dict( net_arch=[128,102,82,66,53,42,34] ) # hidden layers)

    #model = A2C("MlpPolicy", gym_env, policy_kwargs=policy_kwargs,verbose=0,n_steps=8,device="cpu") 
    #model = A2C("MlpPolicy", gym_env,verbose=0,n_steps=8,device="cpu") 
    #model = PPO("MlpPolicy", gym_env,policy_kwargs=policy_kwargs, verbose=0, device="cpu",learning_rate=0.00015)
    model = PPO("MlpPolicy", gym_env, verbose=0, device="cpu",learning_rate=0.00015)
    print("Dispositivo del modelo:", model.device)
    print("Modelo configurado")
    model.learn(total_timesteps=N_time_max_step*max_step, progress_bar=True)
    print("Entrenamiento realizado")
    model.save("PPO_spider_model_128_80p_to_34_modifie_mass")
    print("Modelo salvado")
    gym_env.close()
"""
    gym_env=stable_baselines3.common.env_util.make_vec_env(Spider)
    obs = gym_env.reset()
    dones=False 
    c=0
                          
    while not (dones or c>9000):
        action, _states = model.predict(obs)
        #observation, reward, terminated, truncated, info
        obs, rewards, dones, info = gym_env.step(action)
        print(dones)
        #print(obs)
        #print(rewards)
        c+=1
    #print(obs)
    print(c)
    gym_env.render()
    
    from stable_baselines3.common import results_plotter

    # Helper from the library
    results_plotter.plot_results(
    ['logs/'], 1e5, results_plotter.X_TIMESTEPS, "Spider_0")
"""
