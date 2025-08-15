from stable_baselines3 import A2C
from stable_baselines3.common.env_util import make_vec_env

# Parallel environments
#vec_env = make_vec_env("CartPole-v1", n_envs=4)