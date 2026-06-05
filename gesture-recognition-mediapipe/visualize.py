# viewer_dark_click_safe.py — dark-mode viewer sa klik selekcijom i BEZ gubitka drugih klasa
# Kontrole: klik na panel = SELECTED, X = obriši selektovani, ←/→ stranice, ↑/↓ izbor, Q/ESC izlaz

import numpy as np
import matplotlib.pyplot as plt
from collections import Counter
from hooks.draw import POSE_ALLOWED, POSE_CONNECTIONS_SUBSET
from hooks.draw import EYEBROW_L, EYEBROW_R, EYE_L, EYE_R, MOUTH_OUT, MOUTH_IN, NOSE_MAIN, NOSTRILS, CHIN, JAW, FACE_ALLOWED


import csv
import os
def load_label_names(path: str) -> dict:
    """
    Podržava oba formata:
    1) Jedna kolona:           <naziv>
       (redni broj = id labele)
    2) Dve kolone:             <id>,<naziv>
    """
    if not os.path.exists(path):
        print(f"[WARN] Nema fajla sa nazivima klasa: {path}")
        return {}

    names = {}
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if not row:
                continue
            if len(row) == 1:
                # Format: samo naziv u jednoj koloni
                name = row[0].strip()
                if name:
                    names[str(i)] = name
            else:
                # Format: id, naziv (ignorišemo višak kolona)
                raw_id = row[0].strip()
                name = row[1].strip() if len(row) > 1 else ""
                if not name:
                    continue
                # Ako prvi stupac nije čist broj, koristi redni broj kao id
                label_id = raw_id if raw_id.isdigit() else str(i)
                names[str(label_id)] = name
    return names
# ========================== GLOBALNE KONSTANTE ==========================

# ========================== IZBOR MODELA ==========================
MODEL_PATHS = {
    "1": {
        "name": "Hand Point History",
        "csv": "model/point_history_classifier/point_history.csv",
        "labels": "model/point_history_classifier/point_history_classifier_label.csv",
    },
    "2": {
        "name": "Pose Keypoint",
        "csv": "model/pose_keypoint_classifier/keypoint.csv",
        "labels": "model/pose_keypoint_classifier/keypoint_classifier_label.csv",
    },
    "3": {
        "name": "Hand Keypoint",
        "csv": "model/keypoint_classifier/keypoint.csv",
        "labels": "model/keypoint_classifier/keypoint_classifier_label.csv",
    },
    "4": {
        "name": "Face Keypoint",
        "csv": "model/face_keypoint_classifier/keypoint.csv",
        "labels": "model/face_keypoint_classifier/keypoint_classifier_label.csv",
    },
}

print("=== Izaberi model koji želiš da koristiš ===")
for key, info in MODEL_PATHS.items():
    print(f"{key}. {info['name']}")
choice = input("Unesi broj modela: ").strip()

if choice not in MODEL_PATHS:
    print("[GRESKA] Nevažeći izbor — koristi se podrazumevani model (3).")
    choice = "3"

CSV_PATH = MODEL_PATHS[choice]["csv"]
CLASS_NAMES = MODEL_PATHS[choice]["labels"]

print(f"\n✅ Koristiš model: {MODEL_PATHS[choice]['name']}")
print(f"📂 CSV_PATH: {CSV_PATH}")
print(f"🏷  CLASS_NAMES: {CLASS_NAMES}\n")

# ========================== UCITAVANJE LABELA ==========================
LABEL_NAMES = load_label_names(CLASS_NAMES)

# ========================== IZBOR LABELA ZA PRIKAZ ==========================
print("=== Dostupne klase ===")
for label_id, label_name in LABEL_NAMES.items():
    print(f"{label_id}: {label_name}")

user_labels = input(
    "Unesi ID-jeve labela koje želiš da prikažeš (odvojene zarezom, npr. 1,4): "
).strip()

if user_labels:
    ALLOWED_LABELS = [x.strip() for x in user_labels.split(",") if x.strip()]
else:
    # Ako ništa ne uneseš — prikazuju se sve
    ALLOWED_LABELS = list(LABEL_NAMES.keys())

print(f"\n✅ Prikazivaće se sledeće klase: {ALLOWED_LABELS}\n")


# ========================== DRUGE KONSTANTE ==========================
GRID_COLS    = 9
GRID_ROWS    = 3
SIMPLIFY_EPS = 0.0
# =======================================================================


