import subprocess

result=subprocess.run(["python", "Train_RL_model.py"],
                      stdout=subprocess.PIPE,
                      text=True, 
                      check=True)
filename=result.stdout.strip().splitlines()[-1]  # Get the last line which contains the filename
subprocess.run(["python", "Plot_RL_model.py"], check=True)
subprocess.run(["python", "Test_RL_model.py",filename], check=True)
print("All scripts executed successfully.")