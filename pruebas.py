from tools import Corrida
import pandas as pd

config = {"C": 0, "A": 0, "D": 0, "O": 0, "P": 0, "L": 0}
run = Corrida(config)

ruta_alternativa = ["E", "E", "E", "N", "N", "N", "N", "N", "N"]

run.ruta_aprobada = ["N", "N", "N", "N", "N", "N", "N", "N", "N"]
run.ruta_celda_aprobada = Corrida.ruta_a_celdas(run, run.ruta_aprobada)

for item in ruta_alternativa: 
    print(Corrida.mover(run, item))

df = pd.DataFrame([Corrida.to_dict(run)])
df.to_csv("trial.csv")
print(df)