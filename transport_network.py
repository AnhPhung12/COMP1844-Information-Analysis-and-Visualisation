import numpy as np
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

# AI use declaration: I used AI as a learning aid to understand graph rotation and node connection/removal. I designed and wrote these features myself.
# Data source: lzytim (n.d.), "Full list of MRT and LRT stations in Singapore"
# [Dataset], Kaggle: https://www.kaggle.com/datasets/lzytim/full-list-of-mrt-and-lrt-stations-in-singapore
# The dataset was downloaded and saved locally as singapore.xlsx. The program
# loads station coordinates from that workbook; the selected consecutive
# station sequences are defined in lines_config below.
# Distances are Haversine straight-line estimates from the station coordinates.
#
# HOW TO RUN IN WINDOWS TERMINAL / POWERSHELL:
# 1. Keep this source file and singapore.xlsx in the same folder.
# 2. Open Terminal or PowerShell in that folder.
# 3. Run: python .\COMP1844_coursework.txt or python .\COMP1844_coursework.py
# 4. The terminal prints the network statistics, then the interactive graph opens.
# 5. Use the control panel to choose units, rotate the graph, or add/remove a
#    custom link by selecting two stations. If singapore.xlsx is missing, the
#    program uses the built-in fallback coordinates.

# Keep references to GUI widgets so they are not garbage-collected.
gui_controls = {}

def calculate_haversine(lat1, lon1, lat2, lon2):
    """Estimate the straight-line distance between two stations from GPS coordinates (km)."""
    r = 6371.0
    dlat = np.radians(lat2 - lat1)
    dlon = np.radians(lon2 - lon1)
    a = (np.sin(dlat / 2.0) ** 2 +
         np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * np.sin(dlon / 2.0) ** 2)
    c = 2.0 * np.arctan2(np.sqrt(a), np.sqrt(1.0 - a))
    return round(float(r * c), 2)

def main():
    # -------------------------------------------------------------------------
    # 1. CONFIGURE DATA FOR FIVE MRT LINES (EXPANDED FROM COURSEWORK FIGURE 1)
    # -------------------------------------------------------------------------
    lines_config = {
        'Downtown Line': {
            'color': '#005ec4',
            'stations': ['Mattar', 'MacPherson', 'Ubi', 'Kaki Bukit', 'Bedok North']
        },
        'Circle Line': {
            'color': '#fa9e0d',
            'stations': ['Bishan', 'Lorong Chuan', 'Serangoon', 'Bartley', 'Tai Seng',
                         'MacPherson', 'Paya Lebar', 'Dakota']
        },
        'East-West Line': {
            'color': '#009645',
            'stations': ['Aljunied', 'Paya Lebar', 'Eunos', 'Kembangan', 'Bedok']
        },
        'North East Line': {
            'color': '#8f44ad',
            'stations': ['Potong Pasir', 'Woodleigh', 'Serangoon', 'Kovan', 'Hougang']
        },
        'North-South Line': {
            'color': '#d42e12',
            'stations': ['Toa Payoh', 'Braddell', 'Bishan', 'Ang Mo Kio', 'Yio Chu Kang']
        }
    }

    station_coords = {}
    try:
        df = pd.read_excel('singapore.xlsx')
        df['station_name'] = df['station_name'].astype(str).str.strip()
        for _, row in df.iterrows():
            name = row['station_name']
            if name not in station_coords:
                station_coords[name] = (float(row['latitude']), float(row['longitude']))
    except Exception:
        station_coords = {
            'Mattar': (1.326877, 103.883248), 'MacPherson': (1.326150, 103.889299),
            'Ubi': (1.329974, 103.899227), 'Kaki Bukit': (1.334967, 103.908459),
            'Bedok North': (1.334742, 103.917997), 'Dakota': (1.308548, 103.889065),
            'Paya Lebar': (1.317247, 103.892261), 'Tai Seng': (1.335142, 103.888389),
            'Bartley': (1.342501, 103.879809), 'Serangoon': (1.349753, 103.873646),
            'Lorong Chuan': (1.351619, 103.864115), 'Bishan': (1.350839, 103.848144),
            'Aljunied': (1.316433, 103.882906), 'Eunos': (1.319784, 103.903226),
            'Kembangan': (1.321038, 103.912948), 'Bedok': (1.323980, 103.930036),
            'Potong Pasir': (1.331379, 103.869058), 'Woodleigh': (1.339190, 103.870818),
            'Kovan': (1.360179, 103.885064), 'Hougang': (1.371285, 103.892381),
            'Toa Payoh': (1.332629, 103.847502), 'Braddell': (1.340469, 103.846799),
            'Ang Mo Kio': (1.369933, 103.849558), 'Yio Chu Kang': (1.381756, 103.844947)
        }

    # -------------------------------------------------------------------------
    # 2. INITIALIZE THE GRAPH
    # -------------------------------------------------------------------------
    g = nx.Graph()
    for line_name, info in lines_config.items():
        stations = info['stations']
        for i in range(len(stations) - 1):
            st1, st2 = stations[i], stations[i + 1]
            lat1, lon1 = station_coords[st1]
            lat2, lon2 = station_coords[st2]
            dist_km = calculate_haversine(lat1, lon1, lat2, lon2)
            dist_miles = round(dist_km * 0.621371, 2)
            g.add_edge(st1, st2, line=line_name, color=info['color'], km=dist_km, miles=dist_miles, custom=False)

    # -------------------------------------------------------------------------
    # 3. TASK 2: CALCULATE NETWORK STATISTICS
    # -------------------------------------------------------------------------
    def get_stats():
        tot_km = sum(attrs['km'] for _, _, attrs in g.edges(data=True))
        tot_mi = sum(attrs['miles'] for _, _, attrs in g.edges(data=True))
        edges_count = g.number_of_edges()
        a_km = tot_km / edges_count if edges_count > 0 else 0
        a_mi = tot_mi / edges_count if edges_count > 0 else 0
        return tot_km, tot_mi, a_km, a_mi

    tot_km, tot_mi, a_km, a_mi = get_stats()
    print("=========================================================")
    print("           COMP1844 - TASK 2: NETWORK STATISTICS         ")
    print("=========================================================")
    print(f"Total lines: {len(lines_config)}")
    print(f"Total stations: {g.number_of_nodes()}")
    print(f"Total connections: {g.number_of_edges()}")
    print(f"Network is connected: {nx.is_connected(g)}")
    print("---------------------------------------------------------")
    print(f"Total length: {tot_km:.2f} km  |  {tot_mi:.2f} miles")
    print(f"Average distance: {a_km:.2f} km   |  {a_mi:.2f} miles")
    print("=========================================================\n")

    current_unit = ['km']
    current_angle = [0.0]

    # -------------------------------------------------------------------------
    # 4. POSITIONS (REAL GPS LON/LAT) AND OFFSETS TO PREVENT LABEL OVERLAP
    # -------------------------------------------------------------------------
    base_pos = {name: (lon, lat) for name, (lat, lon) in station_coords.items()
                if any(name in info['stations'] for info in lines_config.values())}

    base_offsets = {
        'Bishan': (-0.0065, 0.0),
        'Ang Mo Kio': (-0.0075, 0.0),
        'Braddell': (-0.0065, 0.0),
        'Toa Payoh': (-0.0070, 0.0),
        'Yio Chu Kang': (-0.0080, 0.0),
        'Serangoon': (0.0, 0.0045),
        'Lorong Chuan': (-0.0020, 0.0045),
        'Bartley': (0.0055, 0.0025),
        'Tai Seng': (0.0065, 0.0),
        'MacPherson': (-0.0080, 0.0035),
        'Paya Lebar': (0.0070, -0.0028),
        'Dakota': (0.0055, 0.0),
        'Potong Pasir': (-0.0075, -0.0025),
        'Woodleigh': (0.0065, -0.0025),
        'Kovan': (-0.0055, 0.0030),
        'Hougang': (0.0060, 0.0025),
        'Mattar': (-0.0055, -0.0030),
        'Ubi': (0.0045, -0.0030),
        'Kaki Bukit': (-0.0065, 0.0030),
        'Bedok North': (0.0065, 0.0030),
        'Aljunied': (-0.0060, -0.0028),
        'Eunos': (0.0048, -0.0030),
        'Kembangan': (0.0065, -0.0030),
        'Bedok': (0.0, 0.0042)
    }

    map_extent = [103.820801, 103.952637, 1.274309, 1.406109]
    view_extent = [103.815000, 103.955000, 1.280000, 1.394000]
    cx = (view_extent[0] + view_extent[1]) / 2.0
    cy = (view_extent[2] + view_extent[3]) / 2.0

    def compute_positions_and_labels(angle_deg):
        rad = np.radians(angle_deg)
        cos_a, sin_a = np.cos(rad), np.sin(rad)
        r_pos = {}
        r_labels = {}
        for k, (x, y) in base_pos.items():
            dx, dy = x - cx, y - cy
            rx = cos_a * dx - sin_a * dy + cx
            ry = sin_a * dx + cos_a * dy + cy
            r_pos[k] = (rx, ry)

            odx, ody = base_offsets[k]
            rodx = cos_a * odx - sin_a * ody
            rody = sin_a * odx + cos_a * ody
            r_labels[k] = (rx + rodx, ry + rody)
        return r_pos, r_labels

    # -------------------------------------------------------------------------
    # 5. INITIALIZE THE WINDOW AND LAYOUT
    # -------------------------------------------------------------------------
    fig = plt.figure(figsize=(16, 10), facecolor='#ffffff')

    # Graph axes (left side)
    ax = fig.add_axes([0.04, 0.08, 0.70, 0.84])
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color('#000000')
        spine.set_linewidth(1.8)
    ax.set_xticks([])
    ax.set_yticks([])

    ax.set_xlim(view_extent[0], view_extent[1])
    ax.set_ylim(view_extent[2], view_extent[3])

    # Control panel background (right side)
    ax_panel = fig.add_axes([0.76, 0.08, 0.22, 0.84])
    for spine in ax_panel.spines.values():
        spine.set_visible(True)
        spine.set_color('#7f8c8d')
        spine.set_linewidth(1.2)
    ax_panel.set_xticks([])
    ax_panel.set_yticks([])
    ax_panel.set_facecolor('#f8f9fa')

    # -------------------------------------------------------------------------
    # 6. NETWORK RENDERING FUNCTION
    # -------------------------------------------------------------------------
    edge_artists = []
    edge_label_artists = []
    node_artists = []
    text_artists = []
    highlight_artist = [None]
    selected_click_node = [None]
    map_artist = [None]
    map_enabled = [True]
    map_path = ['singapore_map.png']

    def update_map_background():
        if map_artist[0] is not None:
            map_artist[0].remove()
            map_artist[0] = None
        if map_enabled[0]:
            try:
                cur_xlim = ax.get_xlim()
                cur_ylim = ax.get_ylim()
                img = plt.imread(map_path[0])
                map_artist[0] = ax.imshow(
                    img,
                    extent=map_extent,
                    aspect='auto', alpha=0.78, zorder=0
                )
                map_artist[0].set_transform(
                    plt.matplotlib.transforms.Affine2D().rotate_deg_around(cx, cy, current_angle[0]) + ax.transData
                )
                ax.set_xlim(cur_xlim)
                ax.set_ylim(cur_ylim)
            except Exception:
                map_enabled[0] = False
                return False
        return True

    def render_network():
        for coll in edge_artists:
            coll.remove()
        edge_artists.clear()

        for txt in edge_label_artists:
            txt.remove()
        edge_label_artists.clear()

        for n_art in node_artists:
            n_art.remove()
        node_artists.clear()

        for t_art in text_artists:
            t_art.remove()
        text_artists.clear()

        unit = current_unit[0]
        pos, label_pos = compute_positions_and_labels(current_angle[0])
        if map_artist[0] is not None:
            map_artist[0].set_transform(
                plt.matplotlib.transforms.Affine2D().rotate_deg_around(cx, cy, current_angle[0]) + ax.transData
            )

        for u, v, data in g.edges(data=True):
            is_custom = data.get('custom', False)
            style = 'dashed' if is_custom else 'solid'
            width = 3.2 if is_custom else 4.2
            # White halo behind each line so routes stand out clearly over the map
            halo = nx.draw_networkx_edges(
                g, pos, edgelist=[(u, v)],
                edge_color='#ffffff',
                style=style,
                width=width + 2.8,
                alpha=0.9,
                ax=ax
            )
            halo.set_zorder(2)
            edge_artists.append(halo)

            l_edge = nx.draw_networkx_edges(
                g, pos, edgelist=[(u, v)],
                edge_color=data['color'],
                style=style,
                width=width,
                ax=ax
            )
            l_edge.set_zorder(3)
            edge_artists.append(l_edge)

        interchanges = [n for n in g.nodes() if g.degree(n) > 2 or n in ['MacPherson', 'Paya Lebar', 'Serangoon', 'Bishan']]
        regulars = [n for n in g.nodes() if n not in interchanges]
        reg_colors = [list(g.edges(n, data=True))[0][2]['color'] for n in regulars]

        # Load custom colored MRT train icons (one per line colour)
        icon_files = {
            '#005ec4': 'icons/train_blue.png',
            '#fa9e0d': 'icons/train_orange.png',
            '#009645': 'icons/train_green.png',
            '#8f44ad': 'icons/train_purple.png',
            '#d42e12': 'icons/train_red.png',
        }
        loaded_icons = {}
        for hex_col, path in icon_files.items():
            try:
                loaded_icons[hex_col] = plt.imread(path)
            except Exception:
                pass

        # Custom Station Hub icon (house/station roof badge) for interchange stations
        station_verts = [
            (-0.85, -0.65), (0.85, -0.65), (0.85, 0.25), (0.0, 0.90), (-0.85, 0.25), (-0.85, -0.65)
        ]
        station_codes = [
            plt.matplotlib.path.Path.MOVETO,
            plt.matplotlib.path.Path.LINETO, plt.matplotlib.path.Path.LINETO,
            plt.matplotlib.path.Path.LINETO, plt.matplotlib.path.Path.LINETO,
            plt.matplotlib.path.Path.CLOSEPOLY
        ]
        station_marker = plt.matplotlib.path.Path(station_verts, station_codes)

        if len(loaded_icons) == len(icon_files):
            for n, col in zip(regulars, reg_colors):
                img_box = plt.matplotlib.offsetbox.OffsetImage(loaded_icons[col], zoom=0.26)
                ab = plt.matplotlib.offsetbox.AnnotationBbox(img_box, pos[n], frameon=False, zorder=5)
                ax.add_artist(ab)
                node_artists.append(ab)
        else:
            n1 = ax.scatter(
                [pos[n][0] for n in regulars], [pos[n][1] for n in regulars],
                c=reg_colors, marker='o', edgecolors='#ffffff', linewidths=1.8, s=300, zorder=4
            )
            node_artists.append(n1)

        n2 = ax.scatter(
            [pos[n][0] for n in interchanges], [pos[n][1] for n in interchanges],
            c='#f1f5f9', marker=station_marker, edgecolors='#1e293b', linewidths=2.2, s=440, zorder=6
        )
        node_artists.append(n2)

        for node in pos:
            rx, ry = label_pos[node]
            weight = 'bold' if node in interchanges else 'normal'
            t = ax.text(
                rx, ry, node, fontsize=9.2, fontweight=weight, ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.25', facecolor='white', edgecolor='#64748b', alpha=0.95, lw=0.8),
                zorder=8
            )
            text_artists.append(t)

        edge_labels = {(u, v): f"{data[unit]}" for u, v, data in g.edges(data=True)}
        lbls = nx.draw_networkx_edge_labels(
            g, pos, edge_labels=edge_labels, font_size=8, font_color='#1a202c', rotate=True, ax=ax,
            bbox=dict(boxstyle='square,pad=0.15', facecolor='#ffffff', edgecolor='none', alpha=0.95)
        )
        for lbl_txt in lbls.values():
            lbl_txt.set_zorder(7)
        edge_label_artists.extend(lbls.values())

        t_km, t_mi, a_k, a_m = get_stats()
        cur_tot = t_km if unit == 'km' else t_mi
        cur_avg = a_k if unit == 'km' else a_m
        ax.set_title(
            f"Singapore Transport Network (Distances in {unit.upper()})\n"
            f"Total Length: {cur_tot:.2f} {unit}  |  Average Distance: {cur_avg:.2f} {unit}",
            fontsize=11, fontweight='bold', pad=12
        )

    legend_elements = [Line2D([0], [0], color=info['color'], lw=2.5, label=line_name) for line_name, info in lines_config.items()]
    legend_elements.append(Line2D([0], [0], color='#2c3e50', lw=2.5, linestyle='--', label='User Custom Link'))
    key_legend = ax.legend(
        handles=legend_elements, loc='lower right', title='Key',
        frameon=True, facecolor='white', edgecolor='black', framealpha=1.0,
        fontsize=7.8, title_fontsize=8.5, handlelength=1.6, labelspacing=0.35, borderpad=0.45
    )
    key_legend.get_frame().set_linewidth(1.2)

    update_map_background()
    render_network()

    # -------------------------------------------------------------------------
    # 7. CONTROL PANEL LAYOUT (SPACED TO PREVENT OVERLAPPING)
    # -------------------------------------------------------------------------
    # Control panel title
    fig.text(0.87, 0.895, "CONTROL PANEL", ha='center', va='center', fontsize=12, fontweight='bold', color='#1e293b')

    # Section 1: Rotate the graph
    fig.text(0.87, 0.850, "1. ROTATE GRAPH ANGLE", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#334155')
    ax_slider = fig.add_axes([0.80, 0.805, 0.14, 0.028])
    gui_controls['slider'] = plt.matplotlib.widgets.Slider(ax_slider, 'Angle ', -180, 180, valinit=0, valstep=5, valfmt='%0.0f°')

    def on_angle_change(val):
        current_angle[0] = val
        if highlight_artist[0]:
            highlight_artist[0].remove()
            highlight_artist[0] = None
            selected_click_node[0] = None
        render_network()
        fig.canvas.draw_idle()

    gui_controls['slider'].on_changed(on_angle_change)

    # Section 2: Select the distance unit
    fig.text(0.87, 0.755, "2. SELECT UNIT", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#334155')
    ax_radio = fig.add_axes([0.78, 0.675, 0.18, 0.060], facecolor='#ffffff')
    gui_controls['radio'] = plt.matplotlib.widgets.RadioButtons(ax_radio, ('Kilometers (km)', 'Miles (miles)'), active=0)

    ax_tb_u = fig.add_axes([0.835, 0.625, 0.125, 0.032])
    gui_controls['tb_unit'] = plt.matplotlib.widgets.TextBox(ax_tb_u, 'Type: ', initial='km')

    syncing_unit = [False]

    def apply_unit(unit_str):
        if syncing_unit[0]:
            return
        syncing_unit[0] = True
        try:
            clean = unit_str.strip().lower()
            new_unit = 'miles' if 'mi' in clean else 'km'
            current_unit[0] = new_unit
            if gui_controls['tb_unit'].text.strip().lower() != new_unit:
                gui_controls['tb_unit'].set_val(new_unit)
            target_idx = 1 if new_unit == 'miles' else 0
            if gui_controls['radio'].value_selected != ('Miles (miles)' if target_idx == 1 else 'Kilometers (km)'):
                gui_controls['radio'].set_active(target_idx)
            render_network()
            fig.canvas.draw_idle()
        finally:
            syncing_unit[0] = False

    gui_controls['radio'].on_clicked(lambda label: apply_unit('miles' if 'miles' in label.lower() else 'km'))
    gui_controls['tb_unit'].on_submit(apply_unit)

    # Section 3: Connect or disconnect stations
    fig.text(0.87, 0.570, "3. CONNECT / DISCONNECT", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#334155')
    fig.text(0.87, 0.545, "(Click 2 nodes to Add or Remove)", ha='center', va='center', fontsize=8, color='#64748b')

    ax_from = fig.add_axes([0.835, 0.495, 0.125, 0.032])
    gui_controls['tb_from'] = plt.matplotlib.widgets.TextBox(ax_from, 'From: ', initial='')

    ax_to = fig.add_axes([0.835, 0.448, 0.125, 0.032])
    gui_controls['tb_to'] = plt.matplotlib.widgets.TextBox(ax_to, 'To: ', initial='')

    ax_btn = fig.add_axes([0.78, 0.388, 0.18, 0.042])
    gui_controls['btn'] = plt.matplotlib.widgets.Button(ax_btn, 'Toggle Connection', color='#2563eb', hovercolor='#1d4ed8')
    gui_controls['btn'].label.set_color('white')
    gui_controls['btn'].label.set_fontweight('bold')

    # Section 4: Background Map Image
    fig.text(0.87, 0.340, "4. MAP BACKGROUND", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#334155')
    ax_tb_map = fig.add_axes([0.835, 0.290, 0.125, 0.032])
    gui_controls['tb_map'] = plt.matplotlib.widgets.TextBox(ax_tb_map, 'Map: ', initial=map_path[0])

    init_map_lbl = 'Map: ON' if map_enabled[0] else 'Map: OFF'
    init_map_col = '#059669' if map_enabled[0] else '#64748b'
    ax_btn_map = fig.add_axes([0.78, 0.232, 0.18, 0.042])
    gui_controls['btn_map'] = plt.matplotlib.widgets.Button(ax_btn_map, init_map_lbl, color=init_map_col, hovercolor='#047857')
    gui_controls['btn_map'].label.set_color('white')
    gui_controls['btn_map'].label.set_fontweight('bold')

    txt_status = fig.text(0.87, 0.195, "Status: Ready\n* Drag slider to rotate\n* Click 2 nodes to link/delete",
                          ha='center', va='top', fontsize=8.5, color='#334155', linespacing=1.45)

    def set_map_state(enable, path_str=None):
        if path_str is not None and path_str.strip():
            map_path[0] = path_str.strip()
        map_enabled[0] = enable
        ok = update_map_background()
        if map_enabled[0] and ok:
            gui_controls['btn_map'].label.set_text('Map: ON')
            gui_controls['btn_map'].color = '#059669'
            gui_controls['btn_map'].ax.set_facecolor('#059669')
            txt_status.set_text(f"Map Loaded:\n{map_path[0]}")
        elif not ok:
            gui_controls['btn_map'].label.set_text('Map: OFF')
            gui_controls['btn_map'].color = '#64748b'
            gui_controls['btn_map'].ax.set_facecolor('#64748b')
            txt_status.set_text(f"Map Error!\nNot found: {map_path[0]}")
        else:
            gui_controls['btn_map'].label.set_text('Map: OFF')
            gui_controls['btn_map'].color = '#64748b'
            gui_controls['btn_map'].ax.set_facecolor('#64748b')
            txt_status.set_text("Map Background: OFF")
        fig.canvas.draw_idle()

    gui_controls['btn_map'].on_clicked(lambda evt: set_map_state(not map_enabled[0], gui_controls['tb_map'].text))
    gui_controls['tb_map'].on_submit(lambda text: set_map_state(True, text))

    def toggle_connection_between(st1, st2):
        name_map = {n.lower(): n for n in base_pos.keys()}
        st1_clean, st2_clean = st1.strip().lower(), st2.strip().lower()

        if st1_clean not in name_map or st2_clean not in name_map:
            txt_status.set_text("Status: Error!\nInvalid station name(s)")
            fig.canvas.draw_idle()
            return

        u = name_map[st1_clean]
        v = name_map[st2_clean]

        if u == v:
            txt_status.set_text("Status: Same station!\nChoose 2 different nodes")
            fig.canvas.draw_idle()
            return

        if g.has_edge(u, v):
            edge_data = g.get_edge_data(u, v)
            if edge_data.get('custom', False):
                g.remove_edge(u, v)
                gui_controls['tb_from'].set_val('')
                gui_controls['tb_to'].set_val('')
                txt_status.set_text(f"Removed Link:\n{u} <-/-> {v}\n(Edge deleted!)")
            else:
                txt_status.set_text(f"Cannot remove!\n{u} <-> {v}\nis a main MRT line")
        else:
            lat1, lon1 = station_coords[u]
            lat2, lon2 = station_coords[v]
            dist_km = calculate_haversine(lat1, lon1, lat2, lon2)
            dist_miles = round(dist_km * 0.621371, 2)
            g.add_edge(u, v, line='Custom Link', color='#2c3e50', km=dist_km, miles=dist_miles, custom=True)
            gui_controls['tb_from'].set_val(u)
            gui_controls['tb_to'].set_val(v)
            txt_status.set_text(f"Added Link:\n{u} <--> {v}\n({dist_km} km / {dist_miles} mi)")

        render_network()
        fig.canvas.draw_idle()

    gui_controls['btn'].on_clicked(lambda evt: toggle_connection_between(gui_controls['tb_from'].text, gui_controls['tb_to'].text))

    # Handle mouse clicks using the graph's rotated coordinates
    def on_click(event):
        if event.inaxes != ax:
            return

        click_x, click_y = event.xdata, event.ydata
        pos, _ = compute_positions_and_labels(current_angle[0])
        nearest = None
        min_d = 0.0035
        for name, (px, py) in pos.items():
            d = np.hypot(click_x - px, click_y - py)
            if d < min_d:
                min_d = d
                nearest = name

        if nearest is None:
            selected_click_node[0] = None
            if highlight_artist[0]:
                highlight_artist[0].remove()
                highlight_artist[0] = None
                fig.canvas.draw_idle()
            return

        if selected_click_node[0] is None:
            selected_click_node[0] = nearest
            gui_controls['tb_from'].set_val(nearest)
            x1, y1 = pos[nearest]
            highlight_artist[0] = ax.scatter([x1], [y1], s=480, facecolors='none', edgecolors='#e74c3c', linewidths=3.0, zorder=10)
            txt_status.set_text(f"Selected: {nearest}\nClick 2nd node to Add/Remove")
            fig.canvas.draw_idle()
        else:
            first = selected_click_node[0]
            second = nearest
            gui_controls['tb_to'].set_val(second)
            if highlight_artist[0]:
                highlight_artist[0].remove()
                highlight_artist[0] = None
            selected_click_node[0] = None
            toggle_connection_between(first, second)

    fig.canvas.mpl_connect('button_press_event', on_click)

    # Zoom in or out with the mouse wheel while the pointer is over the graph.
    def on_scroll(event):
        if event.inaxes != ax or event.xdata is None or event.ydata is None:
            return

        zoom_factor = 1 / 1.2 if event.button == 'up' else 1.2
        x_left, x_right = ax.get_xlim()
        y_bottom, y_top = ax.get_ylim()
        x_range = (x_right - x_left) * zoom_factor
        y_range = (y_top - y_bottom) * zoom_factor

        rel_x = (event.xdata - x_left) / (x_right - x_left)
        rel_y = (event.ydata - y_bottom) / (y_top - y_bottom)
        ax.set_xlim(event.xdata - x_range * rel_x,
                    event.xdata + x_range * (1 - rel_x))
        ax.set_ylim(event.ydata - y_range * rel_y,
                    event.ydata + y_range * (1 - rel_y))
        fig.canvas.draw_idle()

    fig.canvas.mpl_connect('scroll_event', on_scroll)

    plt.show()

if __name__ == '__main__':
    main()
