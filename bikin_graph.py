import json
import random

JUMLAH_MESIN = 30
JUMLAH_JALUR = 15

nodes = []
for i in range(1, JUMLAH_MESIN + 1):
    nodes.append({
        "id": f"Mesin_{str(i).zfill(3)}",
        "score": round(random.uniform(4.0, 10.0), 1),
        "time": random.randint(10, 45)
    })

layer_1 = [f"Mesin_{str(i).zfill(3)}" for i in range(1, 11)]
layer_2 = [f"Mesin_{str(i).zfill(3)}" for i in range(11, 21)]
layer_3 = [f"Mesin_{str(i).zfill(3)}" for i in range(21, 30)]
TARGET_UTAMA = "Mesin_030"

attack_paths = []
for _ in range(JUMLAH_JALUR):
    node_l1 = random.choice(layer_1)
    node_l2 = random.choice(layer_2)
    node_l3 = random.choice(layer_3)
    
    path = [node_l1, node_l2, node_l3, TARGET_UTAMA]
    attack_paths.append(path)

compromised_nodes = random.sample(layer_1 + layer_2, random.randint(1, 2))

data = {
    "nodes": nodes,
    "attack_paths": attack_paths,
    "compromised_nodes": compromised_nodes,
    "target_utama": TARGET_UTAMA
}

with open('topologi_undiksha_rapi.json', 'w') as file:
    json.dump(data, file, indent=4)

print("Tadaa! File topologi_undiksha_rapi.json berhasil dibuat!")
print("Sekarang jalurnya rapi dari Layer 1 -> Layer 2 -> Layer 3 -> Target!")