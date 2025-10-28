import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio
import os

# ══════════════════════════════════════════════════════════════════════════════════════
# ══════════════════════════ CONFIGURATION POUR HF SPACES ══════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
# Configuration Plotly spécifique pour HF
pio.renderers.default = "browser"
pio.templates.default = "plotly_white"

# Configuration Streamlit
st.set_page_config(
    page_title="Dashboard GetAround", 
    layout="wide", 
    page_icon="🚗",
    initial_sidebar_state="collapsed"
)

# CSS pour améliorer l'affichage sur HF
st.markdown("""
<style>
    .reportview-container {
        margin-top: -2em;
    }
    #MainMenu {visibility: hidden;}
    .stDeployButton {display:none;}
    footer {visibility: hidden;}
    #stDecoration {display:none;}
    
    /* Améliorer l'affichage des graphiques */
    .js-plotly-plot .plotly .modebar {
        display: none !important;
    }
    
    /* Réduire l'espacement */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 0rem;
        padding-left: 5rem;
        padding-right: 5rem;
    }
    
    /* Style pour les conteneurs de graphiques */
    .stPlotlyChart {
        background-color: white;
        border-radius: 5px;
        padding: 10px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════════════
# ══════════════════════════ GESTION DES CHEMINS DE FICHIERS ═══════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
@st.cache_data
def get_data_path(filename):
    """Fonction pour gérer les chemins de fichiers sur HF"""
    possible_paths = [
        filename,
        f"data_extracted/{filename}",
        f"./{filename}",
        f"./data_extracted/{filename}"
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    return None

# ══════════════════════════════════════════════════════════════════════════════════════
# ════════════════════════════ ENCADRÉ D'INTRODUCTION ══════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
st.markdown("""
# 🚗 Dashboard GetAround

Les utilisateurs de la plateforme Getaround rendent souvent leur location avec du retard.
Certains de ces retards impactent la location suivante et donc l'expérience d'autres utilisateurs.
Afin de remédier à ces mécontentements, Getaround réfléchit à mettre en place une mesure :
**imposer un écart minimum entre deux réservations d'un même véhicule.**

### Ce dashboard permet d'explorer :
- Le nombre de locations potentiellement affectées par la mesure
- Le nombre de retards et de locations impactées par ces derniers  
- Le nombre de locations affectées par la mesure
- Le nombre de cas problématiques résolus par la mesure
- Le rapport cas résolus / locations affectées
""")

# ══════════════════════════════════════════════════════════════════════════════════════
# ══════════════════════════ GLOSSAIRE DES CONCEPTS CLÉS ═══════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
st.info("👉 Ouvrez le glossaire ci-dessous pour comprendre les termes clés !")
with st.expander("📖 Glossaire : Comprendre les termes utilisés", expanded=False):
    st.markdown("""
    ### 🔑 Concepts clés de l'analyse
    
    **Location "potentiellement affectée par la mesure"** 🎯  
    Location qui suit une autre location du même véhicule (`is_following_rental=1`). 
    Si un délai minimum est imposé, ces locations pourraient être décalées ou annulées.
    
    **Location "affectée par la mesure"** ⚠️  
    Location dont le `time_delta` avec la précédente location est **inférieur au seuil** imposé.
    Exemple : Avec un seuil de 60 min, toute location avec `time_delta < 60` est affectée.
    
    **Location "impactée par un retard"** 😡  
    Location qui **doit attendre** car le retard de la location précédente déborde sur son heure de début.
    Condition : `previous_delay > time_delta` (le retard absorbe tout le temps tampon).
    
    **Cas problématique "résolu"** ✅  
    Situation où une location aurait été impactée par un retard, mais qui serait **évitée** 
    si le délai minimum avait été en place (car `previous_delay < threshold`).
    
    **Données cumulatives vs incrémentales** 📊  
    - **Cumulatif** : Total depuis 0 jusqu'à ce seuil (ex: `nb_a`, `nb_s`)
    - **Incrémental** : Uniquement cette tranche de 30 min (ex: `nb_affected`, `nb_solved`)
    """)

# ══════════════════════════════════════════════════════════════════════════════════════
# ═════════════════════════ COULEURS ET CONFIGURATION PLOTLY ═══════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
colors = {"all_checkin": "#636EFA", "mobile": "#EF553B", "connect": "#00CC96"}
contrast_colors = ["#636EFA", "#FF9633"]

# Configuration par défaut pour tous les graphiques
default_layout = dict(
    font=dict(family="Arial, sans-serif", size=12),
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(l=60, r=60, t=80, b=60),
    hovermode="closest",
    showlegend=True,
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    )
)

# ══════════════════════════════════════════════════════════════════════════════════════
# ══════════════════════════════ CHARGEMENT DES DONNÉES ════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
@st.cache_data
def load_csv_safe(path, index_col=None):
    try:
        if path and os.path.exists(path):
            return pd.read_csv(path, index_col=index_col)
    except Exception as e:
        st.error(f"Erreur chargement CSV {path}: {e}")
    return pd.DataFrame()

@st.cache_data  
def load_excel_safe(path, nrows=None):
    try:
        if path and os.path.exists(path):
            return pd.read_excel(path, nrows=nrows)
    except Exception as e:
        st.error(f"Erreur chargement Excel {path}: {e}")
    return pd.DataFrame()

# Chargement des données
with st.spinner("Chargement des données..."):
    solved_path = get_data_path("solved_and_affected.csv")
    stats_path = get_data_path("stats.csv") 
    excel_path = get_data_path("get_around_delay_analysis.xlsx")
    
    df_solved_and_affected = load_csv_safe(solved_path, index_col=0)
    df_stats = load_csv_safe(stats_path, index_col=0)
    df = load_excel_safe(excel_path, nrows=500)

# Vérification des données
if df_solved_and_affected.empty and df_stats.empty and df.empty:
    st.error("❌ Aucune donnée n'a pu être chargée. Vérifiez la présence des fichiers.")
    st.stop()

# ══════════════════════════════════════════════════════════════════════════════════════
# ══════════════════════════ FONCTIONS GRAPHIQUES OPTIMISÉES ═══════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
def create_plotly_config():
    """Configuration Plotly optimisée pour HF"""
    return {
        'displayModeBar': False,
        'staticPlot': False,
        'responsive': True,
        'displaylogo': False,
        'modeBarButtonsToRemove': ['pan2d', 'lasso2d', 'select2d', 'resetScale2d']
    }

def create_bar_chart(x_data, y_data_list, names, title, y_title, colors_list=None, is_percentage=False):
    """Création de graphiques en barres optimisée"""
    
    fig = go.Figure()
    
    for i, y_data in enumerate(y_data_list):
        # Gestion des couleurs : si une seule série avec plusieurs couleurs pour chaque barre
        if len(y_data_list) == 1 and colors_list and len(colors_list) == len(x_data):
            # Une couleur par catégorie (x_data)
            color = colors_list
        else:
            # Une couleur par série
            color = colors_list[i] if colors_list and i < len(colors_list) else None
        
        # Formatage du texte
        if is_percentage:
            text_values = [f"{v:.1f}%" for v in y_data]
        else:
            text_values = [f"{v:,.0f}" if v >= 1000 else f"{v}" for v in y_data]
        
        fig.add_trace(go.Bar(
            x=x_data,
            y=y_data,
            name=names[i],
            marker_color=color,
            text=text_values,
            textposition="outside",
            hovertemplate=f'<b>{names[i]}</b><br>' +
                         'Catégorie: %{x}<br>' +
                         'Valeur: %{y}<br>' +
                         '<extra></extra>'
        ))
    
    # Layout optimisé
    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor='center', font=dict(size=16)),
        xaxis_title="Type de check-in",
        yaxis_title=y_title,
        barmode='group',
        height=450,
        **default_layout
    )
    
    return fig

def create_stacked_histogram(df_data, columns, agg_functions, scope_key):
    """Histogrammes empilés optimisés"""
    
    if df_data.empty:
        st.warning("⚠️ Données non disponibles")
        return
    
    scope = st.selectbox(
        "Type de check-in:", 
        ["all_checkin", "mobile", "connect"], 
        key=scope_key,
        help="Sélectionnez le type de check-in à analyser"
    )
    
    # Vérification des colonnes
    missing_cols = set(columns) - set(df_data.columns)
    if missing_cols:
        st.error(f"❌ Colonnes manquantes: {missing_cols}")
        return
    
    try:
        # Filtrage des données
        df_scope = df_data[df_data["scope"] == scope]
        if df_scope.empty:
            st.warning(f"⚠️ Aucune donnée pour: {scope}")
            return
        
        # Création des sous-graphiques
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.15,
            subplot_titles=("Nombre absolu", "Pourcentage")
        )
        
        for i, (col, agg_func) in enumerate(zip(columns, agg_functions)):
            # Agrégation des données
            df_agg = df_scope.groupby("threshold", as_index=False)[col].agg(agg_func)
            
            # Formatage du texte
            if agg_func == "sum":
                text_values = [f"{v:,.0f}" for v in df_agg[col]]
            else:
                text_values = [f"{v:.1f}%" for v in df_agg[col]]
            
            fig.add_trace(
                go.Bar(
                    x=df_agg["threshold"],
                    y=df_agg[col],
                    marker_color=colors[scope],
                    text=text_values,
                    textposition="auto",
                    showlegend=False,
                    hovertemplate='Seuil: %{x}<br>Valeur: %{y}<extra></extra>'
                ),
                row=i+1, col=1
            )
            
            if agg_func != "sum":
                fig.update_yaxes(ticksuffix=" %", row=i+1, col=1)
        
        fig.update_layout(
            height=600,
            title=dict(text=f"Analyse par seuil - {scope.replace('_', ' ').title()}", 
                      x=0.5, xanchor='center'),
            xaxis_title="Seuil (tranches de 30 minutes)",
            **default_layout
        )
        
        st.plotly_chart(fig, use_container_width=True, config=create_plotly_config())
        
    except Exception as e:
        st.error(f"❌ Erreur création graphique: {e}")

def create_ratio_chart(df_data, ratio_col, y_label, scope_key):
    """Graphiques de ratio optimisés"""
    
    if df_data.empty:
        st.warning("⚠️ Données non disponibles")
        return
        
    scope = st.selectbox(
        "Type de check-in:", 
        ["all_checkin", "mobile", "connect"], 
        key=scope_key
    )
    
    if ratio_col not in df_data.columns:
        st.error(f"❌ Colonne '{ratio_col}' introuvable")
        return
    
    try:
        df_scope = df_data[df_data["scope"] == scope]
        if df_scope.empty:
            st.warning(f"⚠️ Aucune donnée pour: {scope}")
            return
        
        fig = go.Figure(
            go.Bar(
                x=df_scope["threshold"],
                y=df_scope[ratio_col],
                marker_color=colors[scope],
                text=[f"{v:.2f}" for v in df_scope[ratio_col]],
                textposition="outside",
                hovertemplate='Seuil: %{x}<br>Ratio: %{y:.3f}<extra></extra>'
            )
        )
        
        fig.update_layout(
            title=dict(text=f"{y_label} - {scope.replace('_', ' ').title()}", 
                      x=0.5, xanchor='center'),
            xaxis_title="Seuil (tranches de 30 minutes)",
            yaxis_title=y_label,
            height=450,
            **default_layout
        )
        
        st.plotly_chart(fig, use_container_width=True, config=create_plotly_config())
        
    except Exception as e:
        st.error(f"❌ Erreur création graphique ratio: {e}")

# ══════════════════════════════════════════════════════════════════════════════════════
# ═════════════════════════════ AFFICHAGE DES DONNÉES ══════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown("## 📊 Aperçu des données")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Données source")
    if not df.empty:
        with st.expander("📄 get_around_delay_analysis.xlsx", expanded=False):
            st.dataframe(df.head(10), use_container_width=True)
            st.info(f"📈 Total: {len(df)} lignes")
    else:
        st.warning("⚠️ Fichier Excel non trouvé")

with col2:
    st.subheader("Données traitées") 
    if not df_stats.empty:
        with st.expander("📊 stats.csv", expanded=False):
            st.dataframe(df_stats, use_container_width=True)
    else:
        st.warning("⚠️ Fichier stats.csv non trouvé")
        
    if not df_solved_and_affected.empty:
        with st.expander("🔍 solved_and_affected.csv", expanded=False):
            st.dataframe(df_solved_and_affected.head(10), use_container_width=True)
    else:
        st.warning("⚠️ Fichier solved_and_affected.csv non trouvé")

# ══════════════════════════════════════════════════════════════════════════════════════
# ═════════════════════════════ GRAPHIQUES PRINCIPAUX ══════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown("## 📈 Analyse des locations")

if not df_stats.empty:
    st.subheader("🎯 Locations potentiellement affectées")
    
    try:
        x_categories = list(df_stats.columns)
        
        # Graphique des nombres absolus
        fig1 = create_bar_chart(
            x_categories,
            [df_stats.loc["nb_rental_is_following"], df_stats.loc["nb_rental_not_following"]],
            ["Potentiellement affectées", "Non affectées"],
            "Nombre de locations par catégorie",
            "Nombre de locations",
            contrast_colors
        )
        
        # Graphique des pourcentages
        fig2 = create_bar_chart(
            x_categories,
            [df_stats.loc["rate_rental_is_following"], df_stats.loc["rate_rental_not_following"]],
            ["Potentiellement affectées", "Non affectées"],
            "Pourcentage de locations par catégorie",
            "Pourcentage (%)",
            contrast_colors,
            is_percentage=True
        )
        
        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(fig1, use_container_width=True, config=create_plotly_config())
        with col2:
            st.plotly_chart(fig2, use_container_width=True, config=create_plotly_config())

        # Encadré explicatif.
        st.info("""
        📌 **Que signifient ces graphiques ?**
    
        Ces graphiques montrent les locations qui **suivent immédiatement une autre location** du même véhicule 
        (colonne `previous_ended_rental_id` non vide). 
    
        ⚠️ **Important** : Ces locations ne sont pas encore impactées négativement, elles sont simplement 
        **potentiellement concernées** par la mesure d'un délai minimum. Si un seuil est imposé, 
        certaines d'entre elles pourraient être décalées ou annulées selon leur `time_delta`.
    
        💡 **À retenir** : 8.6% des locations suivent une autre location, donc seraient concernées 
        par cette mesure en fonction du seuil choisi.
        """)
            
    except Exception as e:
        st.error(f"❌ Erreur affichage locations: {e}")
    
    st.subheader("⚠️ Retards et impacts")
    
    try:
        # Retards
        fig3 = create_bar_chart(
            x_categories,
            [df_stats.loc["nb_delay"]],
            ["Nombre de retards"],
            "Retards par type de check-in",
            "Nombre de retards",
            [colors[k] for k in colors.keys()]
        )
        
        fig4 = create_bar_chart(
            x_categories,
            [df_stats.loc["rate_delay"]],
            ["Taux de retard"],
            "Taux de retards par type",
            "Pourcentage (%)",
            [colors[k] for k in colors.keys()],
            is_percentage=True
        )
        
        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(fig3, use_container_width=True, config=create_plotly_config())
        with col2:
            st.plotly_chart(fig4, use_container_width=True, config=create_plotly_config())
        
        # Locations impactées
        fig5 = create_bar_chart(
            x_categories,
            [df_stats.loc["nb_rental_impacted_after_delay"]],
            ["Locations impactées"],
            "Locations impactées par des retards",
            "Nombre de locations",
            [colors[k] for k in colors.keys()]
        )
        
        fig6 = create_bar_chart(
            x_categories,
            [df_stats.loc["rate_impacted_after_delay"]],
            ["Taux d'impact"],
            "Taux de locations impactées",
            "Pourcentage (%)",
            [colors[k] for k in colors.keys()],
            is_percentage=True
        )
        
        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(fig5, use_container_width=True, config=create_plotly_config())
        with col2:
            st.plotly_chart(fig6, use_container_width=True, config=create_plotly_config())

        # Encadré explicatif.
        st.info("""
        📌 **Quelle est la différence entre "retards" et "locations impactées" ?**

        **Retards** 📊 : Locations rendues après l'heure prévue (`delay_at_checkout_in_minutes > 0`).  
        → Environ 44% des locations sont rendues en retard.

        **Locations impactées** 😡 : Locations qui **doivent attendre** car le retard de la location 
        précédente déborde sur leur heure de début prévue (`previous_delay > time_delta`).  
        → 25% des locations suivant un retard sont impactées par celui-ci (218  sur 872).

        💡 **Point clé** : Tous les retards n'impactent pas forcément la location suivante ! 
        Si le `time_delta` est suffisant, le retard est "absorbé" sans conséquence.
        """)
            
    except Exception as e:
        st.error(f"❌ Erreur affichage retards: {e}")

# Analyse par seuils
if not df_solved_and_affected.empty:
    st.markdown("---")
    st.markdown("## 🔍 Analyse par seuils")

    st.info("💡 *Les seuils sont analysés par tranches de 30 minutes pour un équilibre entre précision et praticité opérationnelle.*")
    
    st.subheader("📊 Locations affectées par la mesure")

    st.markdown("""
    **Que montre ce graphique ?**  
    Pour chaque seuil (délai minimum entre deux locations), on calcule combien de locations auraient un `time_delta` 
    **inférieur** à ce seuil et seraient donc décalées ou annulées.

    📈 **Lecture** : Plus le seuil augmente, plus on affecte de locations (effet cumulatif).  
    🔍 **Par tranche** : Chaque barre montre combien de nouvelles locations sont affectées par 
    cette tranche de 30 minutes supplémentaires.  
    💡 **Astuce** : Utilisez le menu déroulant ci-dessous pour voir les résultats par type de check-in (all/mobile/connect).
    """)

    create_stacked_histogram(df_solved_and_affected, ["nb_affected", "rate_affected"], ["sum", "mean"], "affected")
    
    st.subheader("✅ Cas résolus par la mesure")

    st.markdown("""
    **Que montre ce graphique ?**  
    Pour chaque seuil, on calcule combien de cas problématiques (locations impactées par un retard) 
    auraient été **évités** si le délai minimum avait été en place.

    ✅ **Logique** : Si `previous_delay < threshold`, alors imposer ce délai aurait empêché l'impact.

    📊 **Exemple** : Avec un seuil de 120 min, tous les retards < 120 min n'impacteraient plus 
    la location suivante (car le `time_delta` serait forcé à ≥ 120 min).
                
    💡 **Astuce** : Utilisez le menu déroulant ci-dessous pour voir les résultats par type de check-in (all/mobile/connect).
    """)

    create_stacked_histogram(df_solved_and_affected, ["nb_solved", "rate_solved"], ["sum", "mean"], "solved")
    
    st.subheader("⚖️ Ratios d'efficacité")

    st.markdown("""
    **Comment interpréter ces ratios ?**

    Ces ratios mesurent l'**efficacité** de la mesure : combien de problèmes résolus vs combien de locations perdues.

    📊 **Ratio instantané** (`ratio_solved_affected`)  
    Pour cette **tranche de 30 min** : `nb_solved / nb_affected`  
    → Combien de cas résolus pour chaque nouvelle location affectée dans cette tranche ?

    📈 **Ratio cumulatif** (`ratio_cumulate`)  
    **Jusqu'à ce seuil** : `nb_s / nb_a`  
    → Sur l'ensemble, combien de cas résolus pour toutes les locations affectées ?

    💡 **Interprétation** : Un ratio > 1 signifie qu'on résout plus de problèmes qu'on n'affecte de locations.
    """)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Ratio instantané**")
        create_ratio_chart(df_solved_and_affected, "ratio_solved_affected", "Ratio cas résolus/affectés", "ratio1")
    
    with col2:
        st.markdown("**Ratio cumulatif**")  
        create_ratio_chart(df_solved_and_affected, "ratio_cumulate", "Ratio cumulatif", "ratio2")

# ══════════════════════════════════════════════════════════════════════════════════════
# ════════════════════════════════ SIMULATEUR DE SEUIL ═════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown("## 🎯 Simulateur de seuil")

col1, col2 = st.columns([1, 2])

with col1:
    sim_scope = st.selectbox(
        "Type de check-in",
        ["mobile", "connect"],
        format_func=lambda x: {"mobile": "📱 Mobile", "connect": "🔗 Connect"}[x],
        key="sim_scope"
    )

with col2:
    sim_threshold = st.slider(
        "Choisissez un seuil (minutes)",
        min_value=30,
        max_value=270,
        value=60,
        step=30,
        key="sim_threshold"
    )

# Récupérer les données pour ce seuil et ce scope.
sim_data = df_solved_and_affected[
    (df_solved_and_affected["scope"] == sim_scope) & 
    (df_solved_and_affected["threshold"] == sim_threshold)
]

sim_solved = int(sim_data["nb_s"].values[0])
sim_affected = int(sim_data["nb_a"].values[0])
sim_ratio = float(sim_data["ratio_cumulate"].values[0])

# Afficher les métriques.
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("✅ Cas résolus", f"{sim_solved}")
with col2:
    st.metric("⚠️ Locations affectées", f"{sim_affected}")
with col3:
    st.metric("📊 Ratio d'efficacité", f"{sim_ratio:.3f}")

# Recommandation dynamique basée sur le ratio.
recommendation_msg = (
    "✅ **Seuil efficace** : Bon équilibre entre problèmes résolus et impact sur les locations."
    if sim_ratio >= 0.5
    else "⚠️ **Seuil acceptable** : La mesure résout des problèmes mais avec un impact notable sur les locations annulées. Évaluez l'arbitrage économique."
    if sim_ratio >= 0.25
    else "❌ **Seuil peu efficace** : Trop de locations affectées pour peu de cas résolus. Considérez un seuil plus bas ou n'appliquez pas la mesure."
)

recommendation_type = "success" if sim_ratio >= 0.5 else "info" if sim_ratio >= 0.25 else "warning"

if recommendation_type == "success":
    st.success(recommendation_msg)
elif recommendation_type == "info":
    st.info(recommendation_msg)
else:
    st.warning(recommendation_msg)

# ══════════════════════════════════════════════════════════════════════════════════════
# ═══════════════════════════ TABLEAU RÉCAPITULATIF ════════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown("## 📋 Tableau récapitulatif par seuil")

st.markdown("""
Ce tableau synthétise l'impact de chaque seuil (délai minimum) en montrant :
- **Cas résolus** : Nombre de locations impactées évitées (cumulatif)
- **Locations affectées** : Nombre de locations décalées/annulées (cumulatif)
- **Ratio** : Efficacité de la mesure (cas résolus / locations affectées)
""")

# Sélecteur de type de check-in.
scope_choice = st.selectbox(
    "Sélectionnez le type de check-in :",
    ["all_checkin", "mobile", "connect"],
    format_func=lambda x: {"all_checkin": "Tous types", "mobile": "Mobile", "connect": "Connect"}[x],
    key="recap_table"
)

# Filtrer les données.
df_filtered = df_solved_and_affected[df_solved_and_affected["scope"] == scope_choice].copy()

# Créer le tableau récapitulatif.
df_recap = df_filtered[["threshold", "nb_s", "nb_a", "ratio_cumulate"]].copy()
df_recap.columns = ["Seuil (min)", "Cas résolus", "Locations affectées", "Ratio d'efficacité"]

# Formater le ratio.
df_recap["Ratio d'efficacité"] = df_recap["Ratio d'efficacité"].apply(lambda x: f"{x:.3f}")

# Convertir en int pour les colonnes de nombres.
df_recap["Cas résolus"] = df_recap["Cas résolus"].astype(int)
df_recap["Locations affectées"] = df_recap["Locations affectées"].astype(int)

# Afficher le tableau.
st.dataframe(
    df_recap,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Seuil (min)": st.column_config.NumberColumn(
            "Seuil (min)",
            help="Délai minimum imposé entre deux locations (minutes)",
            format="%d"
        ),
        "Cas résolus": st.column_config.NumberColumn(
            "Cas résolus",
            help="Nombre cumulé de cas problématiques évités",
            format="%d"
        ),
        "Locations affectées": st.column_config.NumberColumn(
            "Locations affectées",
            help="Nombre cumulé de locations décalées ou annulées",
            format="%d"
        ),
        "Ratio d'efficacité": st.column_config.TextColumn(
            "Ratio d'efficacité",
            help="Cas résolus / Locations affectées"
        )
    }
)

# Indicateur du meilleur seuil.
best_idx = df_filtered["ratio_cumulate"].idxmax()
best_threshold = int(df_filtered.loc[best_idx, "threshold"])
best_ratio = float(df_filtered.loc[best_idx, "ratio_cumulate"])

st.success(f"✨ **Meilleur ratio** : {best_ratio:.3f} au seuil de **{best_threshold} minutes**")

# ══════════════════════════════════════════════════════════════════════════════════════
# ═════════════════════════════════ CONCLUSION ═════════════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown("## 💡 Conclusions et recommandations")

st.markdown("""
### 🎯 Principes de décision

Pour déterminer le seuil optimal, il faut arbitrer entre :
- **Le coût d'un mécontentement client** (location impactée par un retard) 
- **Le coût d'opportunité** d'une location affectée/perdue par la mesure

Le **ratio d'efficacité** permet de mesurer cet arbitrage.
""")

# Analyser les données réelles.
st.markdown("### 📊 Observations sur les données")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Retards totaux", "9 404", "44.1% des locations")
with col2:
    st.metric("Locations impactées par un retard", "218", "1% des locations")
with col3:
    st.metric("Taux de locations impactées par un retard", "25%", "des locations suivant un retard")

st.info("""
💡 **Insight clé** : 
- 9 404 locations rendues en retard (44% du total)
- 1 841 locations suivent une autre location (8.6% du total)
- Parmi celles-ci, **872 suivent une location en retard**
- **218 sont réellement impactées** par ce retard débordant (25% des 872)
- Soit **1% de toutes les locations** qui subissent un impact négatif

➡️ La majorité des retards n'ont PAS de location suivante, et même quand il y en a une, 
le temps tampon naturel absorbe souvent le retard.
""")

st.markdown("---")
st.markdown("### 🔍 Analyse par type de check-in")

# Créer 2 colonnes pour mobile et connect.
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 📱 Check-in Mobile")
    
    st.success("""
    **Ratio d'efficacité maximal : 0.304** au seuil de **30 minutes**
    
    À ce seuil :
    - ✅ 45 cas problématiques résolus
    - ⚠️ 148 locations affectées
    
    **Interprétation** : Pour 10 locations décalées/annulées, on évite ~3 cas problématiques.
    
    📊 **Évolution** : Le ratio décroît ensuite (0.304 → 0.30 → 0.28 → 0.26...), 
    ce qui signifie que prolonger le délai au-delà de 30 min devient de moins en moins efficace.
    """)
    
    st.markdown("**💡 Recommandation Mobile**")
    st.write("Un seuil de **30 à 60 minutes** semble optimal pour le mobile (ratio ≈ 0.30).")

with col2:
    st.markdown("#### 🔗 Check-in Connect")
    
    st.warning("""
    **Ratio d'efficacité maximal : 0.20** au seuil de **60 minutes**
    
    À ce seuil :
    - ✅ 36 cas problématiques résolus (cumulatif)
    - ⚠️ 181 locations affectées (cumulatif)
    
    **Interprétation** : Pour 10 locations décalées/annulées, on évite seulement ~2 cas problématiques.
    
    📊 **Problème** : Le ratio est **faible** et décroît rapidement après 60 min (0.20 → 0.16 → 0.15...).
    """)
    
    st.markdown("**⚠️ Recommandation Connect**")
    st.write("La mesure semble **peu efficace** pour le connect. Envisager de ne PAS l'appliquer à ce type de check-in.")

st.markdown("---")
st.markdown("### 🎯 Recommandation finale")

st.markdown("""
#### Stratégie différenciée recommandée :

**📱 Mobile** : Imposer un délai minimum de **30 à 60 minutes**
- Ratio acceptable (0.30) = environ 1 problème résolu pour 3 locations affectées
- Impact limité car seulement ~150 locations concernées sur 17 000 mobiles
- Forte réduction des mécontentements clients

**🔗 Connect** : **Ne PAS appliquer** la mesure
- Ratio trop faible (0.20) = seulement 1 problème résolu pour 5 locations affectées
- Trop de perte d'opportunités pour trop peu de gains  

#### 💰 Arbitrage économique à considérer :

La décision finale dépend du modèle économique : Avec un **ratio de 0.30** (mobile), 
il faut que le coût d'un mécontentement soit **au moins 3.3x supérieur** au coût d'une location perdue 
pour que la mesure soit rentable.

**Exemples concrets :**
- Si une location perdue = 100€ de manque à gagner
- Il faut qu'un mécontentement coûte > 330€ (mauvaise réputation, remboursement, perte client...) pour que la mesure soit économiquement justifiée

**Scénarios de décision :**
- Coût mécontentement > 3.5x coût location → ✅ Appliquer la mesure (rentable)
- Coût mécontentement ≈ 2-3x coût location → ⚠️ Mesure trop juste, à tester avec prudence
- Coût mécontentement < 2x coût location → ❌ Ne pas appliquer (trop coûteux)

**Pour le connect (ratio 0.20)**, il faudrait que le mécontentement coûte > **5x** 
le coût d'une location perdue, ce qui est difficile à justifier.

💡 **Conseil pratique** : Lancer un **pilote de 3 mois** avec un seuil de 30 min sur le mobile uniquement, 
mesurer l'impact réel sur le taux de mécontentement et le nombre de locations effectuées, 
puis ajuster en fonction des résultats terrain.
""")
st.markdown("---")