def parse_row(line: str):
    parts = line.strip().split(',')
    if not parts:
        return None, None
    label = parts[0].strip()
    vals = [v for v in parts[1:] if v != ""]
    # robustan parse — ako ima problematičnih vrednosti, preskačemo taj red
    try:
        arr = np.array(vals, dtype=np.float32, copy=False)
    except ValueError:
        return None, None

    # preskoči početnih 0,0 ili popravi neparan broj vrednosti
    if arr.size >= 2 and (arr.size % 2 != 0 or (arr[0] == 0 and arr[1] == 0)):
        arr = arr[2:]
    if arr.size % 2 != 0:
        return None, None

    pts = arr.reshape(-1, 2)
    return label, pts


def simplify_polyline(points: np.ndarray, eps: float = 0.0):
    if eps <= 0 or points is None or len(points) < 3:
        return points
    def rdp(P, eps):
        if len(P) < 3: return P
        p0, p1 = P[0], P[-1]
        v = p1 - p0; v2 = v[0]*v[0] + v[1]*v[1] + 1e-12
        dmax, idx = 0.0, 0
        for i in range(1, len(P)-1):
            w = P[i] - p0
            t = max(0.0, min(1.0, (w[0]*v[0] + w[1]*v[1]) / v2))
            proj = p0 + t * v
            dist = np.linalg.norm(P[i] - proj)
            if dist > dmax: dmax, idx = dist, i
        if dmax > eps:
            left = rdp(P[:idx+1], eps); right = rdp(P[idx:], eps)
            return np.vstack((left[:-1], right))
        else:
            return np.vstack((p0, p1))
    return rdp(points.astype(np.float32), eps)

# --- dodaj negde iznad plot_traj: definicija skeletona za POSE ---

POSE_COMPACT_ORDER = [0, 11, 12, 13, 14, 15, 16, 17, 18, 23, 24]

def _side_color(i: int) -> str:
    left = {11, 13, 15, 17, 23}
    right = {12, 14, 16, 18, 24}
    if i in left: return "#64B5F6"
    if i in right: return "#EF9A9A"
    return "#FFD54F"

def _make_index_map(N: int):
    if N == 33:
        return {i: i for i in range(33)}
    if N == len(POSE_COMPACT_ORDER):
        return {mp: i for i, mp in enumerate(POSE_COMPACT_ORDER)}
    return {mp: i for i, mp in enumerate(POSE_COMPACT_ORDER) if i < N}

def _get_xy(pts, idx_map, mp_idx):
    j = idx_map.get(mp_idx)
    if j is None or j >= len(pts):
        return None
    return pts[j, 0], pts[j, 1]

def plot_pose_subset(ax, label, pts):
    if pts is None or len(pts) == 0:
        ax.set_axis_off()
        return

    idx_map = _make_index_map(len(pts))

    # linije
    for a, b in POSE_CONNECTIONS_SUBSET:
        pa = _get_xy(pts, idx_map, a)
        pb = _get_xy(pts, idx_map, b)
        if pa and pb:
            ax.plot([pa[0], pb[0]], [pa[1], pb[1]],
                    linewidth=1.8, color="#E6E6E6", alpha=0.95, zorder=2)

    # tačke
    xs, ys, cs = [], [], []
    for mp_idx in sorted(POSE_ALLOWED):
        p = _get_xy(pts, idx_map, mp_idx)
        if p:
            xs.append(p[0])
            ys.append(p[1])
            cs.append(_side_color(mp_idx))

    if xs:
        ax.scatter(xs, ys, s=22, c=cs, edgecolors="#222222", linewidths=0.6, zorder=3)

    # stil
    ax.set_aspect('equal', adjustable='box')
    ax.grid(True, alpha=0.2, color="#666666")
    ax.set_facecolor("#121212")
    ax.tick_params(colors="#AAAAAA")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.invert_yaxis()



