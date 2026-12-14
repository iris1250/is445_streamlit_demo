#!/usr/bin/env python
# coding: utf-8

# In[23]:


import pandas as pd
import plotly.express as px
import streamlit as st
import numpy as np
import os


# In[24]:


st.set_page_config(page_title="Rocks From the Sky", layout="centered")


# In[25]:


st.title("Where We Look Shapes What We Find: Mapping Meteorite Discoveries")
st.caption("By: Yuhsuan Chen (Iris Chen) from Group52")


# In[26]:


st.markdown(
    "Space rocks fall all over Earth, yet maps light up in a few surprising places."
    "Are meteorites really piling up there,"
    "or are we just looking where they’re easiest to spot? "
    "Explore the map below to find out."
)
with st.expander("How complete is this data?"):
    st.markdown(
        "The file has 45,716 records, but only 31,911 have the year, weight and usable "
        "location needed for the map. It is a historical snapshot with complete records "
        "starting from 860 and ending in 2013, not every meteorite known today."
    )


# In[27]:


def load_data():
    df = pd.read_csv("Meteorite_Landings.csv")
    df = df.rename(columns={"mass (g)": "mass_g", "reclat": "lat", "reclong": "lon"})
    df = df.dropna(subset=["lat", "lon", "mass_g", "year"])
    df = df[~((df.lat == 0) & (df.lon == 0))]
    df = df[(df.year <= 2026) & (df.mass_g > 0)]
    df["year"] = df["year"].astype(int)
    df["mass_kg"] = df.mass_g / 1000
    df["How it was discovered"] = df["fall"].map(
        {"Fell": "Seen falling", "Found": "Found later"}
    )
    return df


# In[28]:


def load_all():
    raw = pd.read_csv("Meteorite_Landings.csv")
    raw = raw.rename(columns={"mass (g)": "mass_g", "reclat": "lat", "reclong": "lon"})
    raw = raw.dropna(subset=["year"])
    raw = raw[(raw.year >= 1800) & (raw.year <= 2025)] 
    raw["year"] = raw.year.astype(int)
    raw["How it was discovered"] = raw["fall"].map(
        {"Fell": "Seen falling", "Found": "Found later"}
    )
    return raw

df = load_data()
raw = load_all()


# In[29]:


st.header("Explore every meteorite on Earth")

c1, c2, c3 = st.columns([2, 2, 2])
with c1:
    yr = st.slider(
        "Year discovered", int(df.year.min()), int(df.year.max()),
        (1900, int(df.year.max())),
    )
with c2:
    how = st.multiselect(
        "How it was discovered",
        ["Seen falling", "Found later"],
        default=["Seen falling", "Found later"],
    )
with c3:
    min_mass = st.select_slider(
        "Minimum weight (kg)", options=[0, 0.1, 1, 10, 100, 1000], value=0
    )

view = df[
    df.year.between(*yr)
    & df["How it was discovered"].isin(how)
    & (df.mass_kg >= min_mass)
]

st.write(f"Showing **{len(view):,}** meteorites.")

if view.empty:
    st.warning("No meteorites match these filters. Try widening them.")
else:
    plot_df = view.nlargest(8000, "mass_kg")
    plot_df = plot_df.assign(dot=plot_df.mass_kg ** 0.25)
    if len(view) > 8000:
        st.info(f"The first map draws only the 8,000 heaviest of {len(view):,} matches. "
                "The density map below includes all of them.")
    fig = px.scatter_geo(
        plot_df, lat="lat", lon="lon",
        color="How it was discovered",
        size="dot", size_max=30,
        hover_name="name",
        hover_data={"year": True, "recclass": True, "mass_kg": ":.2f",
                    "lat": False, "lon": False, "dot": False},
        labels={"recclass": "Type", "mass_kg": "Weight (kg)", "year": "Year"},
        color_discrete_map={"Seen falling": "#E4572E", "Found later": "#2E86AB"},
        projection="natural earth",
        title="Recovered meteorites (dot size compressed)",
    )
    fig.update_traces(marker_sizemin=3)
    fig.update_layout(
        height=500, legend=dict(orientation="h", y=-0.05),
        margin=dict(l=0, r=0, t=60, b=0),
    )
    st.plotly_chart(fig, use_container_width=True)
    bins = view.assign(lat=(view.lat / 5).round() * 5, lon=(view.lon / 5).round() * 5)
    bins = bins.groupby(["lat", "lon"]).size().reset_index(name="count")
    bins["log_count"] = np.log10(bins["count"] + 1)
    dens = px.scatter_geo(
        bins, lat="lat", lon="lon", color="log_count",
        hover_data={"count": True, "log_count": False},
        labels={"log_count": "Records (log scale)", "count": "Records"},
        projection="natural earth",
        title="Density of all matching records",
    )
    dens.update_layout(height=500, margin=dict(l=0, r=0, t=60, b=0))
    st.plotly_chart(dens, use_container_width=True)
    st.caption(
        "How to read this map: each dot is an area about 5° of latitude by 5° of "
        "longitude, not a single meteorite. Brighter colors mean more records, and "
        "hovering shows the count. Unlike the map above, this one includes all "
        f"{len(view):,} meteorites that match your filters. The color scale is "
        "logarithmic (log10 of count + 1), so equal color steps mean multiplying. "
    )


