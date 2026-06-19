import json
import time

BOBOT_JALUR_PUTUS = 25.0
BOBOT_DARURAT = 1000.0


def update_jalur_kritis(paths, compromised):
    active_paths = []
    for path in paths:
        titik_mulai = 0
        for i in range(len(path) - 1, -1, -1):
            if path[i] in compromised:
                titik_mulai = i
                break
        active_paths.append(path[titik_mulai:])
    return active_paths


def hitung_jalur_putus(patches, all_paths):
    putus = 0
    patch_ids = [p["id"] for p in patches]
    for path in all_paths:
        if any(node in patch_ids for node in path):
            putus += 1
    return putus

def greedy_graph(nodes, paths, t_max, compromised):
    unpatched_paths = list(paths)
    selected_patches = []
    time_spent = 0
    total_score = 0
    
    available_nodes = list(nodes)
    
    while available_nodes and time_spent < t_max:
        for node in available_nodes:
            jalur_bisa_diputus = hitung_jalur_putus([node], unpatched_paths)
            status_darurat = (
                BOBOT_DARURAT
                if node['id'] in compromised
                else 0
            )

            nilai_total = (
                node['score']
                + jalur_bisa_diputus * BOBOT_JALUR_PUTUS
                + status_darurat
            )
            node['ratio'] = nilai_total / node['time']
            
        available_nodes.sort(key=lambda x: x['ratio'], reverse=True)
        best_node = available_nodes.pop(0)
        
        if time_spent + best_node['time'] <= t_max:
            selected_patches.append(best_node)
            time_spent += best_node['time']
            total_score += best_node['score']
            unpatched_paths = [
                p
                for p in unpatched_paths
                if best_node['id'] not in p
            ]
            
    bonus = hitung_jalur_putus(selected_patches, paths) * BOBOT_JALUR_PUTUS
    bonus_darurat = sum(
        BOBOT_DARURAT
        for p in selected_patches
        if p['id'] in compromised
    )
    return (
        selected_patches,
        total_score + bonus + bonus_darurat,
        hitung_jalur_putus(selected_patches, paths),
    )

def backtrack_graph(nodes, paths, t_max, compromised):
    max_score = 0
    best_patches = []
    max_jalur_putus = 0
    
    def backtrack(idx, current_time, current_patches):
        nonlocal max_score, best_patches, max_jalur_putus
        
        jalur_putus = hitung_jalur_putus(current_patches, paths)
        status_darurat = sum(
            BOBOT_DARURAT
            for p in current_patches
            if p['id'] in compromised
        )
        
        current_total_score = (
            sum(p['score'] for p in current_patches)
            + jalur_putus * BOBOT_JALUR_PUTUS
            + status_darurat
        )
        
        if current_time <= t_max and current_total_score > max_score:
            max_score = current_total_score
            best_patches = list(current_patches)
            max_jalur_putus = jalur_putus
            
        if idx >= len(nodes):
            return
            
        if current_time + nodes[idx]['time'] <= t_max:
            current_patches.append(nodes[idx])
            backtrack(idx + 1, current_time + nodes[idx]['time'], current_patches)
            current_patches.pop()
            
        backtrack(idx + 1, current_time, current_patches)

    backtrack(0, 0, [])
    return best_patches, max_score, max_jalur_putus


def print_summary(label, patched, score, cut_paths, active_count, elapsed):
    print(label)
    print(f"Skor Efektivitas   : {score:.2f}")
    print(
        f"Jalur Terputus     : {cut_paths} "
        f"dari {active_count} jalur aktif"
    )
    print(f"Waktu Eksekusi     : {elapsed:.6f} detik")
    print(f"Mesin yg ditambal  : {[p['id'] for p in patched]}\n")


if __name__ == "__main__":
    with open('dataset.json', 'r') as file:
        data = json.load(file)
        
    dataset_nodes = data['nodes']
    dataset_paths = data['attack_paths']
    hacker_location = data.get('compromised_nodes', [])
    
    BATAS_WAKTU = 120

    jalur_kritis = update_jalur_kritis(dataset_paths, hacker_location)

    print("=== OPTIMASI RESPON INSIDEN (UNIVERSAL PANIC MODE) ===")
    print(f"Hacker terdeteksi di : {hacker_location}")
    print(f"Batas Waktu Downtime : {BATAS_WAKTU} menit\n")

    start_greedy = time.perf_counter()
    h_greedy, s_greedy, jp_greedy = greedy_graph(dataset_nodes, jalur_kritis, BATAS_WAKTU, hacker_location)
    end_greedy = time.perf_counter()

    print("[GREEDY DYNAMIC CUT]")
    print(f"Skor Efektivitas   : {s_greedy:.2f}")
    print(
        f"Jalur Terputus     : {jp_greedy} "
        f"dari {len(jalur_kritis)} jalur aktif"
    )
    print(f"Waktu Eksekusi     : {end_greedy - start_greedy:.6f} detik")
    print(
        f"Mesin yg ditambal  : {[v['id'] for v in h_greedy]}\n"
    )

    start_backtrack = time.perf_counter()
    h_backtrack, s_backtrack, jp_backtrack = backtrack_graph(dataset_nodes, jalur_kritis, BATAS_WAKTU, hacker_location)
    end_backtrack = time.perf_counter()

    print("[BACKTRACKING DYNAMIC CUT]")
    print(f"Skor Efektivitas   : {s_backtrack:.2f}")
    print(f"Jalur Terputus     : {jp_backtrack} dari {len(jalur_kritis)} jalur aktif")
    print(f"Waktu Eksekusi     : {end_backtrack - start_backtrack:.6f} detik")
    print(f"Mesin yg ditambal  : {[v['id'] for v in h_backtrack]}")