def plot_traj(ax, label, pts, equal=True, simplify_eps=0.0):
    if pts is None or len(pts) == 0:
        ax.set_axis_off(); return
    if simplify_eps > 0:
        pts = simplify_polyline(pts, simplify_eps)
    x, y = pts[:,0], pts[:,1]
    ax.plot(x, y, marker='o', markersize=2, linewidth=1.2, color="#E6E6E6")
    ax.scatter([x[0]],[y[0]], s=22, c='#00C853', zorder=3)  # start
    ax.scatter([x[-1]],[y[-1]], s=22, c='#D50000', zorder=3)  # end
    if equal: ax.set_aspect('equal', adjustable='box')
    ax.grid(True, alpha=0.2, color="#666666")
    name = LABEL_NAMES.get(str(label), f"label {label}")
    ax.set_title(name, fontsize=9, color="#FFFFFF")
    ax.set_facecolor("#121212")
    ax.tick_params(colors="#AAAAAA")
    ax.set_xticks([]); ax.set_yticks([])




# Fiksni ORDER (isti kao u preprocesu/treningu!):
FACE_ORDER = (
    EYEBROW_L + EYEBROW_R +
    EYE_L + EYE_R +
    MOUTH_OUT + MOUTH_IN +
    NOSE_MAIN + NOSTRILS +
    CHIN + JAW
)

# Konekcije (kao pozu, polilinije/petlje)
FACE_CONNECTIONS_SUBSET = [
    ("poly", EYEBROW_L),
    ("poly", EYEBROW_R),
    ("loop", EYE_L),
    ("loop", EYE_R),
    ("loop", MOUTH_OUT),
    ("loop", MOUTH_IN),
    ("poly", NOSE_MAIN),
    ("poly", NOSTRILS),
    ("poly", CHIN),
    ("poly", JAW),
]

# Boje po regionima (BGR)
COLOR_EYEBROW = (0, 255, 255)   # žuta
COLOR_EYE     = (255, 0, 0)     # plava
COLOR_MOUTH   = (0, 0, 255)     # crvena
COLOR_NOSE    = (0, 165, 255)   # narandžasta
COLOR_JAW     = (255, 0, 255)   # ljubičasta
def _make_face_index_map(N: int):
    """
    Ako CSV red ima tačno len(FACE_ORDER) tačaka, mapiramo FACE_ORDER -> [0..N-1].
    Ako je (retko) 468, onda pretpostavi identitet (0..467).
    """
    if N == len(FACE_ALLOWED):
        return {mp: i for i, mp in enumerate(FACE_ALLOWED)}
    if N == 468:
        return {i: i for i in range(468)}
    # fallback: probaj što može po redu FACE_ORDER
    return {mp: i for i, mp in enumerate(FACE_ALLOWED) if i < N}

def _face_region_color(idx: int):
    if idx in EYEBROW_L or idx in EYEBROW_R: return COLOR_EYEBROW
    if idx in EYE_L or idx in EYE_R:         return COLOR_EYE
    if idx in MOUTH_OUT or idx in MOUTH_IN:  return COLOR_MOUTH
    if idx in NOSE_MAIN or idx in NOSTRILS:  return COLOR_NOSE
    if idx in CHIN or idx in JAW:            return COLOR_JAW
    return (200, 200, 200)
def plot_face_subset(ax, label, pts):
    if pts is None or len(pts) == 0:
        ax.set_axis_off()
        return

    idx_map = _make_face_index_map(len(pts))

    # helper za dohvat XY
    def get_xy(mp_idx):
        j = idx_map.get(mp_idx)
        if j is None or j >= len(pts): return None
        return pts[j, 0], pts[j, 1]

    # linije: tanje (2px crna + 1px obojena)
    for kind, seq in FACE_CONNECTIONS_SUBSET:
        for i in range(len(seq)):
            j = (i + 1) % len(seq) if kind == "loop" else (i + 1)
            if j >= len(seq): break
            a = get_xy(seq[i]); b = get_xy(seq[j])
            if not a or not b: continue

            # boja po regiji određena prvom tačkom segmenta
            color = _face_region_color(seq[i])
            ax.plot([a[0], b[0]], [a[1], b[1]], linewidth=2.0, color="#000000", zorder=2)
            ax.plot([a[0], b[0]], [a[1], b[1]], linewidth=1.0,
                    color=np.array(color[::-1])/255.0, zorder=3)  # BGR->RGB

    # tačke (male, obojene po regiji)
    xs, ys, cols = [], [], []
    for mp_idx in FACE_ALLOWED:
        p = get_xy(mp_idx)
        if not p: continue
        xs.append(p[0]); ys.append(p[1])
        bgr = _face_region_color(mp_idx)
        cols.append(tuple(np.array(bgr[::-1])/255.0))  # RGB

    if xs:
        ax.scatter(xs, ys, s=12, c=cols, edgecolors="#222222", linewidths=0.6, zorder=4)

    # stil
    ax.set_aspect('equal', adjustable='box')
    ax.grid(True, alpha=0.2, color="#666666")
    ax.set_facecolor("#121212")
    ax.tick_params(colors="#AAAAAA")
    ax.set_xticks([]); ax.set_yticks([])
    ax.invert_yaxis()

    # naslov
    name = LABEL_NAMES.get(str(label), f"label {label}")
    ax.set_title(name, fontsize=9, color="#FFFFFF")

