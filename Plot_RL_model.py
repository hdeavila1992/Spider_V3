import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configuración estética con seaborn
sns.set_theme(style="darkgrid")

# Cargar datos del monitor.csv (saltamos la primera línea con metadatos)
print("loading monitor.csv")
log_file = "logs/monitor.csv"
df = pd.read_csv(log_file, skiprows=1)

# Mostrar las primeras filas para verificar
print(df.head())
print("Creating plots...")
# Graficar recompensa total (r) a lo largo de episodios
plt.figure(figsize=(12,6))
sns.lineplot(data=df, x=df.index, y='r')
plt.title('Recompensa total por episodio')
plt.xlabel('Episodio')
plt.ylabel('Recompensa total')
plt.savefig("grafico_recompensa_total.png")
plt.close()

# Graficar longitud del episodio (l)
plt.figure(figsize=(12,6))
sns.lineplot(data=df, x=df.index, y='l')
plt.title('Duración (pasos) por episodio')
plt.xlabel('Episodio')
plt.ylabel('Pasos')
plt.savefig("Duración_pasos_por_episodio.png")
plt.close()

# Graficar tiempo por episodio (t)
plt.figure(figsize=(12,6))
sns.lineplot(data=df, x=df.index, y='t')
plt.title('Tiempo por episodio (segundos)')
plt.xlabel('Episodio')
plt.ylabel('Tiempo (s)')
plt.savefig("Tiempo_por_episodio_segundos.png")
plt.close()
print("Plots created successfully.")
print("All operations completed successfully.✅")