# In[30]:


st.header("A map of rocks... or a map of people looking?")
st.markdown(
    "Each dot on the first map is a piece of space rock that someone picked up and "
    "reported to scientists. A meteorite is a chunk of rock or metal from space that "
    "survives its fall through our atmosphere and lands on the ground. At first glance, "
    "the map looks like a guide to where meteorites land. But notice how crowded some "
    "places are, like Antarctica, North Africa, and the Australian outback, and how empty "
    "others are, like the rainforests of South America and Central Africa. Meteorites "
    "fall everywhere on Earth at roughly the same rate, so the empty spots tell us "
    "something else: maybe nobody has been looking there, or the rocks are hard to spot."
)


# In[31]:


st.header("Meteorite discoveries over time")

counts = raw.groupby("year").size().reset_index(name="count")
fig1 = px.line(
    counts, x="year", y="count",
    labels={"year": "Year", "count": "Meteorites recorded"},
    title="Meteorites recorded per year, 1800 to 2013",
)
fig1.update_traces(line=dict(color="#2E86AB", width=3))
for y in [1979, 1998, 2003]:
    row = counts[counts.year == y]
    if not row.empty:
        fig1.add_annotation(
            x=y, y=int(row["count"].iloc[0]), text=str(y),
            showarrow=True, arrowhead=2, font=dict(size=16),
        )
fig1.update_layout(
    height=500, font=dict(size=16), title_font_size=22,
    margin=dict(l=0, r=0, t=60, b=0),
)
st.plotly_chart(fig1, use_container_width=True)

st.markdown(
    "This chart counts how many meteorites were recorded each year. Through the 1800s and "
    "early 1900s, only a handful were recorded per year. Then the line shoots upward in "
    "the late 20th century, with big peaks around 1979, 1998, and 2003. Did space suddenly "
    "start throwing more rocks at us? Almost certainly not. Around the 1970s, scientists "
    "began organized searches in Antarctica, where dark rocks stand out against white ice "
    "and glaciers push them together into easy-to-find spots. Later, collectors and "
    "researchers started searching deserts, where rocks also stand out and stay well "
    "preserved."
)


# In[32]:


st.header("Seen falling vs. found later")

