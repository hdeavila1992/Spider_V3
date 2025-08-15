from ambiente import Spider
from stable_baselines3 import A2C


env=Spider()

env=Spider()
env.IP="172.16.127.90"
env.PORT=5000
env.terminate_step=100
# Obtener el espacio de observación
observation_space = env.observation_space
#print(observation_space)
observation,info=env.reset()

model = A2C("MultiInputPolicy", env, verbose=1)
model.learn(total_timesteps=10)
print("Listo")