def load_rows_all(path):
    """Učitaj SVE redove (sve klase) — ništa se ne filtrira ovde."""
    rows = []
    with open(path, 'r', encoding='utf-8') as f:
        for ln in f:
            ln = ln.strip()
            if not ln: 
                continue
            label, pts = parse_row(ln)
            if label is None or pts is None:
                continue
            rows.append((label, pts))
    return rows


def build_view_indices(rows_all, allowed_labels):
    """Vrati listu indeksa u rows_all koji treba da se prikazu (filter samo za prikaz)."""
    if not allowed_labels:
        return list(range(len(rows_all)))
    return [i for i, (lbl, _) in enumerate(rows_all) if str(lbl) in allowed_labels]


def print_label_summary(rows_all):
    counts = Counter([l for (l, _) in rows_all])
    print("\n=== Summary by label (in whole CSV) ===")
    # Prikaži prvo ALLOWED, pa ostale
    shown = set()
    for lbl in ALLOWED_LABELS:
        name = LABEL_NAMES.get(str(lbl), f"label {lbl}")
        print(f"{lbl:>4}  ->  {name:<20}  : {counts.get(lbl, 0)} samples")
        shown.add(lbl)
    for lbl in sorted(counts.keys(), key=lambda x: str(x)):
        if lbl in shown: 
            continue
        name = LABEL_NAMES.get(str(lbl), f"label {lbl}")
        print(f"{lbl:>4}  ->  {name:<20}  : {counts.get(lbl, 0)} samples")
    print("=======================================\n")