raw["decade"] = (raw.year // 10) * 10
by_decade = (
    raw.groupby(["decade", "How it was discovered"]).size().reset_index(name="count")
)

fig2 = px.line(
    by_decade, x="decade", y="count",
    color="How it was discovered", markers=True,
    color_discrete_map={"Seen falling": "#E4572E", "Found later": "#2E86AB"},
    labels={"decade": "Decade", "count": "Meteorites recorded (each step up = 10 times more)",
            "How it was discovered": "How it was discovered"},
    title="Meteorites per decade: seen falling vs. found later",
)
fig2.update_traces(line=dict(width=3), marker=dict(size=9))

fig2.update_yaxes(type="log", dtick=1)
fig2.update_layout(
    height=500, font=dict(size=16), title_font_size=22,
    legend=dict(font_size=15, title_font_size=16),
    margin=dict(l=0, r=0, t=60, b=0),
)

fig2.update_traces(hovertemplate="%{x}s: %{y:,}<extra></extra>")
st.plotly_chart(fig2, use_container_width=True)
st.caption(
    "How to read the vertical axis: each gridline is 10 times higher than the one below it "
    "(10, 100, 1,000, 10,000). I stretch the axis this way so both lines fit on one chart. "
    "Without it, the orange line would look like a flat line at the bottom."
)

st.markdown(
    "This chart splits the records into two groups. The orange line shows meteorites that "
    "people actually watched fall from the sky, like a fireball that ended with someone "
    "finding the rock. The blue line shows meteorites that were found later, lying on the "
    "ground with no one having seen them land. Only about 1,100 of the more than 45,000 "
    "meteorites in the dataset were seen falling, and that orange line stays fairly flat "
    "for over a century. The blue line is the one that explodes. In other words, witnessing "
    "a fall depends on luck and on people being around, while finding a meteorite depends "
    "on effort. The growth in the dataset is almost entirely driven by the second group."
)


# In[33]:


st.header("A different way to count: fireballs seen from above")
st.markdown(
    "Everything so far comes from meteorites that people found on the ground. But there "
    "is another way to learn where space rocks hit Earth. U.S. government sensors detect "
    "the bright flash of a large meteor, called a fireball, as it burns up in the "
    "atmosphere, and nobody needs to be standing nearby for that to count. NASA's Center "
    "for Near Earth Object Studies maps these events, with larger dots for more energetic "
    "ones. Compare this map with my meteorite map above. A fireball is not the same thing "
    "as a meteorite on the ground, because most of them burn up completely, so the two "
    "maps measure different things. Still, putting them side by side is a good reminder "
    "that how we detect something shapes the picture we end up seeing."
)

if os.path.exists("cneos_fireballs_plot.png"):
    st.image(
        "cneos_fireballs_plot.png",
        caption=(
            "Fireball events detected by U.S. government sensors. Larger dots mean more "
            "energy. Source: NASA/JPL Center for Near Earth Object Studies (CNEOS)."
        ),
        use_container_width=True,
    )
st.link_button(
    "Open NASA's interactive fireball map",
    "https://cneos.jpl.nasa.gov/fireballs/",
)


# In[34]:


st.header("Where did the searching happen?")

located = raw.dropna(subset=["lat", "lon"]).copy()
located = located[~((located.lat == 0) & (located.lon == 0))]
located["Region"] = located.lat.apply(
    lambda x: "Antarctica" if x < -60 else "Rest of the world"
)
region_counts = located.groupby("Region").size().reset_index(name="count")
ant_n = int(region_counts.loc[region_counts.Region == "Antarctica", "count"].iloc[0])
ant_share = ant_n / len(located)

fig3 = px.bar(
    region_counts, x="Region", y="count", color="Region",
    color_discrete_map={"Antarctica": "#2E86AB", "Rest of the world": "#9AA5B1"},
    labels={"count": "Meteorites recorded", "Region": ""},
    title="Antarctica vs. everywhere else",
)
fig3.update_layout(
    height=450, font=dict(size=16), title_font_size=22, showlegend=False,
    margin=dict(l=0, r=0, t=60, b=0),
)
st.plotly_chart(fig3, use_container_width=True)
st.caption(
    "For this comparison, records with a known latitude south of 60°S "
    "(below −60°) are classified as Antarctica. All other records with a known "
    "latitude are grouped as “Rest of the world.” The percentages describe only "
    "records in this dataset with a known latitude. They do not estimate what share "
    "of all meteorites fall in Antarctica. The dataset reflects where meteorites "
    "have been found and reported, which is shaped by preservation and search effort."
)


# In[35]:


st.header("Why is Antarctica such a good hunting ground?")

st.markdown(
        "Antarctica works like a giant, natural collection tray. Meteorites there are dark "
        "rocks sitting on bright white or blue ice, and there are hardly any ordinary Earth "
        "rocks to confuse searchers, so the space rocks are easy to spot. The cold, dry "
        "climate also keeps them in good shape for a very long time, and some of them "
        "landed more than a million years ago. Even better, moving ice acts like a slow "
        "conveyor belt. In certain places, called stranding zones, the shape of the land "
        "and the flow of the ice push buried meteorites up to the surface, where they pile "
        "up on patches of bare blue ice."
    )
st.markdown(
        "Researchers have now used a computer program that learns from patterns, together "
        "with satellite data, to predict where the next hotspots might be. Their work also "
        "shows the limits: if the ice gets too warm, meteorites sink out of sight, and if "
        "the ice moves too fast, the rocks are carried away before they can pile up. "
        "NASA's Earth Observatory notes that scientists estimate up to 300,000 more "
        "meteorites may still be waiting on the ice. So the hotspots on my map are partly "
        "a gift of geography, and partly the result of scientists knowing exactly where to look."
    )

if os.path.exists("antarctic_meteorites_2022.jpg"):
    st.image(
            "antarctic_meteorites_2022.jpg",
            caption=(
                "Map of where meteorites are most likely to be found in Antarctica. "
                "Image: NASA Earth Observatory / Joshua Stevens, using data courtesy of "
                "Tollenaar et al. (2022)."
            ),
            use_container_width=True,
        )
st.link_button(
    "Explore real Antarctic meteorites in 3D (NASA Astromaterials 3D)",
    "https://ares.jsc.nasa.gov/astromaterials3d/antarctic-meteorite.htm",
)
st.caption(
    "Since 1976, teams from the Antarctic Search for Meteorites (ANSMET) have collected "
    "meteorites from the ice every year. NASA has scanned many of them into 3D models "
    "you can rotate and zoom."
)


# In[36]:


st.header("Conclusion")
st.markdown(
    "The maps and charts show that meteorite records tell us where people have found "
    "and documented meteorites, not simply where meteorites have fallen. The sharp rise "
    "in recorded discoveries over time comes mainly from meteorites found during "
    "organized searches. This suggests that the pattern in the dataset reflects changes" 
    "in search effort and reporting as well as events in space."
)
st.markdown(
    "Antarctica illustrates how strongly the environment can shape those records. Its "
    "ice helps preserve meteorites, makes dark rocks easier to spot, and can gather "
    "them in locations where search teams return year after year. As a result, a "
    "crowded area on the map can reflect favorable conditions for finding meteorites, "
    "while a sparse area does not mean that meteorites never fell there."
)
st.markdown(
    "These findings have limits: the dataset is a historical record, some entries lack "
    "the information needed for particular analyses, and the map includes only "
    "discoveries with usable locations and weights. The project's main takeaway is "
    "that meteorite maps are also maps of preservation, access, and human attention. "
    "More broadly, scientific records are shaped by the tools and methods researchers "
    "use. New technologies can make it possible to detect, study, and understand things "
    "that were previously difficult to observe—from meteorites to changes in Earth's "
    "environment and beyond. To understand what a dataset shows, we should consider "
    "both the subject being studied and how advances in science and technology shape "
    "what can be discovered."
)


# In[37]:


st.header("Data source")
st.markdown(
    "The Meteoritical Society. (n.d.). *Meteorite landings* [Data set]. NASA Open Data Portal. "
    "https://data.nasa.gov/dataset/meteorite-landings"
)


# In[38]:


st.header("Visualization sources")
st.markdown(
    """
**Visualizations made by the author.** These 5 visualizations were created by the author using
the NASA *Meteorite Landings* dataset cited above. The code that made
them is in my public GitHub repository:https://github.com/iris1250/is445_streamlit_demo.

**Visualizations from other creators (not made by the authors)**

- **Fireball map:** NASA Jet Propulsion Laboratory, Center for Near Earth Object Studies.
  (n.d.). *Fireball and bolide data* [Interactive map and data table].
  https://cneos.jpl.nasa.gov/fireballs/
- **Map of likely meteorite hotspots in Antarctica:** Hansen, K. (2022, March 9).
  *Finding meteorite hotspots in Antarctica.* NASA Earth Observatory.
  https://science.nasa.gov/earth/earth-observatory/finding-meteorite-hotspots-in-antarctica-149554/
  Image credit: NASA Earth Observatory images by Joshua Stevens, using Landsat data from the
  U.S. Geological Survey, MODIS data from NASA EOSDIS LANCE and GIBS/Worldview, and data
  courtesy of Tollenaar et al. (2022), https://doi.org/10.1126/sciadv.abj8138
- **3D meteorite models (linked, not reproduced):** NASA Astromaterials Research and
  Exploration Science (ARES), Johnson Space Center. (n.d.). *Astromaterials 3D: Antarctic
  meteorite collection.* https://ares.jsc.nasa.gov/astromaterials3d/antarctic-meteorite.htm
"""
)


# In[ ]:




