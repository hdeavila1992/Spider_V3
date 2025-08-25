from typing import Optional
import numpy as np
import gymnasium as gym
import requests
import time


class Spider(gym.Env):
    """Spider environment for controlling a spider robot.

    Args:
        gym (_gymnasium_): _Principal class for creating and managing the environment_
    """

    def __init__(self):
        """Initialize the Spider environment.
        """
        self.contador=0 # Step counter
        self.proportion=1.0 # Proportion factor for scaling
        self.terminate_step=1000 # Step at which to terminate the episode

        # Define the agent and target location; randomly chosen in `reset` and updated in `step`
        self._agent_aceleration = np.array([0, 0, 0, 0], dtype=np.float32)#Modificar
        'Definir la IP y el Puerto de el ambiente antes de inicializar'
        self.IP=str(0)
        self.PORT=str(0)
        self.response_status_cod=None

        # Observations are dictionaries with the agent's and the target's location.
        # Each location is encoded as an element of {0, ..., `size`-1}^2
        #"agent": gym.spaces.Box(0, size - 1, shape=(2,), dtype=int),
        #"agent": gym.spaces.Box(-1e6,1e6, shape=(4,), dtype=int)
        self.observation_space = gym.spaces.Dict(
            {'distance': gym.spaces.Box(-1e6,1e6, shape=(1,), dtype=float),
             'pitch':gym.spaces.Box(-1e6,1e6, shape=(1,), dtype=float),
             'roll': gym.spaces.Box(-1e6,1e6, shape=(1,), dtype=float),
             'yaw': gym.spaces.Box(-1e6,1e6, shape=(1,), dtype=float)
                }
            #{'distance': 0.0, 'pitch': -0.41991840794894675, 'roll': -0.6993296012256581, 'yaw': 5.222889733111957}
        )
        self._agent_distance=0.0
        self._agent_pitch=0.0
        self._agent_roll=0.0
        self._agent_yaw=0.0


        # We have 4 actions, corresponding to "right", "up", "left", "down"
        self.action_space =gym.spaces.Box(0, 180, shape=(18,), dtype=int) #gym.spaces.Discrete(4)
        # Dictionary maps the abstract actions to the directions on the grid

    def _get_obs(self):
        return {'distance': self._agent_distance,
             'pitch':self._agent_pitch,
             'roll': self._agent_roll,
             'yaw': self._agent_yaw}
    def _get_info(self):
        return {
            "Status": self.response_status_cod
        }
    def get_data_from_spider(self,IP,PORT):
        'Esta funcion pemite tomar un dato de los sensores del dron'
        SERVER_URL='http://'+str(IP)+':'+str(PORT)+'/sensor_data'
        try:
            response = requests.get(SERVER_URL)  # Ahora usamos GET para recibir datos
            if response.status_code == 200:
                sensor_data = response.json()  # Guardamos los datos en la variable
        except requests.exceptions.RequestException as e:
            print(f'Error al realizar la solicitud: {e}')
        return sensor_data, response.status_code
    def organiza_informacion(self):
        self._agent_aceleration,self.response_status_cod = self.get_data_from_spider(self.IP,self.PORT) #self.np_random.integers(0, self.size, size=2, dtype=int)
        print(self._agent_aceleration)
        self._agent_distance=self._agent_aceleration["distance"]
        self._agent_pitch=self._agent_aceleration["pitch"]
        self._agent_roll=self._agent_aceleration["roll"]
        self._agent_yaw=self._agent_aceleration["yaw"]
    def reset(self, seed: Optional[int] = None, options: Optional[dict] = None):
        angles = [
            90, 90, 90,  # front_left - levantada
            90, 90, 90,   # resto de las patas en posición normal
            90, 90, 90,
            90, 90, 90,
            90, 90, 90,
            90, 90, 90,
            ]
        # We need the following line to seed self.np_random
        super().reset(seed=seed)
        'Inicializa el ambiente'
        self.contador=0
        url = 'http://'+str(self.IP)+':'+str(self.PORT)+'/move_spider'
        # Ejemplo: levantar la pata frontal izquierda
        # Enviar los nuevos ángulos
        response = requests.post(url, json={'angles': angles})
        #time.sleep(0.7)
        # Choose the agent's location uniformly at random
        'Guardar dato de server'
        self.organiza_informacion()
        observation = self._get_obs()
        info = self._get_info()
        return observation, info
    def step(self, action):
        # URL del servidor
        url = 'http://'+str(self.IP)+':'+str(self.PORT)+'/move_spider'
        # Ejemplo: levantar la pata frontal izquierda
        # Enviar los nuevos ángulos
        if isinstance(action, np.ndarray):
            action=action.tolist()
        response = requests.post(url, json={'angles': action})
        time.sleep(1)
        self.contador+=1
        self.organiza_informacion()
        # An environment is completed if and only if the agent has reached the target
        terminated = self.contador>self.terminate_step
        truncated = False
        reward = self.proportion*self._agent_yaw-self._agent_pitch  # the agent is only reached at the end of the episode
        observation = self._get_obs()
        info = self._get_info()

        return observation, reward, terminated, truncated, info
        

#env=Spider()
#env.IP="172.16.127.90"
#env.PORT=5000
# Obtener el espacio de observación
#observation_space = env.observation_space
#print(observation_space)
#observation,info=env.reset()
#action=[90, 20, 90,  # front_left - levantada
 #           90, 160, 90,   # resto de las patas en posición normal
 #           90, 20, 90,
 #           90, 160, 90,
 #           90, 20, 90,
 #           90, 160, 90,]

#from stable_baselines3 import A2C
#from stable_baselines3.common.env_util import make_vec_env

# Parallel environments
#vec_env = make_vec_env("CartPole-v1", n_envs=4)



#terminated=False
#while not terminated:
#    action=np.random.randint(160, 165, size=18)
#    observation, reward, terminated, truncated, info=env.step(action.tolist())
#    print(observation)