class PagedViewer:
    def __init__(self, rows_all, allowed_labels, cols=4, rows_grid=3, simplify_eps=0.0):
        self.rows_all = rows_all[:]           # CELOKUPAN dataset (sve klase)
        self.allowed_labels = list(allowed_labels)
        self.view_indices = build_view_indices(self.rows_all, self.allowed_labels)  # mapiranje za prikaz
        self.cols = cols
        self.rows_grid = rows_grid
        self.per_page = cols * rows_grid
        self.page = 0
        self.simplify_eps = simplify_eps
        self.fig = None
        self.selected_idx = 0    # indeks u okviru TRENUTNE STRANE (0..per_page-1)
        self.axes_page = []      # Axes za klik selekciju

    def total_pages(self):
        n = len(self.view_indices)
        return max(1, (n + self.per_page - 1) // self.per_page)

    def show(self):
        self.fig = plt.figure(figsize=(self.cols*3.2, self.rows_grid*3.0))
        self.fig.patch.set_facecolor("#0A0A0A")
        self.fig.canvas.mpl_connect('key_press_event', self.on_key)
        self.fig.canvas.mpl_connect('button_press_event', self.on_click)
        self.render_page()
        plt.tight_layout()
        plt.show()

    def render_page(self):
        plt.clf()
        self.fig.patch.set_facecolor("#0A0A0A")
        n_total = len(self.view_indices)
        start = self.page * self.per_page
        end = min(start + self.per_page, n_total)
        subset_indices = self.view_indices[start:end]

        vis_slots = min(self.per_page, len(subset_indices))
        self.selected_idx = min(self.selected_idx, max(0, vis_slots - 1))
        self.axes_page = []

        for i in range(self.per_page):
            ax = self.fig.add_subplot(self.rows_grid, self.cols, i+1)
            self.axes_page.append(ax)
            ax.set_facecolor("#121212")
            if i < len(subset_indices):
                global_idx = subset_indices[i]
                label, pts = self.rows_all[global_idx]
                #plot_traj(ax, label, pts, equal=True, simplify_eps=self.simplify_eps)
                name_choice = MODEL_PATHS[choice]["name"]
                if "Pose" in name_choice:
                    plot_pose_subset(ax, label, pts)
                elif "Face" in name_choice:
                    plot_face_subset(ax, label, pts)
                else:
                    plot_traj(ax, label, pts, equal=True, simplify_eps=self.simplify_eps)

                # označi selektovani panel
                if i == self.selected_idx:
                    ax.set_title("[SELECTED] " + ax.get_title(), fontsize=10, color="#FFD54F")
                    for spine in ax.spines.values():
                        spine.set_edgecolor("#FFD54F"); spine.set_linewidth(2.0)
                else:
                    for spine in ax.spines.values():
                        spine.set_edgecolor("#333333"); spine.set_linewidth(1.0)
            else:
                ax.set_axis_off()

        sup = ("Click to select • X delete • ←/→ page • ↑/↓ select • Q/ESC quit  |  "
               f"Page {self.page+1}/{self.total_pages()}  |  items {start+1}-{end} of {n_total}")
        self.fig.suptitle(sup, fontsize=11, color="#FFFFFF")
        self.fig.canvas.draw_idle()

    def on_key(self, event):
        key = event.key
        if key in ['right', 'd']:
            self.page = (self.page + 1) % self.total_pages()
            self.selected_idx = 0
            self.render_page()
        elif key in ['left', 'a']:
            self.page = (self.page - 1) % self.total_pages()
            self.selected_idx = 0
            self.render_page()
        elif key in ['up', 'w']:
            vis = min(self.per_page, len(self.view_indices) - self.page*self.per_page)
            if vis > 0:
                self.selected_idx = (self.selected_idx - 1) % vis
                self.render_page()
        elif key in ['down', 's']:
            vis = min(self.per_page, len(self.view_indices) - self.page*self.per_page)
            if vis > 0:
                self.selected_idx = (self.selected_idx + 1) % vis
                self.render_page()
        elif key in ['x', 'X']:
            self.delete_selected()
        elif key in ['q', 'escape']:
            plt.close(self.fig)

    def on_click(self, event):
        if event.inaxes is None:
            return
        try:
            idx_in_page = self.axes_page.index(event.inaxes)
        except ValueError:
            return
        # da li u tom slotu stvarno ima podatak?
        n_total = len(self.view_indices)
        start = self.page * self.per_page
        end = min(start + self.per_page, n_total)
        if idx_in_page < (end - start):
            self.selected_idx = idx_in_page
            self.render_page()

    def delete_selected(self):
        """Obriši selektovani red iz rows_all, pa osveži view_indices i snimi ceo CSV."""
        n_total = len(self.view_indices)
        if n_total == 0:
            return
        start = self.page * self.per_page
        end = min(start + self.per_page, n_total)
        subset_len = end - start
        if subset_len <= 0:
            return

        # globalni indeks u rows_all:
        global_idx = self.view_indices[start + self.selected_idx]

        # ukloni iz rows_all:
        del self.rows_all[global_idx]

        # rebuild view_indices (jer su indeksi pomereni posle brisanja)
        self.view_indices = build_view_indices(self.rows_all, self.allowed_labels)

        # prilagodi stranu i selekciju
        n_total_new = len(self.view_indices)
        if n_total_new == 0:
            self.page = 0
            self.selected_idx = 0
        else:
            if start >= n_total_new and self.page > 0:
                self.page -= 1
            vis_now = min(self.per_page, max(0, n_total_new - self.page*self.per_page))
            if self.selected_idx >= max(1, vis_now):
                self.selected_idx = max(0, vis_now - 1)

        self.save_all_to_csv()
        self.render_page()

    def save_all_to_csv(self):
        """Snimi CELU kolekciju rows_all nazad u CSV — druge klase ostaju sačuvane."""
        with open(CSV_PATH, 'w', encoding='utf-8') as f:
            for lbl, pts in self.rows_all:
                row = [str(lbl)] + [str(v) for p in pts for v in p]
                f.write(",".join(row) + "\n")


def main():
    rows_all = load_rows_all(CSV_PATH)  # <<< učitaj SVE (bez filtera)
    if not rows_all:
        print("CSV empty or invalid.")
        return

    print_label_summary(rows_all)

    viewer = PagedViewer(rows_all,
                         allowed_labels=ALLOWED_LABELS,
                         cols=GRID_COLS,
                         rows_grid=GRID_ROWS,
                         simplify_eps=SIMPLIFY_EPS)
    viewer.show()


if __name__ == "__main__":
    main()
