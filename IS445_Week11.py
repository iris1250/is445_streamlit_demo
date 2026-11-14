#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
import altair as alt
import streamlit as st


# In[4]:


st.title('Streamlit App for IS445: UIUC building')


# In[5]:


st.text("The URL for this app is: https://iris1250-is445-week11.streamlit.app/")
st.text("The URL for its GitHub repo is: https://github.com/iris1250/is445_streamlit_demo.git")


# In[ ]:


st.header('Illinois State-Owned Buildings')


# In[2]:


URL = "https://raw.githubusercontent.com/UIUC-iSchool-DataViz/is445_data/main/building_inventory.csv"
df = pd.read_csv(URL)


# In[13]:


df = df[(df['Year Constructed'] > 1800) & (df['Square Footage'] > 0)]

st.write('This dataset lists buildings owned by the state of Illinois. After removing '
         'buildings with an unknown year or size, there are', len(df), 'buildings left.')


# In[15]:


st.header('Plot 1: Which agencies hold the most space?')

fig_col, controls_col = st.columns([2, 1], vertical_alignment='center')

status_selected = controls_col.multiselect('Building status:', df['Bldg Status'].unique(),
                                           default=list(df['Bldg Status'].unique()))
year_range = controls_col.slider('Year constructed:', int(df['Year Constructed'].min()),
                                 int(df['Year Constructed'].max()),
                                 (int(df['Year Constructed'].min()), int(df['Year Constructed'].max())))
measure = controls_col.radio('What should the bars show?',
                             ['Total square footage', 'Number of buildings'])

df_subset = df[(df['Bldg Status'].isin(status_selected)) &
               (df['Year Constructed'] >= year_range[0]) &
               (df['Year Constructed'] <= year_range[1])]

if len(df_subset) > 0:
    if measure == 'Total square footage':
        agency = df_subset.groupby('Agency Name')['Square Footage'].sum()
    else:
        agency = df_subset.groupby('Agency Name')['Square Footage'].count()
    agency = agency.sort_values(ascending=False).head(10).reset_index()
    agency.columns = ['Agency Name', 'Value']

    bars1 = alt.Chart(agency).mark_bar(color='#13294B').encode(
        x=alt.X('Value:Q', axis=alt.Axis(title=measure)),
        y=alt.Y('Agency Name:N', sort='-x', axis=alt.Axis(title=None, labelLimit=300))
    ).properties(height=400)

    fig_col.altair_chart(bars1, theme=None, use_container_width=True)
else:
    fig_col.write('No buildings match these choices, try selecting more options.')


# In[17]:


st.subheader('Write-up: Plot 1')
st.write("""
For the first visualization, I created a horizontal bar chart of the 10 Illinois state agencies that own the most building space in the state building inventory. The feature I am highlighting is how the ownership of state buildings is concentrated in a small number of agencies, and the 3 widgets let a viewer test how that picture changes. The status selector(In Use/Abandon/In Progress), the year constructed slider (1802 ~ 2019), and the radio button (total square footage or number of buildings) all filter or change the data, so a viewer can ask(which agencies hold the most abandoned buildings/whether the ranking changes when we count buildings instead of square footage). To prepare the data, I limited the range of the year constructed to after 1800 and removed records where square footage was 0, since 0 is used as a placeholder for unknown values in this dataset. I then filtered with the widget values, grouped by agency name, and kept the top 10. For design choices, I used nominal encoding for agency names on the y-axis so that the long names stay readable, and quantitative encoding for the value on the x-axis. I sorted the bars in descending order so the ranking is easy to compare, and I used a single dark blue color(which is Illini Blue) because every bar shows the same measure, so extra colors would add no meaning. The x-axis title changes with the radio button, so the viewer always knows what is being measured. If I had more time, I would group the smaller agencies into an “Other” category so the total share is clear, add a slider for how many agencies to show, and add a table of the largest individual buildings.
""")


# In[16]:


st.header('Plot 2: Age vs. size of buildings')

brush = alt.selection_interval(encodings=['x'])

scatter = alt.Chart(df).mark_point().encode(
    x=alt.X('Year Constructed:Q', scale=alt.Scale(zero=False)),
    y=alt.Y('Square Footage:Q', scale=alt.Scale(type='log')),
    color=alt.condition(brush, alt.Color('Bldg Status:N'), alt.value('lightgray'))
).properties(
    width=500, height=300
).add_params(
    brush
)

usage = alt.Chart(df).mark_bar().encode(
    x=alt.X('count()', axis=alt.Axis(title='Number of buildings')),
    y=alt.Y('Usage Description:N', sort='-x', axis=alt.Axis(title=None))
).properties(
    width=500
).transform_filter(
    brush
)

chart = alt.vconcat(scatter, usage)

st.markdown('Drag a box across the years in the scatter plot to see which kinds of buildings were built then.')
st.altair_chart(chart, theme=None, use_container_width=True)


# In[18]:


st.subheader('Write-up: Plot 2')
st.write("""
The second visualization is a linked scatter plot and bar chart that explores how the age of a state building relates to its size and its use. In the scatter plot, each point is 1 building, with the year constructed on the x-axis (starting the axis near 1800 so the points are not squeezed to one side) and square footage on the y-axis, colored by building status (in use, abandoned, in progress). I used a log scale for the y-axis because building sizes are very skewed: most buildings are small, while a few are huge, and on a linear scale most points would pile up at the bottom. To make the plot interactive, I added an interval selection brush along the year axis. When a viewer drags across a range of years, the unselected points turn gray and the bar chart below updates to show how many buildings of each usage type were built in that period. This makes it possible to see, for example, how the mix of building types changes between eras. For the bar chart, I sorted the usage types by count and used nominal encoding on the y-axis so the labels are readable. If I had more time, I would let the viewer select a rectangle (years and size together) and add a note explaining the log scale aside.

This plot is similar in structure to my second plot in Homework #5, so I want to be clear about what is reused and what changed. In Homework #5, I wrote that I “integrated an interval selection brush across the timeline axis” and that “the unselected points will be greyish.” I reused that same interaction idea here: a brush along the x-axis that grays out unselected points. Everything else is different. Homework #5 used the UFO sightings dataset, and this plot uses the Illinois building inventory. That earlier plot used an ordinal year axis and a count of sightings per year, colored by UFO shape with the category20 scheme, and the brush only changed the opacity of the points. In this version, the x-axis is a quantitative year, the y-axis is a different variable (square footage on a log scale), the color shows building status, and the brush is also linked to a second chart, so selecting a time range filters the bar chart of usage types instead of only dimming points. I also did not reuse any code or text from Homework #5 for the data cleaning, since this dataset needed different steps.
""")


# In[ ]:




